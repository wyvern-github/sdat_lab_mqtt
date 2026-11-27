import argparse
from unittest.mock import patch

import pytest
import serial

import serial_send
from serial_send import send_serial_message


@patch("serial_send.serial.Serial")
def test_serial_data_send(mock_serial):
    port = mock_serial.return_value.__enter__.return_value
    port.write.return_value = 12

    result = send_serial_message("test_message", "/dev/ttyACM0", 9600)

    assert result == (None, 12)
    mock_serial.assert_called_once_with("/dev/ttyACM0", 9600, write_timeout=1)
    port.write.assert_called_once_with(b"test_message")
    port.flush.assert_called_once_with()


@patch("serial_send.serial.Serial")
def test_default_port_and_baud(mock_serial):
    mock_serial.return_value.__enter__.return_value.write.return_value = 1

    send_serial_message("g")

    mock_serial.assert_called_once_with("/dev/ttyACM0", 115200, write_timeout=1)


@patch("serial_send.serial.Serial")
def test_open_failure_returns_status(mock_serial):
    error = serial.SerialException("could not open port")
    mock_serial.side_effect = error

    assert send_serial_message("g", "/dev/ttyACM9", 115200) == (error, 0)


@patch("serial_send.serial.Serial")
def test_write_failure_returns_status(mock_serial):
    error = serial.SerialTimeoutException("write timeout")
    mock_serial.return_value.__enter__.return_value.write.side_effect = error

    assert send_serial_message("g") == (error, 0)


@patch("serial_send.serial.Serial")
def test_port_is_closed_after_send(mock_serial):
    mock_serial.return_value.__enter__.return_value.write.return_value = 1

    send_serial_message("g")

    mock_serial.return_value.__exit__.assert_called_once()


def test_ascii_message_validator():
    validate = getattr(serial_send, "__ascii_message")

    assert validate("g") == "g"
    with pytest.raises(argparse.ArgumentTypeError):
        validate("é")


@patch("serial_send.send_serial_message", return_value=(None, 1))
def test_cli_sends_message(mock_send, capsys):
    with patch("sys.argv", ["serial_send.py", "g", "--port", "/dev/ttyUSB0", "--baud", "9600"]):
        serial_send.main()

    mock_send.assert_called_once_with("g", "/dev/ttyUSB0", 9600)
    assert "Sent 1 bytes to /dev/ttyUSB0 at 9600 baud" in capsys.readouterr().out


@patch("serial_send.send_serial_message", return_value=(serial.SerialException("boom"), 0))
def test_cli_reports_serial_failure(mock_send):
    with patch("sys.argv", ["serial_send.py", "g"]):
        with pytest.raises(SystemExit) as exit_info:
            serial_send.main()

    assert exit_info.value.code == 2
