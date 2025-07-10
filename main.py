# main.py

import threading
import time
import numpy as np
import torch
from collections import deque
import serial

from motor_controller import send_motor_command
from sensor_reader import parse_sensor_frame  
from train_lstm import LSTMModel

WINDOW_SIZE = 50  # LSTM时间窗口
INPUT_DIM = 14    # 12维IMU + 2维压力
OUTPUT_DIM = 4    # 4个电机输出
SENSOR_PORT = "/dev/USB1"
MOTOR_PORT = "/dev/USB0"
BAUDRATE = 115200

sensor_buffer = deque(maxlen=WINDOW_SIZE)

model = LSTMModel(input_size=INPUT_DIM, hidden_size=64, output_size=OUTPUT_DIM)
model.load_state_dict(torch.load("lstm_model.pt"))
model.eval()

def sensor_reader_thread():
    ser = serial.Serial(SENSOR_PORT, BAUDRATE, timeout=0.1)
    while True:
        if ser.in_waiting >= 64:
            raw = ser.read(64)
            data = parse_sensor_frame(raw)
            if len(data) == INPUT_DIM:
                sensor_buffer.append(data)
        time.sleep(0.005)

def control_loop():
    motor_ser = serial.Serial(MOTOR_PORT, BAUDRATE, timeout=0.1)

    while True:
        if len(sensor_buffer) == WINDOW_SIZE:
            window_data = np.array(sensor_buffer)  # shape: [50, 14]
            input_tensor = torch.tensor(window_data, dtype=torch.float32).unsqueeze(0)  # shape: [1, 50, 14]
            
            with torch.no_grad():
                pred = model(input_tensor).squeeze().numpy()  # shape: [4]
            
            # 控制4个电机
            for i in range(4):
                speed = float(pred[i]) * 200  # 映射为 [-200, 200] 范围
                send_motor_command(motor_ser, motor_id=i+1, speed=speed)

        time.sleep(0.02)  # 控制频率50Hz

if __name__ == "__main__":
    t_sensor = threading.Thread(target=sensor_reader_thread, daemon=True)
    t_sensor.start()

    try:
        control_loop()
    except KeyboardInterrupt:
        print("stop")
