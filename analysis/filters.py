import numpy as np


def moving_average(signal, window_size):
    output = np.zeros(len(signal))
    for n in range(len(signal)):
        start = max(0, n - window_size + 1)

        total = 0
        count = 0
        for k in range(start, n + 1):
            total += signal[k]
            count += 1

        output[n] = total / count
    return output


def centered_average(signal, window_size):
    output = np.zeros(len(signal))
    half = window_size // 2
    for n in range(len(signal)):
        start = max(0, n - half)
        end = min(len(signal), n + half + 1)

        total = 0
        count = 0
        for k in range(start, end):
            total += signal[k]
            count += 1

        output[n] = total / count
    return output


def remove_baseline(signal, sample_rate):
    baseline = centered_average(signal, sample_rate)
    return signal - baseline


if __name__ == "__main__":
    test = np.array([1380, 1776, 1482, 975, 1079, 1669, 2047, 1776])
    print(moving_average(test, 5))