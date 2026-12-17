
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <Servo.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);
Servo lidServo;

const int SERVO_PIN = 2;

// Continuous rotation servo
const int SERVO_STOP = 1500;
const int SERVO_OPEN = 1600;
const int SERVO_CLOSE = 1400;

// Durasi gerakan servo
const unsigned long MOVE_DURATION = 500;
const unsigned long OPEN_TIME = 5000;

bool servoAttached = false;
bool lidOpen = false;
bool moving = false;

unsigned long moveStartTime = 0;
unsigned long openStartTime = 0;

enum State {
  IDLE,
  OPENING,
  WAITING,
  CLOSING
};

State currentState = IDLE;

void stopServo() {
  if (servoAttached) {
    lidServo.writeMicroseconds(SERVO_STOP);
    delay(100);
    lidServo.detach();
    servoAttached = false;
  }

  moving = false;
}

void startMovement(int pulse) {
  if (!servoAttached) {
    lidServo.attach(SERVO_PIN);
    servoAttached = true;
  }

  lidServo.writeMicroseconds(pulse);
  moveStartTime = millis();
  moving = true;
}

void openLid(String category) {
  if (currentState != IDLE) return;

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Detected:");

  lcd.setCursor(0, 1);
  lcd.print(category);

  startMovement(SERVO_OPEN);
  currentState = OPENING;

  Serial.println("OPENING");
}

void processCommand(String command) {
  command.trim();
  command.toLowerCase();

  if (command == "hazardous" ||
      command == "non-recyclable" ||
      command == "organic" ||
      command == "recyclable" ||
      command == "test") {

    openLid(command);
  }

  else if (command == "unknown") {
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("Tidak Dikenali");
    lcd.setCursor(0, 1);
    lcd.print("Scan Ulang");

    Serial.println("UNKNOWN");
  }
}

void setup() {
  Serial.begin(9600);

  lcd.init();
  lcd.backlight();

  lcd.setCursor(0, 0);
  lcd.print("Smart Waste");
  lcd.setCursor(0, 1);
  lcd.print("Ready");

  Serial.println("READY");
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    processCommand(command);
  }

  switch (currentState) {

    case OPENING:
      if (millis() - moveStartTime >= MOVE_DURATION) {
        stopServo();

        lidOpen = true;
        openStartTime = millis();
        currentState = WAITING;

        Serial.println("OPEN");
      }
      break;

    case WAITING:
      if (millis() - openStartTime >= OPEN_TIME) {
        startMovement(SERVO_CLOSE);
        currentState = CLOSING;
      }
      break;

    case CLOSING:
      if (millis() - moveStartTime >= MOVE_DURATION) {
        stopServo();

        lidOpen = false;
        currentState = IDLE;

        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("Smart Waste");
        lcd.setCursor(0, 1);
        lcd.print("Ready");

        Serial.println("CLOSED");
      }
      break;

    case IDLE:
      break;
  }
}