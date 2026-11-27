"""Subscribe to LED 0 messages from the local MQTT broker."""

import os

from pymosquitto import Mosquitto
from pymosquitto.client import MQTTMessage
from pymosquitto.constants import ConnackCode

from serial_send import send_serial_message

BROKER_HOST = os.environ.get("MQTT_BROKER_HOST", "10.0.2.15")
BROKER_PORT = 1883
TOPIC = "devuser/led0/#"
BROADCAST_TOPIC = "/broadcast/led0"
SERIAL_PORT = os.environ.get("PICO_SERIAL_PORT", "/dev/ttyACM0")
SERIAL_BAUD = 115200
VALID_COMMANDS = {"r", "g", "b", "w", "o"}


def on_connect(client: Mosquitto, userdata: object, result: ConnackCode) -> None:
    if result == ConnackCode.ACCEPTED:
        print(f"Connected; subscribing to {TOPIC} and {BROADCAST_TOPIC}")
        client.subscribe(TOPIC)
        client.subscribe(BROADCAST_TOPIC)
    else:
        print(f"Broker rejected the connection: {result.name}")


def on_message(client: Mosquitto, userdata: object, message: MQTTMessage) -> None:
    payload = message.payload.decode("utf-8", errors="replace")
    print(f"{message.topic}: {payload}")

    command = payload.strip()
    if command not in VALID_COMMANDS:
        print(f"Ignoring unsupported LED command: {command!r}")
        return

    status, written = send_serial_message(command, SERIAL_PORT, SERIAL_BAUD)
    if status is not None:
        print(f"Serial communication failed: {status}")
    elif written != len(command):
        print(f"Only sent {written} of {len(command)} bytes")


def main() -> None:
    client = Mosquitto(client_id="led0-subscriber")
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(BROKER_HOST, BROKER_PORT)
        print(f"Listening on {BROKER_HOST}:{BROKER_PORT} for {TOPIC} and {BROADCAST_TOPIC}")
        client.loop_forever()
    except KeyboardInterrupt:
        print("\nStopping MQTT client")
        client.disconnect(strict=False)


if __name__ == "__main__":
    main()