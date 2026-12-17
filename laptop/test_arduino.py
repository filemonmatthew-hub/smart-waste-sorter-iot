#!/usr/bin/env python3
"""Tes Arduino Uno tanpa kamera dan tanpa model: kirim perintah dan lihat tutup bergerak.

Jalankan:  python test_arduino.py
Ketik 1-4 untuk membuka tutup, u = unknown, q = keluar.
"""
import threading
import time

import serial
from serial.tools import list_ports

NAMES = ["hazardous", "non-recyclable", "organic", "recyclable"]
SERIAL_PORT = ""   # kosong = cari otomatis, atau isi "COM3"


def find_port():
    for p in list_ports.comports():
        t = f"{p.description} {p.manufacturer}".lower()
        if p.vid in {0x2341, 0x2A03, 0x1A86, 0x0403, 0x10C4} or "arduino" in t or "ch340" in t:
            return p.device
    ports = list(list_ports.comports())
    return ports[0].device if ports else None


def reader(ser):
    while True:
        try:
            line = ser.readline().decode(errors="ignore").strip()
        except Exception:
            return
        if line:
            print("  Arduino:", line)


def main():
    port = SERIAL_PORT or find_port()
    if not port:
        raise SystemExit("Arduino tidak ditemukan. Cek kabel USB / Device Manager.")
    print("Port:", port)
    ser = serial.Serial(port, 9600, timeout=1)
    time.sleep(2)
    threading.Thread(target=reader, args=(ser,), daemon=True).start()
    print("Ketik: " + " | ".join(f"{i+1}={n}" for i, n in enumerate(NAMES)) + " | u=unknown | q=keluar")
    while True:
        c = input("> ").strip().lower()
        if c == "q":
            break
        if c == "u":
            ser.write(b"unknown\n")
        elif c in {"1", "2", "3", "4"}:
            ser.write(f"{NAMES[int(c) - 1]}\n".encode())
    ser.close()


if __name__ == "__main__":
    main()
