import serial
import time

def calc(raw_val):  
    if abs(raw_val - 992) <= 20: 
        return 0
    if raw_val > 992:
        return int(min(100, (raw_val - 992) / (1811 - 992) * 100)) 
    return int(max(-100, (raw_val - 992) / (992 - 172) * 100))

def package_decoder(package):
    bit_pool = int.from_bytes(package[1:23], byteorder="little") 
    channels = [(bit_pool >> i * 11) & 0x07FF for i in range(16)] 
    failsafe = bool(package[23] & 0x08)
    return channels, failsafe


ser = serial.serial_for_url("socket://127.0.0.1:5000", baudrate=100000, timeout=0.01)

buffer = bytearray() 
p_package = None

last_package_time = time.time() 
timeout_active = False 


while True:
    try:
        data = ser.read(64)  
    except (serial.SerialException, OSError):
        data = b""

    if data:
        buffer.extend(data)

    while len(buffer) >= 25: 
        if buffer[0] == 0x0F and buffer[24] == 0x00: 
            package = buffer[:25] 
            del buffer[:25] 
            last_package_time = time.time() 
            timeout_active = False 

            if package != p_package:
                channels, failsafe = package_decoder(package) 
                gas = 0
                direction = 0
                if failsafe: 
                    status = "Locked - FAILSAFE (NO SIGNAL)"
                elif channels[6] > 1400:
                    status = "Locked - E-STOP ACTIVE"
                elif channels[4] < 600:
                    status = "STANDBY MODE"
                elif channels[4] > 1400:
                    status = "AUTONOMOUS MODE"
                else: 
                    status = "MANUAL MODE"
                    direction = calc(channels[0]) 
                    gas = calc(channels[1])
                    

                print(f"[{status}] Gas: %{gas} | Direction: %{direction}")
                p_package = package 

        else:
            del buffer[0] 

    if time.time() - last_package_time > 0.2: 
        gas = 0 
        direction = 0
        status = "TIMEOUT - NO SIGNAL"
        if not timeout_active:
            print("[TIMEOUT] No signal received for 0.2 seconds. Stopping motors.")
            timeout_active = True
            p_package = None            