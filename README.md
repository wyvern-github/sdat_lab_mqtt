# sdat_lab_mqtt

MQTT client that forwards LED commands (`r`, `g`, `b`, `w`, `o`) to a Raspberry Pi Pico 2 W over serial.
See [instruction.md](instruction.md) for the lab description; the MQTT broker is set up separately.

| Exercise | Where |
| --- | --- |
| 1. RGB app on the Pico | [exercise1_rgb/](exercise1_rgb/README.md) |
| 2. Serial forwarding | `on_message` in [mqtt_host.py](mqtt_host.py) |
| 3. `/broadcast/led0` topic | `on_connect` in [mqtt_host.py](mqtt_host.py) |
| 4. Unit tests | [tests/](tests) |

Each exercise is a separate commit in the git history.

## Setup

```bash
sudo apt install -y libmosquitto1   # required by pymosquitto
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Run

```bash
# defaults: broker 10.0.2.15, serial port /dev/ttyACM0
MQTT_BROKER_HOST=10.0.2.15 PICO_SERIAL_PORT=/dev/ttyACM0 .venv/bin/python mqtt_host.py

mosquitto_pub -h 10.0.2.15 -p 1883 -m "g" -t "devuser/led0"
mosquitto_pub -h 10.0.2.15 -p 1883 -m "b" -t "/broadcast/led0"
```

## Test

```bash
.venv/bin/python -m pytest
```

Tests mock the broker and the serial device; no network or Pico is needed.
