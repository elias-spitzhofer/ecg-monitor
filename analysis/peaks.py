import numpy as np
import matplotlib.pyplot as plt

def detect_r_peaks(signal, sample_rate):
    threshold = 0.5 * np.max(signal)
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

    total = 0
    for i in range(len(rr)):
        total += rr[i]
    mean_rr = total / len(rr)
    return 60 / mean_rr

if __name__ == "__main__":
    from load_data import load_recording
    from filters import moving_average, remove_baseline

    values = load_recording("data/ecg_recording_01.csv")
    clean = remove_baseline(moving_average(values, 5), 250)
    peaks = detect_r_peaks(clean, 250)
    print("Number of R-peaks:", len(peaks))
    print("Heart rate:", round(heart_rate(peaks, 250), 1), "bpm")

    time = np.arange(len(clean)) / 250
    plt.figure(figsize = (12,4))
    plt.plot(time, clean, label = "filtered")
    plt.scatter(time[peaks], clean[peaks], color = "red", label = "R-peaks")
    plt.xlabel("Time (s)")
    plt.ylabel("ADC value")
    plt.title("Detected R-peaks")
    plt.legend()
    plt.show()
