# ECG Monitor

A personal project to build my own ECG (electrocardiogram) device — from the hardware circuit to the software that analyses the signal.

## How it works

```
Electrodes → AD8232 (analog front end) → ESP32 (ADC, 250 Hz) → USB serial → Laptop (Java analysis)
```

1. The **AD8232** module amplifies and filters the tiny electrical signal of the heart.
2. The **ESP32** samples the signal 250 times per second and streams the raw values over USB.
3. A **Java program** on the laptop receives, analyses and (later) displays the signal live.

## Hardware

| Component | Purpose |
|---|---|
| ESP32 Dev Module | Microcontroller, samples the signal (12-bit ADC) |
| AD8232 ECG module | Amplifies and filters the ECG signal |
| 3 electrodes + cable | Skin contact (RA, LA, RL) |

### Wiring

| AD8232 | ESP32 |
|---|---|
| OUTPUT | GPIO 34 |
| LO+ | GPIO 32 |
| LO− | GPIO 33 |
| 3.3V | 3V3 |
| GND | GND |

## Serial protocol

The firmware sends **one value per line** at **115200 baud**:

| Value | Meaning |
|---|---|
| `0` – `4095` | Raw ADC value (12 bit, approx. 0–3.3 V) |
| `-1` | At least one electrode has no contact (leads off) |

## Project structure

```
ecg-monitor/
├── firmware/
│   └── ecg_stream/
│       └── ecg_stream.ino     # ESP32 firmware (C++ / Arduino)
├── HeartRateAnalysis.java     # Heart rate analysis (console app)
└── README.md
```

## Getting started

### Firmware (ESP32)

1. Open `firmware/ecg_stream/ecg_stream.ino` in the Arduino IDE.
2. Select **ESP32 Dev Module** as board and the correct port.
3. Upload. The values can be checked in the Serial Monitor / Serial Plotter (115200 baud).

### Heart rate analysis (Java)

Requires Java 17 or newer.

```bash
javac HeartRateAnalysis.java
java HeartRateAnalysis
```

## Roadmap

- [x] Console heart rate analysis (Java)
- [x] ESP32 firmware: stream raw ECG data at 250 Hz
- [ ] Solder and assemble the hardware
- [ ] Read live sensor data in Java
- [ ] Live signal display (threads)
- [ ] Signal processing and R-peak detection
- [ ] Automatic heart rate calculation from the ECG signal

## ⚠️ Safety

- **Never** connect the device to a laptop that is plugged into mains power while electrodes are attached to a person. Run the laptop **on battery only**.
- This is a learning project and **not a medical device**. It must not be used for diagnosis or treatment.
