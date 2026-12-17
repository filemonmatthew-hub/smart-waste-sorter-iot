# Smart Waste Sorter IoT

An AI-powered smart waste sorting system that classifies waste through a laptop webcam, communicates the predicted category to an Arduino Mega, and automatically controls a servo-operated bin lid. The project also includes an optional Flutter dashboard for monitoring waste records and bin-level data through Firebase Realtime Database.

## Overview

Smart Waste Sorter combines computer vision, embedded systems, and IoT to make waste separation more practical. The laptop runs an image-classification model and sends the predicted waste category to the Arduino over USB serial communication. The Arduino displays the detected category on an I2C LCD and operates the lid mechanism.

The main laptop workflow uses a TensorFlow Lite model. The repository also contains a separate four-class ONNX implementation under `model_4_kelas/` and an older Arduino Uno version under `versi_lama_Uno/`.

## Features

- Real-time waste classification using a laptop webcam and a TensorFlow Lite model.
- Four waste categories: hazardous, non-recyclable, organic, and recyclable.
- Confidence threshold and stable-frame checks to reduce unreliable predictions.
- Serial communication between Python and Arduino Mega at 9600 baud.
- Servo-controlled lid with an LCD status display.
- Local event logging to `events.csv`.
- Optional Firebase Realtime Database integration for waste events and bin-level readings.
- Flutter dashboard showing waste totals, category breakdown, bin status, and recent activity.

## System Architecture

```text
Laptop Webcam
     |
     v
Python + OpenCV
     |
     v
TensorFlow Lite Classification Model
     |
     | waste label + newline (USB Serial, 9600 baud)
     v
Arduino Mega 2560
     |                 |
     v                 v
Servo-controlled     I2C LCD
bin lid               display
     |
     v
Waste sorting process

Python application ---> events.csv
         |
         +-----------> Firebase Realtime Database (optional)
                                  |
                                  v
                            Flutter Dashboard
```

## Waste Categories

| Label | Description |
| --- | --- |
| `hazardous` | Potentially hazardous waste |
| `non-recyclable` | Waste that cannot be conventionally recycled |
| `organic` | Biodegradable or organic waste |
| `recyclable` | Waste suitable for recycling |
| `empty` | No waste detected; used by the model as an idle/background class |

The laptop model's `labels.txt` includes `empty` in addition to the four waste categories. The Arduino receives the four waste labels or `unknown`.

## Repository Structure

```text
smart-waste-sorter-iot/
├── app/                         # Flutter monitoring dashboard
│   ├── lib/
│   │   ├── main.dart            # Dashboard UI and Firebase data access
│   │   └── config.dart          # Firebase URL and optional auth
│   ├── pubspec.yaml
│   ├── setup.bat                # Windows setup helper
│   └── setup.sh                 # macOS/Linux setup helper
├── arduino/
│   └── smart_waste_sorter_mega.ino
├── laptop/
│   ├── smart_waste_sorter_laptop.py  # Main webcam + TFLite + serial program
│   ├── collect_dataset.py            # Webcam dataset collection
│   ├── test_arduino.py               # Arduino communication test
│   ├── labels.txt
│   └── requirements.txt
├── model_4_kelas/               # Separate four-class ONNX implementation
│   ├── laptop_sorter.py
│   ├── export_model.py
│   └── model_config.json
├── training/
│   └── train_waste_model.ipynb  # Model training notebook
└── versi_lama_Uno/              # Older Arduino Uno implementation
```

## Hardware

The primary implementation uses:

- Arduino Mega 2560
- Laptop or PC with a webcam
- Continuous-rotation servo motor for the bin lid
- 16x2 I2C LCD module
- USB data cable between the laptop and Arduino
- External regulated power supply suitable for the servo

### Arduino Mega Pin Configuration

| Component | Arduino Mega pin |
| --- | --- |
| Servo signal | D2 |
| LCD SDA | SDA |
| LCD SCL | SCL |
| USB serial | USB port |

The LCD is configured with I2C address `0x27`. If your module uses a different address, update the address in the Arduino sketch.

> **Power note:** Do not power a servo directly from the Arduino 5V pin. Use a suitable external supply for the servo and connect the supply ground (GND) to Arduino GND. Check the servo's voltage and current requirements before wiring.

## Software Requirements

### Laptop application

- Python 3.11 or 3.12 (recommended by the project script)
- A working webcam
- Arduino IDE
- Arduino Mega USB driver, if required by your board
- Python packages listed in `laptop/requirements.txt`
- A trained TensorFlow Lite model named `waste_model.tflite`

### Arduino libraries

Install these libraries through the Arduino IDE Library Manager:

- Servo
- LiquidCrystal_I2C

The `Wire` library is included with the Arduino environment.

### Flutter dashboard (optional)

- Flutter SDK compatible with Dart SDK `>=3.4.0 <4.0.0`
- Android development environment / Android Studio
- Firebase Realtime Database project

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/filemonmatthew-hub/smart-waste-sorter-iot.git
cd smart-waste-sorter-iot
```

### 2. Prepare the Arduino Mega

1. Open `arduino/smart_waste_sorter_mega.ino` in Arduino IDE.
2. Select **Arduino Mega or Mega 2560** and the correct port.
3. Install the required libraries.
4. Upload the sketch to the board.
5. Keep the baud rate at **9600** to match the Python application.

The firmware accepts newline-terminated text commands: `hazardous`, `non-recyclable`, `organic`, `recyclable`, `test`, and `unknown`.

### 3. Install Python dependencies

Open a terminal in the repository root:

```bash
cd laptop
python -m venv .venv
```

Activate the environment:

**Windows**

```powershell
.venv\Scripts\activate
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Add the trained model

Place the trained TensorFlow Lite model in the `laptop/` directory:

```text
laptop/
├── waste_model.tflite
├── labels.txt
└── smart_waste_sorter_laptop.py
```

The model file is not currently included in the repository, so it must be supplied or generated through the training workflow. Make sure the model output order matches `laptop/labels.txt`.

### 5. Connect and run

1. Connect the Arduino Mega to the laptop using a USB data cable.
2. Close Arduino IDE Serial Monitor and any other application using the Arduino serial port.
3. Confirm that the webcam is available.
4. Run:

```bash
python smart_waste_sorter_laptop.py
```

The script attempts to detect the Arduino serial port automatically. To select a port manually, edit `SERIAL_PORT` in `laptop/smart_waste_sorter_laptop.py`, for example `COM3` on Windows or `/dev/ttyACM0` on Linux.

The webcam preview displays the predicted label and confidence. Press **Q** in the preview window to stop the application.

## Dataset Collection and Model Training

The repository includes `laptop/collect_dataset.py` for collecting images from a webcam. From the `laptop/` directory, run:

```bash
python collect_dataset.py
```

Use the keys shown in the camera window to save images for each class:

| Key | Class |
| --- | --- |
| `0` | empty |
| `1` | hazardous |
| `2` | non-recyclable |
| `3` | organic |
| `4` | recyclable |
| `b` | Toggle automatic burst capture |
| `q` | Quit |

Collected images are saved in `laptop/dataset/`. The training notebook is located at `training/train_waste_model.ipynb`. After training, place the exported `waste_model.tflite` and matching `labels.txt` in the `laptop/` directory.

Use varied images, lighting, backgrounds, and object orientations. Keep the camera position and waste presentation reasonably consistent with the actual sorting setup.

## Flutter Dashboard (Optional)

The Flutter application is located in `app/`. It reads event and level data from Firebase Realtime Database and displays:

- Total waste items for today or the last seven days.
- Counts by waste category.
- Bin level status.
- Recent classification activity and confidence values.

1. Install Flutter and ensure the `flutter` command is available in your terminal.
2. Open `app/lib/config.dart`.
3. Replace the placeholder `kDbUrl` with your Firebase Realtime Database URL. Set `kDbAuth` only when your database requires the configured authentication token.
4. Run the setup helper from the `app/` folder.

   **Windows**

   ```bat
   setup.bat
   ```

   **macOS / Linux**

   ```bash
   bash setup.sh
   ```

5. Start the Flutter application:

```bash
flutter run
```

The dashboard expects event records under `events` with `time`, `type`, and `confidence` fields, and level values under `levels`. Configure Firebase access rules securely; do not use public read/write rules for a production deployment.

## Configuration

Common settings are defined near the top of `laptop/smart_waste_sorter_laptop.py`:

| Setting | Purpose |
| --- | --- |
| `SERIAL_PORT` | Serial port; empty string enables automatic detection |
| `BAUD` | Serial baud rate (default: 9600) |
| `CAMERA_INDEX` | Webcam index (default: 0) |
| `DEFAULT_THRESHOLD` | Minimum prediction confidence for normal classes |
| `THRESHOLDS` | Per-class confidence overrides |
| `STABLE_FRAMES` | Number of consistent frames required before sending a label |
| `COOLDOWN_S` | Delay after a sorting action |
| `DB_URL` | Optional Firebase Realtime Database URL |
| `DB_AUTH` | Optional Firebase authentication token |

The Arduino sketch controls servo timing through `MOVE_DURATION` and `OPEN_TIME`. Adjust these values only after testing the mechanical lid safely.

## Serial Communication

The laptop sends one category per line to the Arduino at 9600 baud. Example:

```text
organic\n
```

The Arduino reports status messages such as `READY`, `OPENING`, `OPEN`, `CLOSED`, and `UNKNOWN`.

## Troubleshooting

| Issue | Things to check |
| --- | --- |
| Arduino not detected | Check the USB data cable, board driver, selected port, and `SERIAL_PORT` setting. |
| Serial port is busy | Close Arduino Serial Monitor and other programs using the port. |
| Webcam not found | Check camera permissions and change `CAMERA_INDEX`. |
| Model file missing | Ensure `waste_model.tflite` is in `laptop/` and named correctly. |
| Poor classification | Check label order, collect more representative images, retrain, and tune confidence thresholds. |
| LCD shows no text | Check SDA/SCL wiring, power, contrast, and I2C address. |
| Servo does not move reliably | Use an appropriate external power supply and connect the grounds together. |
| Dashboard has no data | Verify the Firebase URL, database rules, and the presence of `events` and `levels` records. |

## Additional Implementations

- `model_4_kelas/` contains a separate four-class ONNX inference script and model export utility. It expects its ONNX model and required Python packages to be prepared separately; it is not the main TensorFlow Lite laptop workflow described above.
- `versi_lama_Uno/` contains an older Arduino Uno implementation. Refer to the README inside that folder for its own wiring and setup instructions.

### Legacy Version – Arduino Uno

The `versi_lama_Uno/` folder contains an earlier development version of the Smart Waste Sorter using Arduino Uno. This version was developed as an initial prototype before the system was upgraded to Arduino Mega 2560.

It is kept in the repository for documentation and development history. The main and recommended implementation is the Arduino Mega version located in the `arduino/` folder.

## Project Status

This repository contains the project source code, model-training workflow, embedded firmware, and optional dashboard. Hardware behavior depends on the assembled components, trained model, wiring, and local configuration. Test the system in stages before operating it unattended.

## License

No license file is currently specified in this repository. Contact the repository owner before redistributing or reusing the project code.
