# sensor_reader.py

import serial
import time
import numpy as np

def parse_sensor_frame(raw_bytes):

    imu_data = np.random.rand(12)
    pressure_data = np.random.rand(2)
    return np.concatenate([imu_data, pressure_data])

def read_sensor_loop(port="/dev/USB1", baudrate=115200):
    ser = serial.Serial(port, baudrate, timeout=0.1)
    while True:
        if ser.in_waiting >= 64:  # 一帧数据长度
            raw = ser.read(64)
            data = parse_sensor_frame(raw)
            print("Sensor Data:", data)
        time.sleep(0.01)

if __name__ == "__main__":
    read_sensor_loop()
