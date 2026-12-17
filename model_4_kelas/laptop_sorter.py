import cv2
import time
import serial
import numpy as np
import onnxruntime as ort

# --- 1. Configuration ---
SERIAL_PORT = "COM3"        # Windows: "COM3", "COM4", etc. | Mac/Linux: "/dev/ttyACM0"
BAUD_RATE = 9600
CAMERA_INDEX = 0            # 0 = built-in webcam, 1 = external USB webcam
CONFIDENCE_THRESHOLD = 0.70

CLASSES = ["Hazardous", "Non-Recyclable", "Organic", "Recyclable"]
# Single-character commands to send to Arduino Mega
COMMANDS = {
    "Hazardous": b"H",
    "Non-Recyclable": b"N",
    "Organic": b"O",
    "Recyclable": b"R",
    "Unknown": b"U"
}

# --- 2. Connect to Arduino Mega & Load ONNX Model ---
arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
time.sleep(2)  # Wait for Arduino Mega to reset after serial connection

session = ort.InferenceSession("iot_waste_classifier.onnx", providers=["CPUExecutionProvider"])
input_name = session.get_inputs()[0].name

mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
std = np.array([0.229, 0.224, 0.225], dtype=np.float32)

def preprocess(frame):
    img = cv2.resize(frame, (224, 224))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    img = (img - mean) / std
    img = np.transpose(img, (2, 0, 1))  # HWC -> CHW
    return np.expand_dims(img, axis=0)

def softmax(logits):
    exp = np.exp(logits - np.max(logits))
    return exp / exp.sum()

# --- 3. Main Camera Loop ---
cap = cv2.VideoCapture(CAMERA_INDEX)
print("Press SPACE to classify trash | Press Q to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("Smart Trash Sorter (Press SPACE to scan)", frame)
    key = cv2.waitKey(1) & 0xFF

    if key == ord(" "):  # Trigger scan (or replace with ultrasonic sensor trigger from Arduino)
        input_tensor = preprocess(frame)
        logits = session.run(None, {input_name: input_tensor})[0][0]
        probs = softmax(logits)
        
        top_idx = int(np.argmax(probs))
        top_prob = float(probs[top_idx])

        if top_prob < CONFIDENCE_THRESHOLD:
            result = "Unknown"
        else:
            result = CLASSES[top_idx]

        print(f"Detected: {result} ({top_prob*100:.1f}%) -> Sending '{COMMANDS[result].decode()}' to Arduino")
        arduino.write(COMMANDS[result])

    elif key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
arduino.close()