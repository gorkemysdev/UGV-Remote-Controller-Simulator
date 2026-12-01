import socket
import threading
import time

state = {
    "direction": 992,
    "gas": 992,
    "mode": 172,
    "estop": 172,
    "failsafe": False
}

def package_encoder():
    channels = [992] * 16

    channels[0] = state["direction"]
    channels[1] = state["gas"]
    channels[4] = state["mode"]
    channels[6] = state["estop"]

    bit_pool = 0
    for i in range(16):
        val = max(0, min(2047, int(channels[i])))
        bit_pool |= (val << (i * 11))

    channel_bytes = bit_pool.to_bytes(22, byteorder='little')

    flags = 0x08 if state["failsafe"] else 0x00

    return b"\x0f" + channel_bytes + bytes([flags, 0x00])

def keyboard_input():
    print("Commands: manual, autonomous, standby  \n          forward, backward, left, right, stop  \n          estop, reset, fs", flush=True)
    while True:
        cmd = input().strip().lower() 
        if cmd == "manual":
            state["mode"] = 992
        elif cmd == "autonomous":
            state["mode"] = 1811
        elif cmd == "standby":
            state["mode"] = 172
        elif cmd == "forward":
            state["gas"] = 1500
        elif cmd == "backward":
            state["gas"] = 500
        elif cmd == "right":
            state["direction"] = 1600
        elif cmd == "left":
            state["direction"] = 400
        elif cmd == "stop":
            state["gas"] = 992
            state["direction"] = 992
        elif cmd == "estop":
            state["estop"] = 1811
        elif cmd == "reset":
            state["estop"] = 172
            state["failsafe"] = False
        elif cmd == "fs":
            state["failsafe"] = True
        else:
            print(f"Unknown command: {cmd}", flush=True)

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

server.bind(("127.0.0.1", 5000))
server.listen(1)
threading.Thread(target=keyboard_input, daemon=True).start()

print("Waiting for connection...", flush=True)

while True:
    conn, addr = server.accept() 
    print("Receiver connected; 50 Hz data stream has begun.", flush=True)
    try:
        while True:
            conn.sendall(package_encoder()) 
            time.sleep(0.02) 
    except (BrokenPipeError, ConnectionResetError):
        print("The receiver disconnected; waiting for reconnection...", flush=True)