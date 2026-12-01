# KUTBÖRÜ UGV — SBUS RC Simulation

A lightweight Python simulation of an SBUS transmitter and receiver built for the **KUTBÖRÜ Unmanned Ground Vehicle (UGV)** project. It allows testing SBUS packet encoding, decoding, and basic safety states over a local TCP socket before connecting physical RC hardware.

## Files

- **`remote_controller_sim.py`**: Multi-threaded TCP server (`127.0.0.1:5000`) that converts terminal commands into 25-byte SBUS frames streamed at 50 Hz.
- **`receiver_sim.py`**: Client module that receives, unpacks, and processes the SBUS data stream along with failsafe and E-stop states.

## How to Run

No external packages are required—only Python's standard library.

1. **Start the simulator (server):**

   python remote_controller_sim.py

2. **Start the receiver (client) in a second terminal:**

   python receiver_sim.py

## Simulator Commands

Type any command below in the `remote_controller_sim.py` terminal and press `Enter`:

| Command      | Action                          | Channel / Flag                  |
| ------------ | ------------------------------- | ------------------------------- |
| `standby`    | Switch to Standby mode          | `CH5` (`172`)                   |
| `manual`     | Switch to Manual mode           | `CH5` (`992`)                   |
| `autonomous` | Switch to Autonomous mode       | `CH5` (`1811`)                  |
| `forward`    | Move forward                    | `CH2` (`1500`)                  |
| `backward`   | Move backward                   | `CH2` (`500`)                   |
| `left`       | Steer left                      | `CH1` (`400`)                   |
| `right`      | Steer right                     | `CH1` (`1600`)                  |
| `stop`       | Neutralize throttle & steering  | `CH1` & `CH2` (`992`)           |
| `estop`      | Trigger Emergency Stop          | `CH7` (`1811`)                  |
| `fs`         | Simulate signal loss (Failsafe) | Status (`0x08`)                 |
| `reset`      | Clear E-Stop and Failsafe       | `CH7` (`172`) & Status (`0x00`) |
