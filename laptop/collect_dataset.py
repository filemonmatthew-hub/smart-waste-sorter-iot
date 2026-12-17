#!/usr/bin/env python3
"""Ambil foto dataset langsung dari webcam laptop.

Jalankan:  python collect_dataset.py
Tombol (klik dulu jendela kamera):
    0 = empty (area scan kosong)      1 = hazardous
    2 = non-recyclable                3 = organic
    4 = recyclable
    b = nyalakan/matikan mode burst (foto otomatis tiap 0.4 detik untuk kelas terakhir)
    q = keluar
Foto disimpan di folder  dataset/<nama_kelas>/  (folder dibuat otomatis).
Zip folder "dataset" lalu upload ke Colab untuk training.
"""
import time
from pathlib import Path

import cv2

CAMERA_INDEX = 0
OUT = Path(__file__).resolve().parent / "dataset"
CLASSES = {"0": "empty", "1": "hazardous", "2": "non-recyclable", "3": "organic", "4": "recyclable"}
BURST_EVERY_S = 0.4


def count(name):
    d = OUT / name
    return len(list(d.glob("*.jpg"))) if d.exists() else 0


def save(frame, name):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(d / f"{int(time.time() * 1000)}.jpg"), frame)


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW) if hasattr(cv2, "CAP_DSHOW") else cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        raise SystemExit("Kamera tidak ditemukan. Coba ubah CAMERA_INDEX.")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    current, burst, last = None, False, 0.0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if burst and current and time.time() - last >= BURST_EVERY_S:
            save(frame, current)
            last = time.time()
        view = frame.copy()
        status = f"kelas: {current or '-'}  burst: {'ON' if burst else 'off'}"
        cv2.rectangle(view, (0, 0), (view.shape[1], 30), (0, 0, 0), -1)
        cv2.putText(view, status, (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        y = 55
        for k, n in CLASSES.items():
            cv2.putText(view, f"{k}: {n} ({count(n)})", (8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
            y += 22
        cv2.imshow("Ambil dataset (q = keluar)", view)
        key = chr(cv2.waitKey(1) & 0xFF)
        if key == "q":
            break
        if key == "b":
            burst = not burst
        elif key in CLASSES:
            current = CLASSES[key]
            save(frame, current)
    cap.release()
    cv2.destroyAllWindows()
    print("Selesai. Jumlah foto:", {n: count(n) for n in CLASSES.values()})


if __name__ == "__main__":
    main()
