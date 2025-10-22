#include <Wire.h>
#include "MAX30100_PulseOximeter.h"
#include <OneWire.h>
#include <DallasTemperature.h>

#define REPORTING_PERIOD_MS 10000  // 10 seconds

// MAX30100 Setup
PulseOximeter pox;
uint32_t tsLastReport = 0;

// DS18B20 Setup
#define ONE_WIRE_BUS 2
OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature sensors(&oneWire);

void setup() {
  Serial.begin(9600);
  
  // Initialize MAX30100
  if (!pox.begin()) {
    Serial.println("MAX30100 FAILED");
    while (1);
  }
  
  // Initialize DS18B20
  sensors.begin();
}

void loop() {
  pox.update();
  sensors.requestTemperatures();
  
  if (millis() - tsLastReport > REPORTING_PERIOD_MS) {
    float heartRate = pox.getHeartRate();
    float spo2 = pox.getSpO2();
    float temp = sensors.getTempCByIndex(0);

    // Send data to Python via Serial
    Serial.print(String(millis() / 1000));  // Time in seconds
    Serial.print(",");
    Serial.print(heartRate);
    Serial.print(",");
    Serial.print(spo2);
    Serial.print(",");
    Serial.println(temp);

    tsLastReport = millis();
  }
}