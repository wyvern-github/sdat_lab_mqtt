from unittest.mock import MagicMock, patch

import pytest
from pymosquitto.constants import ConnackCode

import mqtt_host


def make_message(topic: str, payload: bytes) -> MagicMock:
    message = MagicMock()
    message.topic = topic
    message.payload = payload
    return message


class TestOnConnect:
    def test_subscribes_to_device_and_broadcast_topics(self):
        client = MagicMock()

        mqtt_host.on_connect(client, None, ConnackCode.ACCEPTED)

        subscribed = [call.args[0] for call in client.subscribe.call_args_list]
        assert subscribed == ["devuser/led0/#", "/broadcast/led0"]

    def test_broadcast_topic_keeps_leading_slash(self):
        assert mqtt_host.BROADCAST_TOPIC == "/broadcast/led0"

    def test_rejected_connection_does_not_subscribe(self, capsys):
        client = MagicMock()

        mqtt_host.on_connect(client, None, ConnackCode.REFUSED_NOT_AUTHORIZED)

        client.subscribe.assert_not_called()
        assert "REFUSED_NOT_AUTHORIZED" in capsys.readouterr().out


@patch("mqtt_host.send_serial_message", return_value=(None, 1))
class TestOnMessage:
    @pytest.mark.parametrize("command", ["r", "g", "b", "w", "o"])
    @pytest.mark.parametrize("topic", ["devuser/led0", "devuser/led0/sub", "/broadcast/led0"])
    def test_valid_command_is_forwarded_from_both_topics(self, mock_send, topic, command):
        mqtt_host.on_message(None, None, make_message(topic, command.encode()))

        mock_send.assert_called_once_with(command, mqtt_host.SERIAL_PORT, mqtt_host.SERIAL_BAUD)

    def test_uses_pico_serial_defaults(self, mock_send):
        mqtt_host.on_message(None, None, make_message("devuser/led0", b"g"))

        mock_send.assert_called_once_with("g", "/dev/ttyACM0", 115200)

    @pytest.mark.parametrize("payload", [b"g\n", b"  b ", b"\tw\r\n"])
    def test_whitespace_around_command_is_stripped(self, mock_send, payload):
        mqtt_host.on_message(None, None, make_message("devuser/led0", payload))

        mock_send.assert_called_once_with(
            payload.strip().decode(), mqtt_host.SERIAL_PORT, mqtt_host.SERIAL_BAUD
        )

    @pytest.mark.parametrize(
        "payload", [b"", b"   ", b"x", b"R", b"red", b"gg", b"g b", b"\xff\xfe", b"1"]
    )
    def test_unsupported_payload_is_ignored(self, mock_send, payload, capsys):
        mqtt_host.on_message(None, None, make_message("devuser/led0", payload))

        mock_send.assert_not_called()
        assert "Ignoring unsupported LED command" in capsys.readouterr().out

    def test_serial_error_is_reported(self, mock_send, capsys):
        mock_send.return_value = (OSError("no such device"), 0)

        mqtt_host.on_message(None, None, make_message("devuser/led0", b"g"))

        assert "Serial communication failed: no such device" in capsys.readouterr().out

    def test_short_write_is_reported(self, mock_send, capsys):
        mock_send.return_value = (None, 0)

        mqtt_host.on_message(None, None, make_message("/broadcast/led0", b"g"))

        assert "Only sent 0 of 1 bytes" in capsys.readouterr().out

    def test_successful_send_prints_no_error(self, mock_send, capsys):
        mqtt_host.on_message(None, None, make_message("/broadcast/led0", b"b"))

        out = capsys.readouterr().out
        assert "failed" not in out
        assert "Only sent" not in out


class TestMain:
    @patch("mqtt_host.Mosquitto")
    def test_connects_and_registers_callbacks(self, mock_mosquitto):
        client = mock_mosquitto.return_value

        mqtt_host.main()

        client.connect.assert_called_once_with(mqtt_host.BROKER_HOST, mqtt_host.BROKER_PORT)
        client.loop_forever.assert_called_once_with()
        assert client.on_connect is mqtt_host.on_connect
        assert client.on_message is mqtt_host.on_message

    @patch("mqtt_host.Mosquitto")
    def test_keyboard_interrupt_disconnects_cleanly(self, mock_mosquitto):
        client = mock_mosquitto.return_value
        client.loop_forever.side_effect = KeyboardInterrupt

        mqtt_host.main()

        client.disconnect.assert_called_once_with(strict=False)
