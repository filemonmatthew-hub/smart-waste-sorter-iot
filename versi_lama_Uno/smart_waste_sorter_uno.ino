// Smart waste sorter - Arduino UNO (versi 4 jenis sampah)
// Library: Servo (bawaan), Wire (bawaan), "LiquidCrystal I2C" (Frank de Brabander)
//
// Protokol serial (9600 baud, akhiri tiap baris dengan newline):
//   PC/Pi -> Arduino : "hazardous" | "non-recyclable" | "organic" | "recyclable" | "unknown"
//   Arduino -> PC/Pi : "OK:organic", "LEVEL:organic=23" (cm), "FULL:organic"
//
// Pin Arduino UNO (D0/D1 dipakai USB serial, JANGAN dipakai):
//   Servo   : D2, D3, D4, D5
//   TRIG    : D6, D7, D8, D9
//   ECHO    : D10, D11, D12, D13
//   LCD I2C : SDA = A4, SCL = A5

#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <Servo.h>

const uint8_t N = 4;
const char* NAMES[N] = {"hazardous", "non-recyclable", "organic", "recyclable"};

const uint8_t SERVO_PIN[N] = {2, 3, 4, 5};
const uint8_t TRIG_PIN[N]  = {6, 7, 8, 9};
const uint8_t ECHO_PIN[N]  = {10, 11, 12, 13};

const int LID_CLOSED = 0;                      // sudut servo saat tutup tertutup (kalibrasi sendiri)
const int LID_OPEN = 90;                       // sudut servo saat tutup terbuka
const unsigned long OPEN_MS = 5000;            // lama tutup terbuka
const unsigned long LEVEL_EVERY_MS = 10000;    // interval laporan isi tong
const int FULL_CM = 8;                         // jarak sensor ke sampah di bawah ini = tong penuh

LiquidCrystal_I2C lcd(0x27, 16, 2);            // ganti ke 0x3F bila LCD tidak menyala
Servo lids[N];

int openIdx = -1;
unsigned long openedAt = 0;
unsigned long lastLevel = 0;
String line = "";

void showMessage(const String& a, const String& b) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(a);
  lcd.setCursor(0, 1);
  lcd.print(b);
}

void showIdle() {
  showMessage("Scan sampah", "di depan kamera");
}

long readCm(uint8_t i) {
  digitalWrite(TRIG_PIN[i], LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN[i], HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN[i], LOW);
  long us = pulseIn(ECHO_PIN[i], HIGH, 30000UL);
  if (us == 0) return -1;
  return us / 58;
}

void closeLid() {
  if (openIdx >= 0) {
    lids[openIdx].write(LID_CLOSED);
    openIdx = -1;
  }
}

void openLid(int idx) {
  closeLid();
  lids[idx].write(LID_OPEN);
  openIdx = idx;
  openedAt = millis();
  showMessage(NAMES[idx], "Silakan buang");
}

int findType(const String& s) {
  for (uint8_t i = 0; i < N; i++) {
    if (s == NAMES[i]) return i;
  }
  return -1;
}

void handleLine(String s) {
  s.trim();
  s.toLowerCase();
  if (s.length() == 0) return;

  int idx = findType(s);
  if (idx >= 0) {
    openLid(idx);
    Serial.print("OK:");
    Serial.println(NAMES[idx]);
  } else {
    closeLid();
    showMessage("Tidak yakin", "Scan ulang");
    Serial.println("UNKNOWN");
    openedAt = millis();
  }
}

void reportLevels() {
  for (uint8_t i = 0; i < N; i++) {
    long cm = readCm(i);
    Serial.print("LEVEL:");
    Serial.print(NAMES[i]);
    Serial.print("=");
    Serial.println(cm);
    if (cm > 0 && cm < FULL_CM) {
      Serial.print("FULL:");
      Serial.println(NAMES[i]);
    }
    delay(50);
  }
}

void setup() {
  Serial.begin(9600);

  lcd.init();
  lcd.backlight();
  showMessage("Memulai...", "");

  for (uint8_t i = 0; i < N; i++) {
    pinMode(TRIG_PIN[i], OUTPUT);
    pinMode(ECHO_PIN[i], INPUT);
    lids[i].attach(SERVO_PIN[i]);
    lids[i].write(LID_CLOSED);
    delay(300);  // gerakkan satu per satu agar arus awal tidak melonjak
  }

  showIdle();
}

void loop() {
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\n') {
      handleLine(line);
      line = "";
    } else if (c != '\r') {
      line += c;
      if (line.length() > 32) line = "";
    }
  }

  if (openIdx >= 0 && millis() - openedAt >= OPEN_MS) {
    closeLid();
    showIdle();
  } else if (openIdx < 0 && millis() - openedAt >= 3000 && openedAt != 0) {
    showIdle();
    openedAt = 0;
  }

  if (openIdx < 0 && millis() - lastLevel >= LEVEL_EVERY_MS) {
    lastLevel = millis();
    reportLevels();
  }
}
