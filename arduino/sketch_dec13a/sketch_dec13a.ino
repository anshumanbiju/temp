#include "DHT.h"

// --- Configuration ---
#define DHTPIN 2     // Digital pin connected to the DHT sensor
#define DHTTYPE DHT22   // DHT 22 (AM2302)

#define MQ7_PIN A0   // Analog pin for MQ-7 (CO)
#define MQ135_PIN A1 // Analog pin for MQ-135 (Air Quality)

// Initialize DHT sensor
DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(9600);
  Serial.println(F("Initializing sensors..."));

  dht.begin();
  
  // Allow sensors to warm up briefly (MQ sensors usually need 24h+ for full precision)
  Serial.println(F("Warming up sensors for 10 seconds..."));
  delay(10000); 
}

void loop() {
  float humidity = dht.readHumidity();
  float temperature = dht.readTemperature();

  if (isnan(humidity) || isnan(temperature)) {
    return;
  }

  int mq7_value = analogRead(MQ7_PIN);
  int mq135_value = analogRead(MQ135_PIN);

  // Send JSON
  Serial.print("{");
  Serial.print("\"temp\":"); Serial.print(temperature); Serial.print(",");
  Serial.print("\"hum\":"); Serial.print(humidity); Serial.print(",");
  Serial.print("\"co\":"); Serial.print(mq7_value); Serial.print(",");
  Serial.print("\"air\":"); Serial.print(mq135_value);
  Serial.println("}");

  delay(2000);
}

