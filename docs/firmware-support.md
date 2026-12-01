# Firmware support

Which pvvx firmware the integration works with, and why the minimum versions
are what they are. Command layouts and the sync flow are documented in the
code (`protocol.py`, `firmware.py`, `client.py`).

## Firmware families

| Family | Chips | Command characteristic | Minimum version |
|---|---|---|---|
| [ATC_MiThermometer](https://github.com/pvvx/ATC_MiThermometer) | Telink TLSR825x | `0x1F1F` | 4.6 (4.7 to detect a hardware RTC) |
| [BLE_THSensor](https://github.com/pvvx/BLE_THSensor) | Telink TLSR825x | `0x1F1F` | 4.7 |
| [THB2](https://github.com/pvvx/THB2) | PHY62x2 | `0xFFF4` | 1.0 |

BLE_THSensor was merged into ATC_MiThermometer in 4.8 and shares its
characteristic, so the integration treats the two as one family.

## How it works

All families speak the same command protocol: `0x00` returns the device type,
firmware version and feature flags, and `0x23` reads or sets the clock in
local-time seconds. Only the command characteristic and the device type
numbering differ.

The advertisement does not say which family a device runs. On each connection
the integration first checks the DIS Firmware Revision String
(`github.com/pvvx`, the same on every family), then uses whichever of the
command characteristics the device has.

## Minimum versions

The integration needs the `0x00` command, which every family added later than
`0x23`. On older firmware the sync fails with *no response to command 0x00*.

- **ATC_MiThermometer**: `0x00` first shipped in 4.6. 4.6 reports no feature
  flags, so devices with an RTC chip get the 24 h default interval meant for
  RC-oscillator clocks; 4.7 reports them correctly.
- **BLE_THSensor**: the 4.5 release lacks `0x00`, and later builds still
  numbered 4.5 have it, so 4.7 is the first version that certainly does.
- **THB2**: every release has it. TH05F support came in 1.4.

## Differences that matter

- **Hardware RTC.** Only some ATC_MiThermometer models (MJWSD05MMC,
  LYWSD02MMC, …) keep time on an RTC chip; the rest, and every THB2 and
  BLE_THSensor device, count on the RC oscillator and drift faster. This sets
  the default sync interval: 168 h with an RTC, 24 h without.
- **Clock speed adjustment.** ATC_MiThermometer and BLE_THSensor can trim the
  clock speed (command `0x24`); THB2 cannot. The integration does not use it.

## Other ways to set the clock

- The *Set time* button of pvvx's web configurators,
  [TelinkMiFlasher](https://pvvx.github.io/ATC_MiThermometer/TelinkMiFlasher.html)
  and [PHY62x2BTHome](https://pvvx.github.io/THB2/web/PHY62x2BTHome.html),
  sends the same `0x23` write.
- `auto_time_sync.py` in the THB2 repository reads the time from the `0x33`
  measurement notification instead. That only works on THB2, so the
  integration reads it with `0x23`, which has the same layout on every family.
