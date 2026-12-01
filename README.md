<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="custom_components/pvvx_time_sync/brand/dark_logo.png">
    <img alt="pvvx BLE Time Sync" src="custom_components/pvvx_time_sync/brand/logo.png" height="96">
  </picture>
</p>

# pvvx BLE Time Sync

[![GitHub Release](https://img.shields.io/github/v/release/parkghost/pvvx-time-sync)](https://github.com/parkghost/pvvx-time-sync/releases)
[![HA Version](https://img.shields.io/badge/HA-2026.11.0+-green.svg)](https://www.home-assistant.io/)
[![GitHub License](https://img.shields.io/github/license/parkghost/pvvx-time-sync)](https://github.com/parkghost/pvvx-time-sync/blob/main/LICENSE)
[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/parkghost/pvvx-time-sync)

Keeps the clock of pvvx-firmware BLE thermometers right, from Home Assistant.

Thermometers with a clock screen, such as the Xiaomi MJWSD05MMC, keep time on
their own and drift. pvvx firmware lets you set the clock, but only over a
Bluetooth connection, by hand. This integration does it for you: it connects
on a schedule, measures how far the clock has drifted, and writes the time
back within about a second. It also follows daylight saving time changes,
which the firmware knows nothing about.

It connects through any connectable Bluetooth adapter or
[ESPHome Bluetooth proxy](https://esphome.io/components/bluetooth_proxy.html)
(`active: true`), with no device-specific ESPHome configuration. Temperature
and humidity keep coming from the built-in BTHome integration; this
integration only adds a time sync device next to it.

## Supported devices

Any device running one of these pvvx firmwares:

| Firmware | Example devices | Minimum version |
|---|---|---|
| [ATC_MiThermometer](https://github.com/pvvx/ATC_MiThermometer) | Xiaomi MJWSD05MMC, LYWSD02MMC, LYWSD03MMC (clock screen on), MHO-C401 | 4.6 |
| [BLE_THSensor](https://github.com/pvvx/BLE_THSensor) | Tuya TS0201 | 4.7 |
| [THB2](https://github.com/pvvx/THB2) | Tuya TH05F, TH05, TH04 | 1.0 (TH05F: 1.4) |

Older versions fail to sync with *no response to command 0x00*; update the
firmware with pvvx's web flasher. On ATC_MiThermometer 4.6 every device looks
like it has no RTC chip, so the default sync interval is 24 h instead of
168 h; 4.7 fixes that. Devices protected by a connection PIN code are not
supported.

Verified on real hardware:

- Xiaomi MJWSD05MMC (ATC_MiThermometer 5.9)

Other devices speak the same protocol and are expected to work. Reports of
other models, working or not, are welcome in an
[issue](https://github.com/parkghost/pvvx-time-sync/issues).

Why the minimum versions are what they are, and how the firmwares differ, is
in [docs/firmware-support.md](docs/firmware-support.md).

## Installation

Requires Home Assistant 2026.11 or newer with a connectable Bluetooth adapter
or an ESPHome Bluetooth proxy with `active: true`.

### Marketplace (recommended)

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=parkghost&repository=pvvx-time-sync&category=integration)

1. Click the button above, or go to **Settings → Marketplace** and search for
   **pvvx BLE Time Sync**.
2. Click **Install**.
3. Restart Home Assistant.

### Manual

Copy `custom_components/pvvx_time_sync` into the `custom_components` folder of
your Home Assistant configuration and restart Home Assistant.

## Adding a device

[![Open your Home Assistant instance and start setting up pvvx BLE Time Sync.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=pvvx_time_sync)

- **Discovered automatically:** clocks advertising their default names
  (`BTH_…`, `BTE_…`, `D02_…`, `TH04-…`, `TH05-…`, `TH05D-…`, `TH05F-…`)
  appear under *Settings → Devices & services → Discovered*.
- **Added by hand:** for renamed or other pvvx devices, click the button above
  (or *Add integration → pvvx BLE Time Sync*) and pick the device from the
  nearby ones.

Adding a device does not connect to it. The first sync runs about 30 seconds
later and checks that the device really runs pvvx firmware. The device entry
takes the name and area of the BTHome device with the same address; model and
firmware version fill in after the first sync.

## Entities

| Entity | Description |
|---|---|
| `button` Sync time | Sync now. Unavailable while no adapter or proxy sees the device. |
| `switch` Auto sync | Sync on a schedule. |
| `number` Auto sync interval | Hours between automatic syncs. |
| `sensor` Last sync | When the last successful sync ran. |
| `sensor` Next sync | When the next automatic sync or retry runs; unknown while *Auto sync* is off or has stopped. |
| `sensor` Drift before sync | Device clock minus real time, in seconds, just before the last sync. |

## How syncing works

**Each sync** connects, reads the device clock to report the drift, then
writes the current time so that it arrives as a new second begins. The device
answers with its new time, and the sync fails unless that is within a second
of what was written.

**Schedule.** With *Auto sync* on, a sync is due one *Auto sync interval*
after the last successful one. The default interval is 168 h for devices with
an RTC chip and 24 h for the rest, whose clocks drift faster. The last sync
time is stored, so restarts do not reset the schedule; a sync that fell due
while Home Assistant was down runs shortly after startup. Pressing *Sync time*
counts as a sync and restarts the schedule. A press during a running sync
waits for its result instead of starting another.

**Daylight saving time.** The firmware keeps the local time it was given and
has no time zone rules. When Home Assistant's UTC offset changes (a DST
transition or a new time zone setting), the next sync moves to that moment,
so the clock is never an hour off. *Drift before sync* leaves the offset change
out and still shows the clock's own drift.

**Retries within a sync.**

- Connecting: up to 3 attempts, each through whichever adapter or proxy sees
  the device at that moment.
- Reading from the device: resent up to 3 times when it does not answer within
  2 seconds.
- Writing the time: never resent, since a resent time would already be stale.

**Retries after a failed sync** (with *Auto sync* on): after 15 minutes, then
30 minutes, 1 hour, 2 hours and so on, never longer than the sync interval. A
successful sync returns to the normal schedule. Failures raise no
notifications: *Last sync* shows when the last one succeeded, and pressing
*Sync time* shows the error.

**When syncing stops.** If two syncs in a row find no supported pvvx firmware,
automatic syncing stops and a repair issue explains why.

## Known limitations

- **The display can lag the clock by a few seconds.** The firmware counts
  seconds while the device is awake, and it wakes once per advertising
  interval (5 seconds by default on MJWSD05MMC). A new minute can therefore
  show up to one advertising interval late, by a different amount each minute.
  The clock itself stays within about a second. A shorter advertising
  interval, set in pvvx's web configurator, shortens the lag at the cost of
  battery life.
- **About one second of accuracy.** The firmware keeps whole seconds and does
  not restart its sub-second count when the time is written.

## Troubleshooting

- **A sync fails with *no response to command 0x00*:** the firmware is older
  than the minimum version above, or its answers are lost on a weak link.
  Update the firmware, or move an adapter or proxy closer to the device.
- **A repair issue says the device does not run pvvx firmware:** the device
  runs stock or other firmware. Flash pvvx firmware and reload the entry, or
  remove it.
- **Anything else:** turn on debug logging for
  `custom_components.pvvx_time_sync` and `bleak_retry_connector`, press
  *Sync time*, and attach the log to an
  [issue](https://github.com/parkghost/pvvx-time-sync/issues).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
