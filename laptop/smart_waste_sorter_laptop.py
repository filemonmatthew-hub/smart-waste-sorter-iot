#!/usr/bin/env python3
"""Smart waste sorter - versi LAPTOP + Arduino Mega (tanpa Raspberry Pi, tanpa sensor ultrasonic).

Alur: webcam laptop -> model TFLite -> nama jenis sampah dikirim ke Arduino Mega lewat USB
      -> catatan ke events.csv dan (opsional) ke Firebase.
Arduino Mega dicolok ke laptop dengan kabel USB (data saja; daya servo dari power supply).

Instalasi (Windows/Mac/Linux), pakai Python 3.11 atau 3.12:
    pip install -r requirements.txt
Jalankan:
    python smart_waste_sorter_laptop.py
Tombol di jendela preview:  q = keluar.
"""

import csv
import platform
import threading
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import serial
from serial.tools import list_ports

try:
    from ai_edge_litert.interpreter import Interpreter
except ImportError:
    try:
        from tflite_runtime.interpreter import Interpreter
    except ImportError:
        import tensorflow as tf
        Interpreter = tf.lite.Interpreter

# ---------------------------------------------------------------- konfigurasi
HERE = Path(__file__).resolve().parent
MODEL_PATH = HERE / "waste_model.tflite"
LABELS_PATH = HERE / "labels.txt"   # urutan SAMA dengan output model
SERIAL_PORT = ""                    # kosong = cari Arduino otomatis. Atau isi manual: "COM3" / "/dev/ttyACM0"
BAUD = 9600
CAMERA_INDEX = 0                    # 0 = webcam bawaan; ganti 1 / 2 bila pakai webcam USB tambahan
SHOW_PREVIEW = True                 # tampilkan jendela kamera + hasil tebakan

IDLE_LABEL = "empty"
DEFAULT_THRESHOLD = 0.80
THRESHOLDS = {"hazardous": 0.90}   # kelas berbahaya dibuat lebih ketat
STABLE_FRAMES = 5
FRAME_DELAY_S = 0.2
COOLDOWN_S = 8.0
UNSURE_AFTER_S = 6.0

LOG_FILE = HERE / "events.csv"
DB_URL = ""                         # contoh: https://nama-proyek-default-rtdb.asia-southeast1.firebasedatabase.app
DB_AUTH = ""
LEVELS_PUSH_EVERY_S = 30

levels = {}


# --------------------------------------------------------------------- serial
def find_arduino_port():
    """Cari port Arduino/Mega (termasuk klon CH340/FTDI) secara otomatis."""
    ports = list(list_ports.comports())
    known_vid = {0x2341, 0x2A03, 0x1A86, 0x0403, 0x10C4}
    for p in ports:
        text = f"{p.description} {p.manufacturer}".lower()
        if p.vid in known_vid or "arduino" in text or "ch340" in text or "usb serial" in text:
            return p.device
    if ports:
        return ports[0].device
    return None


def open_serial():
    port = SERIAL_PORT or find_arduino_port()
    if not port:
        raise RuntimeError("Arduino tidak ditemukan. Colok kabel USB Mega, atau isi SERIAL_PORT manual "
                           "(lihat Device Manager > Ports (COM & LPT)).")
    print("Memakai port Arduino:", port)
    ser = serial.Serial(port, BAUD, timeout=1)
    time.sleep(2)                   # Arduino reset saat port dibuka
    return ser


# --------------------------------------------------------------------- kamera
def open_camera():
    if platform.system() == "Windows":
        cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
    else:
        cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        raise RuntimeError("Kamera tidak ditemukan / dipakai aplikasi lain. Coba ubah CAMERA_INDEX.")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return cap


def read_frame(cap):
    ok, frame = cap.read()
    if not ok:
        raise RuntimeError("Gagal membaca frame kamera")
    return frame


# ---------------------------------------------------------------------- model
def preprocess(frame_bgr, input_details):
    h, w = input_details["shape"][1:3]
    rgb = frame_bgr[..., ::-1]
    img = cv2.resize(rgb, (int(w), int(h)))
    if input_details["dtype"] == np.float32:
        x = img.astype(np.float32) / 127.5 - 1.0   # samakan dengan saat training
    else:
        x = img.astype(np.uint8)
    return np.expand_dims(x, 0)


def classify(interpreter, inp, outp, labels, frame):
    interpreter.set_tensor(inp["index"], preprocess(frame, inp))
    interpreter.invoke()
    out = interpreter.get_tensor(outp["index"])[0]
    if out.dtype != np.float32:
        scale, zero = outp["quantization"]
        out = (out.astype(np.float32) - zero) * scale
    idx = int(np.argmax(out))
    return labels[idx], float(out[idx])


# ---------------------------------------------------------------- serial + data
def serial_reader(ser):
    while True:
        try:
            raw = ser.readline().decode(errors="ignore").strip()
        except Exception:
            time.sleep(1)
            continue
        if raw.startswith("LEVEL:"):
            name, _, val = raw[6:].partition("=")
            try:
                levels[name] = int(val)
            except ValueError:
                pass
        elif raw.startswith("FULL:"):
            print("Tong penuh:", raw[5:])
        elif raw:
            print("Arduino:", raw)


def push(path, data, method="post"):
    if not DB_URL:
        return
    import requests
    url = f"{DB_URL}/{path}.json"
    if DB_AUTH:
        url += f"?auth={DB_AUTH}"
    try:
        getattr(requests, method)(url, json=data, timeout=5)
    except requests.RequestException as e:
        print("Gagal kirim ke database:", e)


def log_event(label, conf):
    ts = datetime.now().isoformat(timespec="seconds")
    new_file = not LOG_FILE.exists()
    with open(LOG_FILE, "a", newline="") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["timestamp", "label", "confidence"])
        w.writerow([ts, label, f"{conf:.2f}"])
    push("events", {"time": ts, "type": label, "confidence": round(conf, 2)})


# -------------------------------------------------------------------- preview
def show(frame, text, color=(0, 200, 0)):
    """Tampilkan frame + teks. Return False bila user menekan q."""
    if not SHOW_PREVIEW:
        return True
    img = frame.copy()
    cv2.rectangle(img, (0, 0), (img.shape[1], 36), (0, 0, 0), -1)
    cv2.putText(img, text, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    cv2.imshow("Smart Waste Sorter (q = keluar)", img)
    return (cv2.waitKey(1) & 0xFF) != ord("q")


def cooldown(cap, seconds, message):
    """Jeda sambil tetap menampilkan kamera (jendela tidak 'not responding')."""
    end = time.time() + seconds
    while time.time() < end:
        frame = read_frame(cap)
        if not show(frame, f"{message} - tunggu {end - time.time():.0f} dtk", (0, 200, 255)):
            return False
        time.sleep(0.05)
    return True


# ----------------------------------------------------------------------- main
def main():
    labels = [l.strip() for l in LABELS_PATH.read_text().splitlines() if l.strip()]
    interpreter = Interpreter(model_path=str(MODEL_PATH))
    interpreter.allocate_tensors()
    inp = interpreter.get_input_details()[0]
    outp = interpreter.get_output_details()[0]

    ser = open_serial()
    threading.Thread(target=serial_reader, args=(ser,), daemon=True).start()
    cap = open_camera()

    streak_label, streak = None, 0
    unsure_since = None
    last_levels_push = 0.0
    running = True
    print("Siap. Letakkan sampah di depan webcam. Tekan q di jendela kamera untuk berhenti.")

    try:
        while running:
            now = time.time()
            frame = read_frame(cap)
            label, conf = classify(interpreter, inp, outp, labels, frame)
            running = show(frame, f"{label} {conf:.0%}")

            if label == IDLE_LABEL:
                streak_label, streak, unsure_since = None, 0, None
            else:
                if unsure_since is None:
                    unsure_since = now
                if conf >= THRESHOLDS.get(label, DEFAULT_THRESHOLD):
                    streak = streak + 1 if label == streak_label else 1
                    streak_label = label
                else:
                    streak_label, streak = None, 0

                if streak >= STABLE_FRAMES:
                    print(f"Terdeteksi: {label} ({conf:.0%})")
                    ser.write(f"{label}\n".encode())
                    log_event(label, conf)
                    streak_label, streak, unsure_since = None, 0, None
                    running = cooldown(cap, COOLDOWN_S, f"Dibuang: {label}")
                elif now - unsure_since >= UNSURE_AFTER_S:
                    print("Model ragu, minta scan ulang")
                    ser.write(b"unknown\n")
                    streak_label, streak, unsure_since = None, 0, None
                    running = cooldown(cap, COOLDOWN_S, "Scan ulang")

            if levels and now - last_levels_push >= LEVELS_PUSH_EVERY_S:
                push("levels", dict(levels), method="put")
                last_levels_push = now

            time.sleep(FRAME_DELAY_S)
    except KeyboardInterrupt:
        pass
    finally:
        print("Berhenti.")
        cap.release()
        ser.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
