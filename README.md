# Smart Waste Sorter IoT

An AI-powered waste sorting system designed to automatically identify and separate waste into four categories: **Hazardous, Non-Recyclable, Organic, and Recyclable**.

The original project concept combines computer vision, Arduino-based automation, and ultrasonic sensors to create a smart waste sorting system with four dedicated compartments. Each compartment is controlled by an individual servo motor, while ultrasonic sensors monitor the waste level in each bin.

Due to the limited preparation time before the project exhibition, a simplified implementation was developed using Arduino Mega 2560 and a single servo-controlled lid. This version was used to demonstrate the core AI classification and hardware communication workflow. The original four-servo Arduino Uno concept remains the primary design goal of the project.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Original Project Concept](#original-project-concept)
- [How the Original System Works](#how-the-original-system-works)
- [Waste Categories](#waste-categories)
- [System Architecture](#system-architecture)
- [Hardware Components](#hardware-components)
- [Original Arduino Uno Design](#original-arduino-uno-design)
- [Exhibition Implementation](#exhibition-implementation)
- [AI Model and Computer Vision](#ai-model-and-computer-vision)
- [Software and Technologies](#software-and-technologies)
- [Repository Structure](#repository-structure)
- [Installation and Setup](#installation-and-setup)
- [Dataset Collection and Model Training](#dataset-collection-and-model-training)
- [Flutter Dashboard](#flutter-dashboard)
- [Development Notes](#development-notes)

## Project Overview

Smart Waste Sorter IoT is a project that aims to improve waste management through artificial intelligence and the Internet of Things (IoT).

The system uses a camera to capture waste images and an AI model to classify each item into one of four waste categories. Based on the classification result, a microcontroller controls the sorting mechanism to direct the waste into its corresponding compartment.

The project was initially designed around an **Arduino Uno with four servo motors and four ultrasonic sensors**. Each servo is assigned to a specific waste category, allowing the system to operate four separate compartments. The ultrasonic sensors are intended to monitor the fill level of each compartment.

The project also includes a Python-based application for image classification and an optional Flutter dashboard connected to Firebase Realtime Database for monitoring waste records and bin status.

## Original Project Concept

The original and intended design of this project is a four-compartment automatic waste sorting system.

Unlike a simple smart bin that only opens and closes one lid, the original concept aims to physically separate waste into four different categories. Each category has its own compartment and servo-controlled mechanism.

The main objectives are:

- Automatically classify waste using an AI-based computer vision model.
- Separate waste into four dedicated categories.
- Use four servo motors to control the individual sorting compartments.
- Monitor the fill level of each compartment using four ultrasonic sensors.
- Display system information and sorting status.
- Support waste monitoring through an IoT-based dashboard.

### Original Sorting Mechanism

| Waste Category | Servo Motor | Ultrasonic Sensor |
|---|---|---|
| Hazardous | Servo 1 | Sensor 1 |
| Non-Recyclable | Servo 2 | Sensor 2 |
| Organic | Servo 3 | Sensor 3 |
| Recyclable | Servo 4 | Sensor 4 |

Each servo motor is responsible for operating the mechanism of its corresponding waste compartment. When the AI model identifies an item, the controller activates the servo assigned to that category.

The ultrasonic sensor associated with each compartment measures the distance between the sensor and the waste surface. This measurement can be used to estimate how full the compartment is.

## How the Original System Works

The intended system follows these steps:

1. **Waste Detection:** A webcam captures an image of the waste placed in front of the system.
2. **Image Processing:** The Python application processes the image using OpenCV.
3. **AI Classification:** The trained image classification model predicts the waste category.
4. **Serial Communication:** The predicted category is sent from the laptop to the Arduino through USB serial communication.
5. **Waste Sorting:** Arduino identifies the category and activates the corresponding servo motor.
6. **Compartment Monitoring:** The four ultrasonic sensors measure the fill level of their respective compartments.
7. **Data Monitoring:** Waste classification results and bin-level information can be sent to Firebase and displayed through the Flutter dashboard.

This workflow represents the intended four-compartment design. The actual hardware implementation and available firmware in each version may differ.

## Waste Categories

The AI model is designed to recognize four main types of waste:

| Category | Description |
|---|---|
| Hazardous | Waste that may contain dangerous or harmful materials and requires special handling. |
| Non-Recyclable | Waste that cannot be processed through conventional recycling methods. |
| Organic | Biodegradable waste such as food scraps and other organic materials. |
| Recyclable | Materials that can be collected and processed for recycling. |

The laptop TensorFlow Lite workflow also includes an `empty` label, which represents an empty scanning area rather than a waste category.

## System Architecture

The intended architecture combines AI classification and embedded hardware control.

```text
             Waste Item
                 |
                 v
             Webcam
                 |
                 v
          Python Application
             (OpenCV)
                 |
                 v
        AI Image Classification
                 |
                 v
          Predicted Category
                 |
                 v
          USB Serial (9600)
                 |
                 v
            Arduino Uno
                 |
       +---------+---------+
       |         |         |
       v         v         v
    Servo 1   Servo 2   Servo 3   Servo 4
       |         |         |         |
       v         v         v         v
   Hazardous  Non-Rec.  Organic  Recyclable
   Compartment Compartment Compartment Compartment

   Ultrasonic Sensors monitor each compartment
                 |
                 v
       IoT Data / Firebase
                 |
                 v
          Flutter Dashboard
```

The diagram describes the original target architecture. The current repository also contains a simplified Arduino Mega implementation for the exhibition.

## Hardware Components

The original design is based on the following components:

| Component | Quantity | Purpose |
|---|---:|---|
| Arduino Uno | 1 | Main controller for the sorting mechanism |
| Servo Motor | 4 | Controls the four individual sorting compartments |
| HC-SR04 Ultrasonic Sensor | 4 | Measures the fill level of each compartment |
| Webcam | 1 | Captures waste images for AI classification |
| Laptop / PC | 1 | Runs the Python application and AI model |
| LCD I2C | 1 | Displays system information |
| External Power Supply | As required | Provides sufficient power for the servo motors |
| USB Cable | 1 | Connects the laptop and Arduino |

**Hardware note:** Servo motors should use a suitable external power supply. Connect the external supply ground to Arduino GND. Do not power multiple servos directly from the Arduino 5V pin. Confirm the actual pin mapping and power requirements before assembling the circuit.

## Original Arduino Uno Design

The original implementation is stored in the `versi_lama_Uno/` directory.

This version represents the initial hardware concept and intended functionality of the project. It was designed around four servo motors and four HC-SR04 ultrasonic sensors, with each servo and sensor assigned to one waste compartment.

### Main Design Goals

- Four independent waste compartments.
- Individual servo control for each waste category.
- Four ultrasonic sensors for compartment fill-level monitoring.
- Automatic sorting based on the AI classification result.
- A more complete waste separation mechanism.

### Why Arduino Uno?

Arduino Uno was selected for the original prototype because it provides the microcontroller functionality needed to coordinate the sorting mechanism, servo motors, and ultrasonic sensors.

The original design focuses on controlling separate compartments rather than simply opening a single bin lid.

**Important:** The Uno implementation is retained as the original project concept and development reference. Check the files in `versi_lama_Uno/` for the actual firmware and implementation details.

## Exhibition Implementation

Due to the limited time available before the project exhibition, the original four-servo mechanism could not be completed within the preparation schedule.

To ensure that the project could still be demonstrated, a simplified implementation was developed using **Arduino Mega 2560 with one servo motor**.

This version focuses on demonstrating the essential workflow: AI-based waste classification, serial communication between the laptop and Arduino, and a servo-controlled bin lid.

### Differences Between the Original Concept and Exhibition Version

| Feature | Original Concept | Exhibition Implementation |
|---|---|---|
| Microcontroller | Arduino Uno | Arduino Mega 2560 |
| Servo Motors | 4 | 1 |
| Ultrasonic Sensors | 4 HC-SR04 | Not implemented in the current Mega sketch |
| Waste Compartments | 4 dedicated compartments | Simplified single-bin lid mechanism |
| Sorting Mechanism | Individual servo for each category | One servo opens and closes the lid |
| AI Classification | Four waste categories | Four waste categories |
| Main Objective | Fully automated waste separation | Demonstrate AI classification and hardware integration |

The Mega version should not be interpreted as the final intended sorting mechanism. It was a practical adaptation made for the exhibition deadline. The four-servo design remains the original direction of the project.

The current Mega firmware is located in `arduino/smart_waste_sorter_mega.ino`.

## AI Model and Computer Vision

The project uses a computer vision pipeline to identify waste from camera images.

The main laptop implementation uses:

- **Python** for application logic.
- **OpenCV** for webcam access and image processing.
- **TensorFlow Lite** for model inference.
- **NumPy** for image preprocessing and numerical operations.
- **PySerial** for communication with the Arduino.

The main TensorFlow Lite application checks prediction confidence and requires consistent predictions across multiple frames before sending a category to the Arduino. This helps reduce accidental sorting decisions caused by unstable predictions.

### Separate Four-Class ONNX Implementation

The `model_4_kelas/` directory contains a separate four-class model workflow using ONNX Runtime. Its configuration describes an EfficientNet-B0 model with four output classes and a 224 × 224 input size.

This is a separate implementation from the main TensorFlow Lite workflow in `laptop/`. The model files and dependencies for this ONNX workflow must be prepared separately.

## Software and Technologies

| Technology | Purpose |
|---|---|
| Python | Main application and model integration |
| OpenCV | Webcam capture and image processing |
| TensorFlow Lite | Waste image classification in the main laptop workflow |
| ONNX Runtime | Separate four-class inference implementation |
| NumPy | Image preprocessing and numerical operations |
| PySerial | Laptop-to-Arduino serial communication |
| Arduino IDE | Microcontroller firmware development |
| Arduino Uno | Original hardware concept |
| Arduino Mega 2560 | Exhibition implementation |
| Flutter | Monitoring dashboard |
| Firebase Realtime Database | Optional IoT data storage |

## Repository Structure

```text
smart-waste-sorter-iot/
│
├── app/
│   ├── lib/
│   │   ├── main.dart
│   │   └── config.dart
│   ├── pubspec.yaml
│   ├── setup.bat
│   └── setup.sh
│
├── arduino/
│   └── smart_waste_sorter_mega.ino
│
├── laptop/
│   ├── collect_dataset.py
│   ├── labels.txt
│   ├── requirements.txt
│   ├── smart_waste_sorter_laptop.py
│   └── test_arduino.py
│
├── model_4_kelas/
│   ├── export_model.py
│   ├── laptop_sorter.py
│   └── model_config.json
│
├── training/
│   └── train_waste_model.ipynb
│
└── versi_lama_Uno/
    ├── README.md
    ├── smart_waste_sorter_laptop.py
    └── smart_waste_sorter_uno.ino
```

### Folder Description

- `versi_lama_Uno/`: Original Arduino Uno development version, representing the intended four-servo and four-ultrasonic-sensor concept.
- `arduino/`: Arduino Mega firmware used for the simplified exhibition implementation.
- `laptop/`: Python application for webcam-based classification, dataset collection, and Arduino communication.
- `model_4_kelas/`: Separate four-class ONNX model implementation and export utility.
- `training/`: Jupyter Notebook used for model training.
- `app/`: Flutter dashboard for displaying waste statistics, bin status, and recent activity.

## Installation and Setup

The following instructions describe the main laptop and Arduino Mega exhibition implementation currently available in the repository. The original Uno version has its own firmware and setup notes in `versi_lama_Uno/README.md`.

### 1. Clone the Repository

```bash
git clone https://github.com/filemonmatthew-hub/smart-waste-sorter-iot.git
cd smart-waste-sorter-iot
```

### 2. Upload Arduino Mega Firmware

1. Open Arduino IDE.
2. Open `arduino/smart_waste_sorter_mega.ino`.
3. Select Arduino Mega 2560 as the board.
4. Install the Servo and LiquidCrystal_I2C libraries.
5. Select the correct COM port and upload the sketch.

The firmware uses a baud rate of 9600 and accepts newline-terminated text commands:

```text
hazardous
non-recyclable
organic
recyclable
unknown
```

### 3. Install Python Dependencies

Open a terminal:

```bash
cd laptop
python -m venv .venv
```

Activate the virtual environment.

**Windows:**

```powershell
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Python 3.11 or 3.12 is recommended by the main laptop script.

### 4. Prepare the AI Model

Place the trained TensorFlow Lite model named `waste_model.tflite` in the `laptop/` directory. Ensure that `labels.txt` matches the model output order.

### 5. Connect and Run

1. Connect Arduino Mega to the laptop using a USB data cable.
2. Close Arduino IDE Serial Monitor.
3. Ensure the webcam is available.
4. Run the Python application:

```bash
python smart_waste_sorter_laptop.py
```

The application attempts to detect the Arduino port automatically. If necessary, configure `SERIAL_PORT` in the Python script manually.

Press **Q** in the camera preview window to stop the application.

## Dataset Collection and Model Training

The project includes a webcam-based dataset collection script.

From the `laptop/` directory, run:

```bash
python collect_dataset.py
```

Use the following keyboard controls in the camera window:

| Key | Class |
|---|---|
| 0 | empty |
| 1 | hazardous |
| 2 | non-recyclable |
| 3 | organic |
| 4 | recyclable |
| b | Toggle burst capture |
| q | Quit |

Images are saved in `laptop/dataset/`. The training notebook is located at `training/train_waste_model.ipynb`.

After training, place the exported `waste_model.tflite` and matching `labels.txt` in the `laptop/` directory.

## Flutter Dashboard

The optional Flutter dashboard is located in `app/`. It reads data from Firebase Realtime Database and displays:

- Total waste items for today or the last seven days.
- Waste counts by category.
- Bin fill-level information when available.
- Recent classification activity and confidence values.

To configure the dashboard:

1. Open `app/lib/config.dart`.
2. Replace the placeholder `kDbUrl` with your Firebase Realtime Database URL.
3. Configure `kDbAuth` if authentication is required.
4. Run the setup helper in the `app/` directory.

**Windows:**

```bat
setup.bat
```

**macOS / Linux:**

```bash
bash setup.sh
```

Then run:

```bash
flutter run
```

Configure Firebase security rules appropriately. Do not use public read/write rules in a production environment.

## Development Notes

The project repository preserves both the original design direction and the exhibition implementation.

The **original four-servo Arduino Uno concept** describes the intended complete sorting system: four dedicated compartments, four servo motors, and four ultrasonic sensors.

The **Arduino Mega one-servo implementation** was developed as a simplified demonstration because of the limited time before the exhibition. It demonstrates the AI classification and microcontroller integration, but it does not implement the complete four-compartment sorting mechanism.

Future development can continue from the original concept by completing the four-servo control, integrating all four ultrasonic sensors, and connecting the compartment status to the IoT dashboard.

---

**Project Repository:** [Smart Waste Sorter IoT](https://github.com/filemonmatthew-hub/smart-waste-sorter-iot)


## Disclaimer and Future Development

This project is currently a prototype developed as part of an ongoing learning and development process. Although the system demonstrates the integration of artificial intelligence, computer vision, and IoT-based hardware, there are still several aspects that can be improved and refined.

Some features may not work perfectly, and certain technical issues or errors may still exist due to limitations encountered during the development and testing process. These are part of the challenges and learning experiences involved in building the project.

### Future Improvements

There are several opportunities for further development:

- **Complete Four-Servo Mechanism:** Fully implement the original four-servo sorting system with dedicated compartments for each waste category.
- **Ultrasonic Sensor Integration:** Improve waste-level monitoring using four ultrasonic sensors.
- **AI Model Optimization:** Improve classification accuracy by expanding the dataset and refining model training.
- **Hardware Reliability:** Improve the mechanical structure, wiring, and overall system stability.
- **Dashboard Enhancement:** Add more monitoring features and improve real-time data visualization.
- **System Integration:** Improve communication between the AI model, microcontroller, sensors, and dashboard.

This project is continuously open to improvements, modifications, and further experimentation. Any existing limitations or errors are acknowledged as part of the prototyping process and provide opportunities for future development.

Contributions, feedback, and suggestions are always welcome.
