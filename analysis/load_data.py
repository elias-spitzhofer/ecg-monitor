import numpy as np

def load_recording(filename):
    values = []
    with open(filename, encoding = "latin-1") as file:
        for line in file:
            try: 
                value = int(line.strip())
            except ValueError:
                continue
            if value != -1:
                values.append(value)
    return np.array(values)

if __name__ == "__main__":
    values = load_recording("data/ecg_recording_01.csv")
    print("Number of values:", len(values))
    print("Min value:", values.min(), "Max value:", values.max())
