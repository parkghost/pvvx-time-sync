"""pvvx firmware families that share the command protocol.

Every family answers the commands in ``protocol.py`` with the same layouts,
but on its own command characteristic, and numbers its device types on its
own. See ``docs/firmware-support.md`` for the sources.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from .protocol import DeviceId

# DIS Firmware Revision String of every pvvx firmware family.
PVVX_FIRMWARE_SIGNATURE = "github.com/pvvx"

# The firmware ships this DIS model string with a letter O instead of a zero.
_MODEL_FIXUPS = {"LYWSDO2MMC": "LYWSD02MMC"}


@dataclass(frozen=True, slots=True)
class Firmware:
    """One pvvx firmware family."""

    name: str
    command_char_uuid: str
    device_types: Mapping[int, str]
    # Offsets some builds add to the type id in hw_version.
    type_id_offsets: tuple[int, ...] = (0,)

    def resolve_model(self, dis_model: str | None, device_id: DeviceId) -> str:
        """Pick a model name, preferring the DIS string over the device type id."""
        if dis_model:
            model = dis_model.strip("\x00 ")
            return _MODEL_FIXUPS.get(model, model)
        hw_version = device_id.hw_version
        for offset in self.type_id_offsets:
            if model := self.device_types.get(hw_version - offset):
                return model
        return f"pvvx device {hw_version}"


# Telink chips: pvvx/ATC_MiThermometer, and pvvx/BLE_THSensor merged into it.
# DEVICE_TYPE ids from src/app_config.h. LYWSD03MMC reports its board revision
# in hw_version instead, so the DIS model string takes precedence.
ATC = Firmware(
    name="ATC_MiThermometer",
    command_char_uuid="00001f1f-0000-1000-8000-00805f9b34fb",
    device_types={
        1: "MHO-C401",
        2: "CGG1-M",
        6: "CGDK2",
        7: "CGG1-M 2022",
        8: "MHO-C401N",
        9: "MJWSD05MMC",
        11: "MHO-C122",
        12: "MJWSD05MMC_EN",
        13: "MJWSD06MMC",
        16: "TB03F",
        17: "TS0201",
        18: "TNK01",
        22: "TH03Z",
        27: "ZTH01",
        28: "ZTH02",
        29: "PLM1",
        30: "ZTH03",
        31: "LKTMZL02",
        33: "ZTH05Z",
        37: "ZY-ZTH02",
        38: "ZY-ZTH02Pro",
        39: "ZG-227Z",
        44: "ZG-303Z",
        45: "ZBEACON-TH01",
        46: "ZB-MC",
        47: "ZBEACON-TH01 v2",
        49: "LYWSD02MMC",
        51: "ZG-204ZV",
        52: "TS0201_WING",
    },
    # BLE_THSensor reports its type id plus 0x100.
    type_id_offsets=(0, 0x100),
)

# PHY62x2 chips: pvvx/THB2. DEVICE ids from bthome_phy6222/source/config.h,
# named after each build's DIS model string.
THB2 = Firmware(
    name="THB2",
    command_char_uuid="0000fff4-0000-1000-8000-00805f9b34fb",
    device_types={
        19: "THB2",
        20: "BTH01",
        21: "TH05",
        23: "THB1",
        24: "TH05D",
        25: "TH05F",
        26: "THB3",
        32: "KEY2",
        34: "TH04",
        42: "HDP16",
        43: "TN6AT",
    },
)

# Probed in this order when connecting; the first command characteristic
# the device has decides the family.
FIRMWARES: tuple[Firmware, ...] = (ATC, THB2)
