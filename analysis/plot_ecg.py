import numpy as np
import matplotlib.pyplot as plt
from load_data import load_recording

SAMPLE_RATE = 250   # Hz

def plot_signal(values, sample_rate):
    time = np.arange(len(values)) / sample_rate
    plt.figure(figsize = (12, 4))
    plt.plot(time, values)
    plt.xlabel('Time (s)')
    plt.ylabel('ADC value')
    plt.title('Raw ECG signal')
    plt.show()

if __name__ == "__main__":
    values = load_recording("data/ecg_recording_02.csv")
    plot_signal(values, SAMPLE_RATE)
