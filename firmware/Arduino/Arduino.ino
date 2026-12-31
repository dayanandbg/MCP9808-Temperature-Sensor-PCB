#include <Wire.h>
constexpr uint8_t ADDR = 0x18;

bool readReg16(uint8_t reg, uint16_t &word) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(ADDR, (uint8_t)2) != 2) return false;
  word = (uint16_t(Wire.read()) << 8) | uint8_t(Wire.read());
  return true;
}
float decodeTemp(uint16_t raw) {
  int16_t signed13 = int16_t(raw & 0x1FFF);
  if (signed13 & 0x1000) signed13 -= 0x2000;
  return signed13 / 16.0f;
}
void setup() {
  Serial.begin(115200);
  Wire.begin(); // select appropriate host I2C pins for your board
  Wire.setClock(100000);
  delay(500);
  uint16_t m, d;
  if (readReg16(0x06, m) && readReg16(0x07, d) && m == 0x0054 && (d >> 8) == 0x04) {
    Serial.println("MCP9808 detected at 0x18");
  } else {
    Serial.println("Sensor ID check failed; check 3.3 V, ground and I2C wiring");
  }
}
void loop() {
  uint16_t raw;
  if (readReg16(0x05, raw)) {
    Serial.print("Temperature: "); Serial.print(decodeTemp(raw), 4); Serial.println(" C");
  } else Serial.println("I2C read failed");
  delay(1000);
}
