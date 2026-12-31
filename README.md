# ECG Monitor: a self-built 1-lead ECG

Building my own ECG device, from the circuit to signal analysis. An **ESP32** and an **AD8232** front end record my heart's electrical activity, and a **Python** pipeline I wrote myself filters the signal, detects every heartbeat and calculates the heart rate.

<p align="center">
  <img src="images/07_r_peaks_zoom.png" alt="Detected R-peaks" width="860">
  <br>
  <sub>Filtered ECG with automatically detected R-peaks (red). P wave, QRS complex and T wave are visible in every beat.</sub>
</p>

<!-- HARDWARE PHOTO: replace the file name below with your photo of the wired setup -->
<p align="center">
  <img src="images/HARDWARE_PHOTO.jpg" alt="Hardware setup: ESP32 and AD8232" width="600">
  <br>
  <sub>The hardware: ESP32 DevKit and AD8232 front end, connected with jumper wires.</sub>
</p>

> ⚠️ **Not a medical device.** This is a learning project. It must not be used for diagnosis. Measurements are only taken with the laptop running on battery, with nothing connected to mains power. Do not use it on people with pacemakers or other implants.

---

## Results at a glance

| | |
|---|---|
| Recording | 58.5 s, 250 Hz, single lead |
| Detected heartbeats | 69 |
| Heart rate | **70.6 bpm** |
| Processing | 50 Hz notch → baseline removal → R-peak detection → heart rate |
| Libraries | NumPy (arrays), Matplotlib (plots). All filters and detectors are written by hand. |

---

## How it works

```
Electrodes → AD8232 → ESP32 (ADC, 250 Hz) → USB serial → Python
                                                          │
                record.py → load_data.py → filters.py → peaks.py → heart rate
```

### 1. Hardware

| Part | Purpose |
|---|---|
| ESP32 DevKit (USB-C) | 12-bit ADC, samples at 250 Hz and streams over USB |
| AD8232 module | Amplifies the µV–mV heart signal; built-in ~0.5 Hz high-pass; leads-off detection |
| 3 gel electrodes | RA (right below clavicle), LA (left below clavicle), RL (right lower abdomen) |
| Jumper wires (female–female) | Direct connection, no breadboard |

**Wiring**

| ESP32 | AD8232 |
|---|---|
| 3V3 | 3.3V |
| GND | GND |
| GPIO 34 | OUTPUT |
| GPIO 32 | LO+ |
| GPIO 33 | LO− |

### 2. Firmware (`firmware/ecg_stream/ecg_stream.ino`)

The ESP32 takes one sample every 4 ms (250 Hz) using a `micros()` timer and sends one value per line at 115200 baud. If an electrode loses contact (LO+ or LO− high), it sends `-1` instead.

### 3. Recording (`analysis/record.py`)

Opens the serial port with **pyserial**, reads lines for a fixed duration and writes them to a CSV file. A 30 s recording gives 7501 values, matching the expected 30 s × 250 Hz.

### 4. Loading (`analysis/load_data.py`)

Reads the CSV, skips lines that are not numbers and drops `-1` values (electrode off), then returns a NumPy array.

---

## Signal processing

All filters are implemented with explicit loops so every step is visible. They are based on the **discrete convolution** from my *Signals and Systems* course at JKU:

$$y[n] = (x * h)[n] = \sum_k h[k]\, x[n-k]$$

### Step 1: Removing 50 Hz mains hum (`moving_average`)

The raw signal contains strong interference from the 50 Hz power grid (the thick blue band). A moving average over **M** samples is a convolution with a rectangle $h[k] = 1/M$:

$$y[n] = \frac{1}{M}\sum_{k=0}^{M-1} x[n-k]$$

**Why M = 5?** One period of 50 Hz lasts 20 ms. At 250 Hz, one sample takes 4 ms, so

$$M = \frac{f_s}{f_{\text{mains}}} = \frac{250\ \text{Hz}}{50\ \text{Hz}} = 5$$

A sine wave averaged over exactly one full period is zero. The window therefore cancels 50 Hz and its harmonic at 100 Hz (*Fourier series*), while the much slower ECG waves pass almost unchanged.

<table>
  <tr>
    <td width="50%" align="center"><img src="images/01_raw_vs_moving_average_zoom.png" alt="Raw vs. moving average, zoom"><br><sub><b>Zoom (3 s):</b> blue = raw with 50 Hz hum, orange = after the 5-sample moving average. The narrow R-peak gets slightly lower (trade-off).</sub></td>
    <td width="50%" align="center"><img src="images/02_raw_vs_filtered_full.png" alt="Raw vs. filtered, full recording"><br><sub><b>Full recording (60 s):</b> the filtered band is much narrower.</sub></td>
  </tr>
</table>

### Step 2: Removing baseline wander (`remove_baseline`)

Breathing and movement make the whole curve drift slowly up and down. I estimate this baseline with a **1-second moving average** (250 samples) and subtract it:

$$x_{\text{clean}}[n] = x[n] - \text{baseline}[n]$$

The moving average acts as a **low-pass**, so *signal minus low-pass* is a **high-pass**: slow drift is removed and the ECG stays.

I use a **centered** window (0.5 s before and 0.5 s after each sample). A window that only looks backwards lags by half a second and leaves part of the drift in the signal. Because the analysis runs after recording, future samples are available.

<table>
  <tr>
    <td width="50%" align="center"><img src="images/04_baseline_removed_full.png" alt="Baseline removed, full recording"><br><sub><b>Full recording:</b> centered at 0, all R-peaks at the same level.</sub></td>
    <td width="50%" align="center"><img src="images/05_baseline_removed_zoom.png" alt="Baseline removed, zoom"><br><sub><b>Zoom (3 s):</b> every beat sits on a flat baseline.</sub></td>
  </tr>
</table>

### Step 3: Detecting R-peaks (`detect_r_peaks`)

A sample counts as an R-peak if

1. it is above a threshold of **50 % of the maximum**,
2. it is a **local maximum** (higher than both neighbours), and
3. at least **250 ms** have passed since the previous peak (refractory period; the heart cannot beat faster than that).

<p align="center">
  <img src="images/06_r_peaks_full.png" alt="Detected R-peaks, full recording" width="860">
  <br>
  <sub>All 69 heartbeats detected: no false detections, no missed beats.</sub>
</p>

### Step 4: Heart rate (`heart_rate`)

The distances between consecutive R-peaks are the **RR intervals**. The heart rate is

$$\text{HR} = \frac{60}{\overline{RR}\ [\text{s}]}$$

I average the RR intervals first and then convert once. Averaging 68 individual heart rates would overweight short intervals.

---

## Limitations and what I learned

**Motion artifacts cannot be filtered out.** Around 48–49 s I moved slightly. The disturbance lasts about 0.3 s (≈ 2–3 Hz), which is the same frequency range as the ECG itself, so neither the hardware high-pass nor my filters can separate them without destroying the P and T waves. The right approach is to **detect and exclude** such segments (see roadmap).

<p align="center">
  <img src="images/03_motion_artifact_zoom.png" alt="Motion artifact" width="760">
  <br>
  <sub>Motion artifact at 48.5–49 s: the curve rises and drops sharply. It survives every filter because it overlaps with the ECG in frequency.</sub>
</p>

**One outlier shifts the threshold.** The threshold depends on the maximum of the whole signal. In my recording, one unusually high peak raised a 60 % threshold so far that a smaller beat during the motion artifact was missed. Lowering it to 50 % fixed this. A more robust option would be a threshold based on the **median** peak height.

**Start-up transient.** When the serial port opens, the ESP32 resets and the AD8232's internal high-pass needs a few seconds to settle. During that time the output swings between 0 and 4095. These first seconds should be discarded.

**Signal amplitude.** R-peaks reach about 1000 ADC units. With 3.3 V / 4095 per unit and the module's gain of roughly 1100, that is about 0.7 mV at the skin, within the typical 0.5–2 mV range of an R-wave.

---

## My ECG vs. a clinical ECG

| | Clinical diagnostic ECG | This project |
|---|---|---|
| Leads | 12 (10 electrodes) | 1 (3 electrodes) |
| Sampling rate | ≥ 500 Hz | 250 Hz |
| Bandwidth | 0.05–150 Hz | ≈ 0.5–40 Hz |
| Leads-off detection | ✅ | ✅ |
| Mains hum and baseline filtering | ✅ | ✅ |
| Heart rate | ✅ | ✅ |
| HRV (SDNN, RMSSD) | ✅ | 🔜 |
| PR, QRS, QT intervals, heart axis | ✅ | ❌ |
| Automatic rhythm interpretation, alarms | ✅ | ❌ |
| Electrical safety (IEC 60601-1, -2-25), isolation, defibrillation protection | ✅ required | ❌ battery operation only |
| Approval as medical device (EU MDR) | ✅ required | ❌ |

The core chain (record, filter, detect, measure) works. What separates it from a clinical device is mainly more leads, higher signal quality, waveform measurements and, above all, safety certification.

---

## Project structure

```
ecg-monitor/
├── firmware/
│   └── ecg_stream/ecg_stream.ino   # ESP32: sample at 250 Hz, stream over USB
├── analysis/
│   ├── record.py                   # record from the serial port to CSV
│   ├── load_data.py                # load CSV, drop invalid values
│   ├── filters.py                  # moving_average, centered_average, remove_baseline
│   ├── peaks.py                    # detect_r_peaks, heart_rate
│   └── plot_ecg.py                 # plots
├── data/                           # recordings (CSV)
└── images/                         # plots for this README
```

## Running it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install numpy matplotlib pyserial

python analysis/record.py      # 30 s recording (laptop on battery!)
python analysis/peaks.py       # filter, detect R-peaks, print heart rate
```

The serial port name in `record.py` (`/dev/cu.usbserial-0001`) depends on the computer. List available ports with `ls /dev/cu.*`.

---

## Roadmap

- [x] Hardware: AD8232 + ESP32, soldering, wiring
- [x] Firmware: 250 Hz streaming with leads-off detection
- [x] Recording script (pyserial)
- [x] 50 Hz filter (moving average as convolution)
- [x] Baseline removal (centered moving average, high-pass)
- [x] R-peak detection and heart rate
- [ ] HRV: SDNN and RMSSD
- [ ] Artifact rejection: exclude implausible RR intervals
- [ ] Validation: 5 simultaneous measurements against a reference device
- [ ] Live display of the running ECG and heart rate
- [ ] Spectrum (FFT) to show the 50 Hz peak before and after filtering
- [ ] Later: pulse transit time with a MAX30102, rhythm classification with machine learning (MIT-BIH dataset)

---

*Elias Spitzhofer, Medical Engineering student at Johannes Kepler University Linz*