"""Test configuration: keep tests independent of libmosquitto, the broker and hardware."""

import enum
import sys
import types


def _install_pymosquitto_stub() -> None:
    class ConnackCode(enum.IntEnum):
        ACCEPTED = 0
        REFUSED_PROTOCOL_VERSION = 1
        REFUSED_IDENTIFIER_REJECTED = 2
        REFUSED_SERVER_UNAVAILABLE = 3
        REFUSED_BAD_USERNAME_OR_PASSWORD = 4
        REFUSED_NOT_AUTHORIZED = 5

    package = types.ModuleType("pymosquitto")
    client = types.ModuleType("pymosquitto.client")
    constants = types.ModuleType("pymosquitto.constants")
    package.Mosquitto = type("Mosquitto", (), {})
    client.MQTTMessage = type("MQTTMessage", (), {})
    constants.ConnackCode = ConnackCode
    package.client = client
    package.constants = constants
    sys.modules.update(
        {
            "pymosquitto": package,
            "pymosquitto.client": client,
            "pymosquitto.constants": constants,
        }
    )


try:
    import pymosquitto.client  # noqa: F401
except ImportError:
    # libmosquitto is not installed on this machine; tests only need the names.
    sys.modules.pop("pymosquitto", None)
    sys.modules.pop("pymosquitto.constants", None)
    _install_pymosquitto_stub()
