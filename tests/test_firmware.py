"""Tests for pvvx firmware family definitions."""

from custom_components.pvvx_time_sync.firmware import ATC, FIRMWARES, THB2
from custom_components.pvvx_time_sync.protocol import DeviceId


def test_resolve_model_fixes_lywsd02_typo() -> None:
    assert ATC.resolve_model("LYWSDO2MMC", DeviceId(49, 0x59, 0)) == "LYWSD02MMC"


def test_resolve_model_falls_back_to_device_type() -> None:
    assert ATC.resolve_model(None, DeviceId(12, 0x59, 0)) == "MJWSD05MMC_EN"
    assert ATC.resolve_model("", DeviceId(250, 0x59, 0)) == "pvvx device 250"


def test_resolve_model_uses_the_family_device_types() -> None:
    # Each family numbers its devices on its own: 25 is TH05F only on THB2.
    assert THB2.resolve_model(None, DeviceId(25, 0x21, 0)) == "TH05F"
    assert ATC.resolve_model(None, DeviceId(25, 0x59, 0)) == "pvvx device 25"


def test_resolve_model_strips_ble_thsensor_offset() -> None:
    # BLE_THSensor reports the ATC_MiThermometer type id plus 0x100.
    assert ATC.resolve_model(None, DeviceId(0x111, 0x47, 0)) == "TS0201"


def test_resolve_model_leaves_other_high_type_ids_unknown() -> None:
    # Only BLE_THSensor's +0x100 is an offset; other high ids are not guessed.
    assert ATC.resolve_model(None, DeviceId(0x201, 0x59, 0)) == "pvvx device 513"
    assert THB2.resolve_model(None, DeviceId(0x119, 0x21, 0)) == "pvvx device 281"


def test_families_have_distinct_command_characteristics() -> None:
    # The characteristic found on connect is what tells the families apart.
    uuids = [firmware.command_char_uuid for firmware in FIRMWARES]
    assert len(set(uuids)) == len(uuids)
