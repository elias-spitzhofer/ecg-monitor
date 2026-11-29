// ECG raw data streamer: ESP32 + AD8232
// Sends 250 samples per second over USB serial, one value per line.
//   0..4095 = raw ADC value (12 bit, approx. 0..3.3 V)
//   -1      = at least one electrode has no contact

const int PIN_ECG      = 34;   // AD8232 OUTPUT
const int PIN_LO_PLUS  = 32;   // AD8232 LO+
const int PIN_LO_MINUS = 33;   // AD8232 LO-

const unsigned long BAUD_RATE   = 115200;
const unsigned long SAMPLE_RATE = 250;                     // Hz
const unsigned long PERIOD_US   = 1000000UL / SAMPLE_RATE; // 4000 us

unsigned long nextSample;

void setup() {
  Serial.begin(BAUD_RATE);
  pinMode(PIN_LO_PLUS, INPUT);
  pinMode(PIN_LO_MINUS, INPUT);
  nextSample = micros();
}

void loop() {
  // Signed comparison so that micros() overflow does not cause problems
  if ((long)(micros() - nextSample) >= 0) {
    nextSample += PERIOD_US;  // fixed timing grid, no accumulating delays

    if (digitalRead(PIN_LO_PLUS) == HIGH || digitalRead(PIN_LO_MINUS) == HIGH) {
      Serial.println(-1);
    } else {
      Serial.println(analogRead(PIN_ECG));
    }
  }
}