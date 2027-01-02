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
    rr = clean_rr(rr)

    total = 0
    for i in range(len(rr)):
        total += rr[i]
    mean_rr = total / len(rr)
    return 60 / mean_rr

def valid_rr_mask(rr):
    median = np.median(rr)
    return np.abs(rr - median) < 0.2 * median

def clean_rr(rr):
    return rr[valid_rr_mask(rr)]

def false_peaks(peaks, sample_rate):
    rr = np.diff(peaks) / sample_rate * 1000
    median = np.median(rr)
    result = []
    for i in range(len(rr) - 1):
        too_short = rr[i] < 0.8 * median
        sum_is_normal = abs(rr[i] + rr[i + 1] - median) < 0.2 * median
        if too_short and sum_is_normal:
            result.append(peaks[i + 1])
    return np.array(result, dtype = int)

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
    values = values[3 * 250:] # skip the first 3s (AD8232 settling)
    clean = remove_baseline(moving_average(values, 5), 250)

    # --- detection ---
    peaks_all = detect_r_peaks(clean, 250)       # all detected peaks (for the plot)
    wrong = false_peaks(peaks_all, 250)          # false peaks
    peaks = np.setdiff1d(peaks_all, wrong)       # cleaned peaks (for the calculations)

    # --- results ---
    print("Number of R-peaks:", len(peaks), "(removed", len(wrong), "false)")
    print("Heart rate:", round(heart_rate(peaks, 250), 1), "bpm")
    sdnn, rmssd = hrv(peaks, 250)
    print("SDNN:", round(sdnn, 1), "ms")
    print("RMSSD:", round(rmssd, 1), "ms")

    # --- plot (shows everything that was detected) ---
    time = np.arange(len(clean)) / 250
    plt.figure(figsize = (12, 4))
    plt.plot(time, clean, label = "filtered")
    plt.scatter(time[peaks_all], clean[peaks_all], color = "red", label = "R-peaks")
    plt.scatter(time[wrong], clean[wrong], color = "limegreen", zorder = 3, label = "false R-peak")

    rr_all = np.diff(peaks_all) / 250 * 1000
    valid = valid_rr_mask(rr_all)
    first = True
    for i in range(len(rr_all)):
        if not valid[i]:
            plt.axvspan(time[peaks_all[i]], time[peaks_all[i + 1]], color = "gold", alpha = 0.3,
                        label = "rejected RR" if first else None)
            first = False

    plt.xlabel("Time (s)")
    plt.ylabel("ADC value")
    plt.title("R-peak detection with artifact rejection")
    plt.ylim(-700, 1300)
    plt.legend(loc = "lower left")
    plt.show()
