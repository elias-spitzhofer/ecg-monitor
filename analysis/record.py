import time
import serial

PORT = "/dev/cu.usbserial-0001"
BAUDRATE = 115200
DURATION_S = 30
OUTPUT_FILE = "data/ecg_recording_02.csv"

def record(port, baudrate, duration_s, output_file):
    count = 0
    with serial.Serial(port, baudrate, timeout = 1) as connection, open(output_file, "w") as file:
        start_time = time.time()
        while time.time() - start_time < duration_s:
            line = connection.readline().decode("latin-1").strip()
            if line == "":
                continue
            file.write(line + "\n")
            count += 1
    return count

if __name__ == "__main__":
    print("Recording for", DURATION_S, "seconds...")
    count = record(PORT, BAUDRATE, DURATION_S, OUTPUT_FILE)
    print("Recorded values:", count)