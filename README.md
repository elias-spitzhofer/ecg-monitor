# ECG Monitor

A personal project to build my own ECG (electrocardiogram) device — from the hardware circuit to the software that analyses the signal.

## Current status

**Version 0.1 — Heart rate analysis (console app, Java)**

The first step is a console program that analyses manually entered heart rate values:

- add and list heart rate measurements (30–250 bpm)
- average, minimum and maximum
- sorted view
- detection of abnormal values based on the user's fitness level
- estimated maximum heart rate (220 − age) and each value as % of it

## How to run

Requires Java 17 or newer.

```bash
javac HeartRateAnalysis.java
java HeartRateAnalysis
```

## Roadmap

- [x] Console heart rate analysis
- [ ] Build the ECG circuit
- [ ] Read live sensor data
- [ ] Live signal display (threads)
- [ ] Signal processing and R-peak detection (Python)
- [ ] Automatic heart rate calculation from the ECG signal

## Disclaimer

This is a learning project and **not a medical device**. It must not be used for diagnosis or treatment.
