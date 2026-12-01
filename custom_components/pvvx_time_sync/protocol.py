"""pvvx firmware command encoding and decoding.

Pure functions with no Home Assistant or BLE dependencies. Every pvvx firmware
family uses these layouts (pvvx/ATC_MiThermometer ``src/cmd_parser.c``,
pvvx/THB2 ``bthome_phy6222/source/cmd_parser.c``); ``firmware.py`` holds what
differs between them.
"""

from __future__ import annotations

from dataclasses import dataclass
import struct

CMD_DEV_ID = 0x00
CMD_UTC_TIME = 0x23

DEVICE_ID_LENGTH = 12
TIME_LENGTH = 5  # [0x23][u32 current]
TIME_WITH_LAST_SET_LENGTH = 9  # plus [u32 last_set] on time-adjust builds

SERVICE_TIME_ADJUST = 0x00001000
SERVICE_HARD_CLOCK = 0x00002000


class PvvxError(Exception):
    """Base error for pvvx device operations."""


class ProtocolError(PvvxError):
    """Raised when a device response cannot be decoded."""


@dataclass(frozen=True, slots=True)
class DeviceId:
    """Decoded response to CMD_DEV_ID."""

    hw_version: int
    sw_version: int
    services: int

    @property
    def firmware(self) -> str:
        """Firmware version, stored as BCD (0x59 -> '5.9')."""
        return f"{self.sw_version >> 4:x}.{self.sw_version & 0x0F:x}"

    @property
    def has_hardware_clock(self) -> bool:
        """True when the clock runs on an RTC chip instead of the RC oscillator."""
        return bool(self.services & SERVICE_HARD_CLOCK)


@dataclass(frozen=True, slots=True)
class TimeReading:
    """Decoded response to CMD_UTC_TIME (local-time seconds)."""

    current: int
    last_set: int | None


def encode_get_device_id() -> bytes:
    """Build the CMD_DEV_ID request."""
    return bytes([CMD_DEV_ID])


def encode_get_time() -> bytes:
    """Build a CMD_UTC_TIME read request."""
    return bytes([CMD_UTC_TIME])


def encode_set_time(local_seconds: int) -> bytes:
    """Build a CMD_UTC_TIME write. The firmware expects local time, not UTC."""
    return struct.pack("<BI", CMD_UTC_TIME, local_seconds & 0xFFFFFFFF)


def decode_device_id(data: bytes) -> DeviceId:
    """Decode ``{pid u8, rev u8, hw u16, sw u16, dev_spec u16, services u32}``."""
    if len(data) < DEVICE_ID_LENGTH or data[0] != CMD_DEV_ID:
        raise ProtocolError(f"invalid device id response: {data.hex()}")
    _, _, hw, sw, _, services = struct.unpack_from("<BBHHHI", data)
    return DeviceId(hw_version=hw, sw_version=sw, services=services)


def decode_time(data: bytes) -> TimeReading:
    """Decode ``[0x23][u32 current]`` with an optional ``[u32 last_set]``."""
    if len(data) < TIME_LENGTH or data[0] != CMD_UTC_TIME:
        raise ProtocolError(f"invalid time response: {data.hex()}")
    (current,) = struct.unpack_from("<I", data, 1)
    last_set = None
    if len(data) >= TIME_WITH_LAST_SET_LENGTH:
        (last_set,) = struct.unpack_from("<I", data, 5)
    return TimeReading(current=current, last_set=last_set)
