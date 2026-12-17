# Smart Waste Sorter - versi Laptop + Arduino Uno (4 jenis)

Webcam laptop -> model AI (di laptop) -> perintah lewat USB -> Arduino Uno -> servo buka tutup tong + LCD.
Tanpa Raspberry Pi.

Jenis sampah: `hazardous`, `non-recyclable`, `organic`, `recyclable` (+ kelas `empty` = area scan kosong, WAJIB).

## Isi folder
- `arduino/smart_waste_sorter_uno/smart_waste_sorter_uno.ino` : sketsa Arduino Uno
- `laptop/collect_dataset.py` : ambil foto dataset dari webcam
- `laptop/test_arduino.py` : tes servo/LCD/sensor tanpa kamera
- `laptop/smart_waste_sorter_laptop.py` : program utama (kamera + model + Arduino)
- `laptop/labels.txt`, `laptop/requirements.txt`
- `training/train_waste_model.ipynb` : training di Google Colab
- `app/` : aplikasi Flutter (opsional), baca `app/lib/config.dart` untuk alamat Firebase

## Pin Arduino Uno
| Komponen | Pin |
|---|---|
| Servo 1-4 (hazardous, non-recyclable, organic, recyclable) sinyal | D2, D3, D4, D5 |
| HC-SR04 TRIG 1-4 | D6, D7, D8, D9 |
| HC-SR04 ECHO 1-4 | D10, D11, D12, D13 |
| LCD I2C SDA / SCL | A4 / A5 |
| USB ke laptop | port USB Uno (jangan pakai D0/D1) |

Daya: servo dari adaptor 5V (3-5A) lewat terminal block, GND adaptor WAJIB disambung ke GND Uno.
Sensor + LCD dari pin 5V/GND Uno. JANGAN sambung + adaptor ke pin 5V Uno.

## Langkah
1. Rakit sesuai tabel pin. Upload `.ino` dari Arduino IDE (Board: Arduino Uno; library: LiquidCrystal I2C by Frank de Brabander).
2. Tes: `cd laptop`, `pip install -r requirements.txt`, `python test_arduino.py`, ketik 1-4 dan lihat tutup membuka.
   Tutup Serial Monitor / Arduino IDE sebelum menjalankan skrip Python (port tidak boleh dipakai dua program).
3. Dataset: `python collect_dataset.py`. Posisikan webcam tetap, tekan 0-4 untuk menyimpan foto per kelas
   (`b` = burst otomatis). Minimal 150-300 foto per kelas, 300 untuk `empty`, variasi benda/sudut/cahaya.
   Gunakan latar dan posisi kamera SAMA seperti saat alat dipakai.
4. Zip folder `laptop/dataset` jadi `dataset.zip` (di dalam zip harus ada folder `dataset/`), buka
   `training/train_waste_model.ipynb` di Google Colab, jalankan semua sel, unduh `waste_model.tflite` dan `labels.txt`.
5. Taruh keduanya di folder `laptop/`, lalu `python smart_waste_sorter_laptop.py`. Tekan `q` di jendela kamera untuk berhenti.
6. Kalau sering salah/ragu: tambah foto kelas itu, latih ulang. Atur ambang di `smart_waste_sorter_laptop.py`
   (`DEFAULT_THRESHOLD`, `THRESHOLDS`, `STABLE_FRAMES`) dan sudut servo di `.ino` (`LID_OPEN`, `LID_CLOSED`).

## Catatan
- Pakai Python 3.11/3.12 bila `pip install tensorflow` gagal.
- Port Arduino dicari otomatis; bila gagal isi `SERIAL_PORT = "COM3"` (lihat Device Manager > Ports).
- Webcam laptop dipakai (`CAMERA_INDEX = 0`). Webcam USB tambahan biasanya index 1.
- Firebase/aplikasi opsional: isi `DB_URL` di skrip laptop. Aturan database terbuka hanya untuk uji coba.
- Kode belum diuji di perangkat keras asli; ikuti tes bertahap di atas.
