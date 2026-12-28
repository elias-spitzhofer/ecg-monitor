import numpy as np
import matplotlib.pyplot as plt
from load_data import load_recording
from filters import moving_average
from filters import moving_average, remove_baseline

SAMPLE_RATE = 250   # Hz
WINDOW_SIZE = 5

def plot_signal(values, filtered, sample_rate):
    time = np.arange(len(values)) / sample_rate
    plt.figure(figsize = (12, 4))
    plt.plot(time, values, label = "raw")
    plt.plot(time, filtered, label = "moving average")
    plt.xlabel('Time (s)')
    plt.ylabel('ADC value')
    plt.title('ECG signal: raw vs filtered')
    plt.legend()
    plt.show()

if __name__ == "__main__":
    values = load_recording("data/ecg_recording_01.csv")
    filtered = moving_average(values, WINDOW_SIZE)
    filtered = remove_baseline(filtered, SAMPLE_RATE)
    plot_signal(values, filtered, SAMPLE_RATE)
