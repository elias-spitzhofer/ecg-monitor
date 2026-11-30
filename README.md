# ECG Monitor

A personal project to build my own ECG (electrocardiogram) device — from the hardware circuit to the software that analyses the signal.

![ECG setup: ESP32, AD8232, electrodes and multimeter](images/setup.jpg)

<!-- Write 2–3 sentences here in your own words: why you started this project and what you want to learn. -->

## First result

My first real recording: 60 seconds, approx. **69 bpm**. The R-peaks are clearly visible, and a single heartbeat shows the typical P wave, QRS complex and T wave.

![First ECG recording with detected R-peaks](images/ecg-first-recording.png)

The plot was generated from the raw data in [`data/ecg_recording_01.csv`](data/ecg_recording_01.csv) with [`analysis/plot_ecg.py`](analysis/plot_ecg.py).

**What I noticed:**
- The raw signal contains strong **50 Hz mains noise**. At 250 Hz sampling, one 50 Hz period is exactly 5 samples, so a 5-point moving average removes it almost completely.
- Movement around **49 s** and **57 s** causes artefacts, and one of them is wrongly detected as a heartbeat. The detection needs to become more robust (e.g. ignore beats that come far too early).

Zoomed into the Arduino Serial Plotter, the mains noise is clearly visible:

![Raw signal in the Arduino Serial Plotter showing 50 Hz mains noise](images/serial-plotter.png)

## How it works

```
Electrodes → AD8232 (analog front end) → ESP32 (ADC, 250 Hz) → USB serial → Laptop (analysis)
```

1. The **AD8232** module amplifies and filters the tiny electrical signal of the heart.
2. The **ESP32** samples the signal 250 times per second and streams the raw values over USB.
3. Software on the laptop receives and analyses the signal (currently offline, next step: live in Java).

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

![Wiring between AD8232 and ESP32](images/wiring.jpg)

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
│       └── ecg_stream.ino       # ESP32 firmware (C++ / Arduino)
├── analysis/
│   └── plot_ecg.py              # Filtering, R-peak detection, plot (Python)
├── data/
│   └── ecg_recording_01.csv     # First recording (raw, 250 Hz)
├── images/                      # Photos and plots for this README
├── HeartRateAnalysis.java       # Heart rate analysis (console app)
└── README.md
```

## Getting started

### Firmware (ESP32)

1. Open `firmware/ecg_stream/ecg_stream.ino` in the Arduino IDE.
2. Select **ESP32 Dev Module** as board and the correct port.
3. Upload. The values can be checked in the Serial Monitor / Serial Plotter (115200 baud).

### Analyse a recording (Python)

```bash
pip install numpy matplotlib
python3 analysis/plot_ecg.py data/ecg_recording_01.csv
```

### Heart rate analysis (Java)

Requires Java 17 or newer.

```bash
javac HeartRateAnalysis.java
java HeartRateAnalysis
```

## Roadmap

- [x] Console heart rate analysis (Java)
- [x] ESP32 firmware: stream raw ECG data at 250 Hz
- [x] Assemble and wire the hardware
- [x] First real ECG recording and offline analysis
- [ ] Read live sensor data in Java (jSerialComm)
- [ ] Live signal display (threads)
- [ ] Robust R-peak detection (reject movement artefacts)
- [ ] Live heart rate calculation from the ECG signal

## Progress log

- **2026-11-28** – Translated my heart rate analysis console app to English and uploaded it
- **2026-11-29** – Wrote the ESP32 firmware, wired the AD8232 to the ESP32, first real ECG recording (approx. 69 bpm)
- **2026-11-30** – Added photos, the recorded data and an analysis script

## ⚠️ Safety

- **Never** connect the device to a laptop that is plugged into mains power while electrodes are attached to a person. Run the laptop **on battery only**.
- This is a learning project and **not a medical device**. It must not be used for diagnosis or treatment.
