"""Plot a recorded ECG and detect R-peaks.

Usage:
    pip install numpy matplotlib
    python3 analysis/plot_ecg.py data/ecg_recording_01.csv

Input: one raw ADC value per line (0..4095), sampled at 250 Hz, -1 = leads off.
"""
import sys

import matplotlib.pyplot as plt
import numpy as np

FS = 250  # sampling rate in Hz (must match the firmware)


def load(path):
    values = np.loadtxt(path)
    return values[values >= 0]  # drop "leads off" samples (-1)


def filter_ecg(raw):
    # 5-point moving average: at 250 Hz one 50 Hz period is exactly 5 samples,
    # so averaging over 5 samples cancels the mains hum.
    smoothed = np.convolve(raw, np.ones(5) / 5, mode="same")
    # Remove the slowly drifting baseline (0.6 s moving average).
    window = int(0.6 * FS)
    baseline = np.convolve(smoothed, np.ones(window) / window, mode="same")
    return smoothed - baseline


def detect_r_peaks(signal):
    threshold = 0.6 * np.percentile(signal, 99.5)
    refractory = int(0.3 * FS)  # no second beat within 300 ms
    peaks, i = [], 1
    while i < len(signal) - 1:
        if signal[i] > threshold and signal[i] >= signal[i - 1] and signal[i] >= signal[i + 1]:
            j = i + int(np.argmax(signal[i:i + refractory]))
            peaks.append(j)
            i = j + refractory
        else:
            i += 1
    peaks = np.array(peaks)
    # ignore the first/last 0.5 s (filter edge effects)
    peaks = peaks[(peaks > FS // 2) & (peaks < len(signal) - FS // 2)]
    return peaks, threshold


def main(path, out="images/ecg-first-recording.png"):
    raw = load(path)
    t = np.arange(len(raw)) / FS
    ecg = filter_ecg(raw)
    peaks, threshold = detect_r_peaks(ecg)

    rr = np.diff(peaks) / FS
    rr = rr[(rr > 0.4) & (rr < 1.5)]  # plausible RR intervals (40-150 bpm)
    bpm = 60 / np.median(rr)
    print(f"{len(peaks)} R-peaks detected, heart rate approx. {bpm:.0f} bpm")

    fig, ax = plt.subplots(3, 1, figsize=(11, 9))
    ax[0].plot(t, raw, color="0.45", lw=0.5)
    ax[0].set_title("1) Raw data from ESP32 (incl. 50 Hz mains noise)")
    ax[0].set_ylabel("ADC value")

    ax[1].plot(t, ecg, color="k", lw=0.6)
    ax[1].plot(t[peaks], ecg[peaks], "o", color="#c0392b", ms=5)
    ax[1].axhline(threshold, color="#c0392b", ls="--", lw=0.8)
    ax[1].set_title("2) Filtered (5-point mean, baseline removed) with detected R-peaks")
    ax[1].set_ylabel("Amplitude")

    centre = peaks[len(peaks) // 2]
    s = slice(max(centre - int(0.8 * FS), 0), centre + int(0.8 * FS))
    ax[2].plot(t[s], ecg[s], color="k", lw=1.4)
    ax[2].set_title("3) Single heartbeat (P wave, QRS complex, T wave)")
    ax[2].set_ylabel("Amplitude")

    for a in ax:
        a.grid(alpha=0.3)
        a.set_xlabel("Time [s]")
    fig.suptitle(f"First ECG recording  |  Heart rate approx. {bpm:.0f} bpm",
                 fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    print("saved", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/ecg_recording_01.csv")
