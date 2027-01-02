import numpy as np
import matplotlib.pyplot as plt

def detect_r_peaks(signal, sample_rate):
    threshold = 0.6 * np.max(signal)
    refractory = int(0.25 * sample_rate)
    peaks = []

    for n in range (1, len(signal) - 1):
        if signal[n] > threshold:
            if signal[n-1] < signal[n] > signal[n+1]:
                if len(peaks) == 0 or n - peaks[-1] >= refractory: # This is how many values ​​lie between the current position and the last spike.
                    peaks.append(n)
    return np.array(peaks)

def heart_rate(peaks, sample_rate):
    rr = np.diff(peaks) / sample_rate
    rr = clean_rr(rr)

    total = 0
    for i in range(len(rr)):
        total += rr[i]
    mean_rr = total / len(rr)
    return 60 / mean_rr

def clean_rr(rr):
    median = np.median(rr)
    return rr[np.abs(rr - median) < 0.2 * median]

def hrv(peaks, sample_rate):
    rr = np.diff(peaks) / sample_rate * 1000
    rr = clean_rr(rr)
    sdnn = np.std(rr)
    diff = np.diff(rr)
    rmssd = np.sqrt(np.mean(diff ** 2))
    return sdnn, rmssd

if __name__ == "__main__":
    from load_data import load_recording
    from filters import moving_average, remove_baseline

    values = load_recording("data/ecg_recording_01.csv")
    clean = remove_baseline(moving_average(values, 5), 250)
    peaks = detect_r_peaks(clean, 250)
    print("Number of R-peaks:", len(peaks))
    print("Heart rate:", round(heart_rate(peaks, 250), 1), "bpm")

    sdnn, rmssd = hrv(peaks, 250)
    print("SDNN:", round(sdnn, 1), "ms")
    print("RMSSD:", round(rmssd, 1), "ms")

    rr = np.diff(peaks) / 250 * 1000
    print("RR intervals:", len(rr), "→ after cleaning:", len(clean_rr(rr)))

    time = np.arange(len(clean)) / 250
    plt.figure(figsize = (12,4))
    plt.plot(time, clean, label = "filtered")
    plt.scatter(time[peaks], clean[peaks], color = "red", label = "R-peaks")
    plt.xlabel("Time (s)")
    plt.ylabel("ADC value")
    plt.title("Detected R-peaks")
    plt.legend()
    plt.show()
