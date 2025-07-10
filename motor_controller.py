# motor_controller.py

import serial

def calculate_crc(data: bytes) -> int:

    crc = 0
    for b in data:
        crc ^= b
    return crc

def build_motor_packet(motor_id: int, speed: float) -> bytes:


    speed_val = int(speed * 1000)  
    low_byte = speed_val & 0xFF
    high_byte = (speed_val >> 8) & 0xFF
    packet = bytearray([0xFA, motor_id, low_byte, high_byte])
    crc = calculate_crc(packet)
    packet.extend([crc, 0xFB])
    return bytes(packet)

def send_motor_command(ser, motor_id: int, speed: float):
    packet = build_motor_packet(motor_id, speed)
    ser.write(packet)
    print(f"发送电机{motor_id}速度指令: {speed} rpm")

if __name__ == "__main__":
    ser = serial.Serial("/dev/USB0", 115200, timeout=0.1)
    while True:
        for motor_id in range(1, 5):
            send_motor_command(ser, motor_id, speed=100.0)
        time.sleep(0.5)
