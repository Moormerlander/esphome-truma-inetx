# Changelog

## 1.0.7
- **New switch "Bluetooth Link"** (`type: ble_link`, in the example YAML): off releases the
  Bluetooth link for the Truma app – clean disconnect, the pairing is kept, no reconnect. On
  takes it back. Comes back on by itself after `release_timeout` (default 30 min, `0s` =
  never); always on after a restart. Status text "Released for the Truma app (… min left)".
  Frost protection on the ESP pauses while released.
- **Optional `release_on_ha_offline`** (e.g. `10min`, off by default): release the link while
  Home Assistant is unreachable, take it back when it returns. Frost protection pauses
  meanwhile; also set `api: reboot_timeout: 0s`.
- **Test option `max_mtu`** (e.g. `23`): limits the packet size towards the panel. For the
  iNet X Panel 2, which negotiates MTU 251 and stops answering at the first large frame
  (subscribe) – suspected cause, to be confirmed.
- `privacy: false` no longer calls the stack to switch privacy off (the stack refused it while
  running: "set local privacy failed with status: 0xc" – harmless, but confusing).
- No change for existing installations unless the new options are used.
- The example YAMLs load the tag `v1.0.7`.

## 1.0.6
- **Reconnect with `privacy: false`:** the ESP no longer hands the panel its identity key (IRK)
  when pairing without privacy (`ESP_BLE_SM_SET_INIT_KEY` = encryption key only; with
  `privacy: true` the IRK is still sent, the panel needs it to resolve the ESP's changing
  address). A peer that handed over an IRK sits on the panel controller's resolving list, and in
  the default network privacy mode a connection request from its plain public address may be
  ignored – which fits the `0x3E` reconnect failures that only a power-cycled panel solved.
  Found by a tester from a Bluetooth capture of the Truma app; with the change he reconnects
  reliably without power-cycling the panel. The panel's own IRK is still requested.
  **Takes effect at the next pairing:** installations with reconnect problems remove the
  pairing (ESP and panel) and pair again; stable installations need not do anything.
- The example YAMLs load the tag `v1.0.6`.

## 1.0.5
Four improvements taken over from [darenshaw/truma-inet-x-ha](https://github.com/darenshaw/truma-inet-x-ha)
(GPL-3.0, itself a fork of rpodgorny's hass-truma-inetx); the Combi command sequences were
verified on a Combi 6 by [WomoNET/ha-truma-inetx](https://github.com/WomoNET/ha-truma-inetx).
- **Keep-alive:** after 45 s without any message (heater off, quiet bus) the ESP asks the
  panel's Bluetooth management (`0x0601`) to describe itself. Its acknowledgement counts as a
  sign of life, so the 90 s watchdog no longer drops a healthy but quiet connection. A dead
  connection cannot answer and is still detected.
- **Ventilation (Fan only):** into it, `RoomClimate.Mode` first, then `AirCirculation.Active`
  on (otherwise a fan level set afterwards is ignored); out of it, `AirCirculation.Active` off
  first (which is what ends ventilation on the panel), then the new mode. A fan level chosen in
  ventilation with air circulation off switches it on first. Only where the heater publishes
  `AirCirculation.Active`.
- **Hot water step while hot water is off:** `WaterHeating.Active` on first, the step only once
  the heater reports on (1) or ready (2) – a step sent earlier left a Combi stuck in "ready".
- **Commands are checked:** the device must publish the new value within 15 s. If the panel
  acknowledges a command and never applies it, the session is restarted. Not checked: requests
  (`...Req`), text values, values that are already set. New option `verify_writes` (default
  `true`); `false` only logs a warning.
- Tests: keep-alive, unapplied write, follow-up commands.
- The example YAMLs load the tag `v1.0.5`.

## 1.0.4
Thanks to Bedfordcf1962 (#14) for the detailed report.
- **Heater not at 0x0201:** after a panel swap (iNet X replacing a CP plus) the heater can sit
  at another bus address, e.g. `0x0203`; all heater entities then stayed "unknown".
  - The example YAML now has `heater_address` under `substitutions:` – change it in one place.
  - The log warns ~20 s after connecting if the YAML uses 0x0201 but the heater answers
    elsewhere, and names the right address.
  - Parameter discovery now also asks 0x0202–0x0208 directly, so the heater's current values
    arrive at connect even at another address (may fix values staying "unknown" until changed).
- **Switches: anything but the off value counts as on.** `WaterHeating.Active` is `2` when the
  water is up to temperature ("on and ready"); the hot water switch showed "off" then.
  The binary sensors "Heating active" / "Hot water active" keep showing only `1` (heating right
  now); `2` means ready / up to temperature.
- README: troubleshooting entry for the heater address.

## 1.0.3
- **Leisure battery current on the NE364:** this unit reports `L1Bat.Current` in mA, not in
  0.01 A like the NE315 Gen2, so the sensor showed 10 times the real value. The example YAML
  now explains the factor (`multiply: 0.01` for NE315 Gen2, `0.001` for NE364); README note
  added. Reported by Olaf (#10).
- No change to the component code.

## 1.0.2
- **Fix for ESPHome 2026.12 / ESP-IDF 6.1:** compiling failed with
  `fatal error: mbedtls/aes.h: No such file or directory` (mbedtls 4 no longer has this
  header). The AES check for changing Bluetooth addresses (privacy) now uses a small
  built-in AES-128 (tested against the FIPS-197 and Bluetooth test vectors) and no
  longer needs mbedtls. Still works with older ESPHome versions.
- README: new section "ESPHome 2026.12 / ESP-IDF 6" (Home Assistant 2026.9+ needed, Clean
  Build Files) and descriptions of the diagnostic sensors.

## 1.0.1
- **New diagnostic entities** in the example YAMLs (`debug` and `uptime` components):
  Heap Free, Heap Max Block, Reset Reason, Uptime. They help to analyse crash reports –
  please include them when reporting crashes. If you use your own YAML, copy the
  `debug:` block and the four entries.
- No change to the component code.

## 1.0.0 – first stable release
- **`startup_delay` now defaults to 90 s** (at least `supervision_timeout` + 8 s). 28 s was too
  short for several panels with software 3.5.38; 90 s worked for all testers. An explicit
  `startup_delay:` in your YAML still wins.
- **Example YAML: `privacy: true`** (changing Bluetooth addresses). Recommended for new
  installations: after a drop the panel can no longer block the ESP with a dead "ghost" link.
  **Existing installations:** privacy needs a fresh pairing – keep `privacy: false`, or remove
  the pairing and pair again (see README).
- README: status 1.0.0, "Known limitations", WiFi troubleshooting (API drops vs. Bluetooth,
  board quality, external antenna), crash reports.
- Includes everything since 0.7: frost protection with Auto Off, panel timers, Combi E energy
  source, Aventa Compact Plus 2nd gen, LevelControl gas bottles, NE315, automatic reconnect.
- The example YAMLs load the tag `v1.0.0`.

## 0.9.0
- **Panel timers:** switches "Timer 1" … "Timer 6" arm/disarm the timers set up on the panel
  (`TimerConfig.TimerNState`), text sensors "Timer Schedule 1" … "6" show each slot
  (`format: timer`, e.g. `Comfort: 07:00-07:30, daily`), and "Active Timers" counts the armed
  ones (`TimerEnableCount`). Switches and schedules are disabled by default – enable the slots
  you use. The schedule itself is read-only (set on the panel). Parameters as documented by
  rpodgorny's hass-truma-inetx.
- No change to the component code; existing installations are not affected.
- The example YAML loads the tag `v0.9.0`.

## 0.8.8
- **Combi E:** new optional selects "Diesel" (or "Gas") and "Electric Power" (Off / 900 W /
  1800 W) for `EnergySrc.DieselLevel` / `EnergySrc.ElectricLevel`, commented out in the example
  YAML. Found and tested with a Combi D 4 E GEN2 – thanks to the tester!
- "Burner" is now **"Heater Running"** ("Heizgerät in Betrieb"): `System.FlameStatus` is also on
  with electric-only heating, and 2 (starting) now counts as on. Device class `running`.
  **The entity ID changes** – update dashboards/automations and delete the old, unavailable
  entity in Home Assistant.
- "Fan Level" is now **"Fan Level (Ventilation)"** – it only applies in ventilation mode. The
  entity ID changes as well.
- The example YAML loads the tag `v0.8.8`.

## 0.8.7
- After 5 session restarts in a row without a running session, the ESP now drops the link and
  reconnects instead of restarting the session over the same link forever. A tester's panel
  (software 3.5.38) stopped acknowledging frames on a link for good – 105 restarts in a row –
  while a fresh link registered fine.
- The example YAML loads the tag `v0.8.7`.

## 0.8.6
- Frost protection Auto Off now acts on every HEAT with a 5 °C set point (frost mode), no matter
  who set it, also after a restart or after switching frost protection off and on. Before, the
  ESP only switched off a heating it had started itself since its last restart. A higher set
  point is still never touched.
- Switching "Frost Protection" off and on no longer overwrites the last message
  (`On 06:45 · -0.1 °C`, `Done …`); it only toggles between "Ready" and "Off".
- The example YAML loads the tag `v0.8.6`.

## 0.8.5
- Climate: HEAT is written as `RoomClimate.Mode` 4 (heating by the air conditioner) when the
  climate's `appliance_address` is `0x0801` (Truma Aventa Compact Plus 2nd gen); all other
  appliances keep mode 3. Contributed in PR #4, tested with Aventa firmware 1.10.5 and panel
  3.5.38.
- New example `aventa-compact-plus-2.example.yaml` for the Aventa Compact Plus 2nd gen
  (climate, fan level, ambient light, mains connection), contributed in PR #5.
- The example YAML loads the tag `v0.8.5`.

## 0.8.4
- Fix: the frost protection lambda in the example YAML did not compile (`id()` of the climate
  is a pointer).
- The example YAML loads the tag `v0.8.4`.

## 0.8.3
- New switch "Frost Protection Auto Off" (off by default): when frost protection has switched
  the heater on, the ESP switches it off again once the room reaches 5 °C. Saves gas; the heater
  cycles instead. Status then shows `Done HH:MM · x.x °C`. If the heating is changed by hand
  (mode or set point), the ESP leaves it alone.
- The example YAML loads the tag `v0.8.3`.

## 0.8.2
- Shorter "Frost Protection Status" text so it fits a dashboard tile: `Ein 16:16 · 4.4 °C`
  (EN: `On 16:16 · 4.4 °C`) instead of `25.11. 16:16: eingeschaltet bei 4.4 °C`. The date is
  still visible in Home Assistant as the time the entity last changed.
- The example YAML loads the tag `v0.8.2`.

## 0.8.1
- Frost protection threshold can now be set from 0 °C (was 3 °C); default stays 5 °C.
- The example YAML loads the tag `v0.8.1`.

## 0.8.0
- Frost protection on the ESP, also without Home Assistant: new entities "Frost Protection"
  (switch, off by default in the example YAML), "Frost Protection Threshold" (3–10 °C, default
  5 °C) and "Frost Protection Status". With the heater off and the room temperature below the
  threshold for 10 minutes, the ESP sets the heater to HEAT 5 °C. A heating set by hand is never
  changed. Built in the example YAML (template switch/number/text sensor plus an interval).
- The example YAML loads the tag `v0.8.0`.

## 0.7.8
- `startup_delay` is now on by default: after a restart the ESP waits `supervision_timeout` + 8 s
  (28 s by default) before it connects. Until then the panel still holds the old link and refuses
  a new one – with panel software 3.5.38 it then refused every attempt until power-cycled.
  Confirmed by a tester (issue #1): with the wait the ESP reconnects after an OTA update by
  itself. `startup_delay: 0s` turns it off.
- `L1Bat.Current` (×0.01 A, + = charging) confirmed on a NE315 Gen2.
- README: check "WiFi Signal" first on radio timeouts (better than −70 dBm).

## 0.7.7
- Test options for panels that refuse the ESP after every restart until power-cycled (status 133 /
  0x3e, issue #1): `startup_delay` waits after boot before the first connection, so the panel has
  dropped the old link; `disconnect_on_shutdown` ends the link cleanly before a planned restart
  (OTA, restart button). Both off by default; the example YAML lists them as comments.
- Nordelettronica NE315 Gen2 (thanks to a tester): the example YAML adds leisure battery state of
  charge (`L1Bat.SoC`), current (`L1Bat.Current`, 0.01 A, + = charging), nominal capacity
  (`L1Bat.NomCapacity`) and D+ (`PowerSupply.DPlus`). Other units leave them "unknown".

## 0.7.6
- Fix: `lang/de.yaml` and `lang/en.yaml` contained the key `gas_level` twice (heater gas stage
  and gas bottle level), so ESPHome 2026.11 rejected them ("Duplicate key"). The gas bottle
  names now use their own keys `gas_bottle_level`, `gas_bottle_contents`,
  `gas_bottle_temperature` and `gas_bottle_label`. Reported in issue #1 – thanks!
- New check `tests/check_lang.py`: duplicate or missing keys in the language files.

## 0.7.5
- Up to two gas bottles: new option `instance:` (1, 2, ...) for every entity. It picks the
  n-th bus device that publishes the topic, in ascending address order, so two Truma
  LevelControl sensors work without looking up their addresses. The example YAML now has
  "Truma Gas Bottle 1" and "2" with level, contents, temperature and the bottle's label
  from the panel (`GasBtl.Name`), which shows which bottle is which.

## 0.7.4
- Gas bottles (Truma LevelControl, untested): the example YAML adds a device "Truma Gas" with
  level (%), contents (kg) and bottle temperature (`GasBtl.FillLevelP`, `FillLevelW`,
  `Temperature`), with names in `lang/de.yaml` and `lang/en.yaml`. Two bottles need an
  `address:` per sensor (see README).
- The log now shows the ESP-IDF version under the component version (helps with bug reports).

## 0.7.3
- ESPHome 2026.11 or later is required: from 2026.11 every sub-device needs `relation:`. The example
  YAML sets `relation: via` (heater, power system and panel are separate devices reached through
  the ESP), which keeps the existing device and entity IDs in Home Assistant.

## 0.7.2
- Reconnect after a link loss during login: the ESP-IDF Bluetooth stack can drop the panel key
  from RAM ("Deleting unpaired device"), although it is still in flash. The ESP then tried to
  pair from scratch and the panel refused ("pairing not supported", 0x52) until the ESP was
  restarted by hand. The ESP now restarts itself in this case (at most twice in a row) and
  reconnects with the stored key.

## 0.7.1
- Room, water and panel temperature no longer alternate. The heater and the panel send each
  temperature twice, about 0.3 s apart, and the first message is 0.4 °C higher (checked against
  a separate thermometer: the second value is the right one). The ESP now holds every update
  for 0.8 s and passes on only the last value of such a pair. All entities therefore update
  0.8 s later than before.

## 0.7.0 – first public beta
- Diagnostics: new button `type: log_raw` logs every parameter message in full for 2 minutes
  (used to track down the room/water temperature that alternates between two values).
- Entities grouped into ESPHome sub-devices: "Truma Heater" (Combi: heating and hot water),
  "Truma Power" (EBL), "Truma Panel". Connection and diagnostics stay on the ESP itself.
- One example YAML (`truma-inetx.yaml`) instead of two: the language is chosen with one line,
  which loads `lang/de.yaml` or `lang/en.yaml` (entity names, device names, status texts).
- The example YAML loads component and language file from the tag `v0.7.0`, so an update on
  `main` never changes a working installation by surprise.
- Known issues: room and water temperature alternate between two values about 0.4-0.5 °C
  apart; some status values (battery, tank sensors, energy mode) are not decoded yet;
  ESP32-C3/S3/C6 are not supported.

## 0.6.5
- Panel clock: the panel ignores writes to `TimeAndDate.SystemTime`. The ESP now writes the
  time as text (`TimeAndDate.Time` "HH:MM", `TimeAndDate.Date` "DD.MM.YY"), checks the panel's
  next minute report and stops the daily attempts if the panel does not take it.

## 0.6.4
- Panel clock: the ESP writes the Home Assistant time 15 s after connecting and then once a day
  (option `time_sync`, default on) and checks the time the panel displays.
- New button `type: sync_time` ("Set Panel Clock").
- Subscribes to `TimeAndDate`, so "Panel Time" updates live.

## 0.6.3
- The panel rejects connection intervals of 30-50 ms ("unacceptable connection interval").
  The ESP now keeps ESPHome's interval (8.75-11.25 ms) and only raises the supervision timeout.
- Timer entities removed from the example YAML (`format: timer` still works if you add them).
- New diagnostic sensor `type: link_params` ("Radio Link"): interval, latency and supervision
  timeout actually in use, read back from the Bluetooth stack.

## 0.6.2
- After connecting, the ESP asks for a supervision timeout of 20 s (new option
  `supervision_timeout`). Previously the link dropped after 8 s without a packet.

## 0.6.1
- New option `language: en | de` for the texts the ESP produces (connection status,
  "Last Disconnect", timer schedules). The German example YAML sets `de`, the English one `en`.

## 0.6.0
- Pairing code removed (the panel always pairs without a code).
- Sensors bound to fixed device addresses; room and water temperature no longer flip.
- `climate`: new option `appliance_address`.
- `text_sensor`: `format: timer` (readable timers) and `format: firmware`.
- Example YAML with all known parameters: 12 V main switch, air circulation, panel
  temperature, target temperatures, gas level, battery and tank state, display brightness
  and timeout, screensaver, firmware versions, panel clock, 6 timers.
- Example YAML in English (`truma-inetx.en.yaml`) and German (`truma-inetx.de.yaml`).
- Electric heating element removed from the example (Combi E only).

## 0.5.0
- The ESP never closes a working connection itself; if something goes wrong only the Truma
  session is restarted (the panel does not accept a new connection after a disconnect).
- New sensor "Last Disconnect" (time, reason, duration).

## 0.4.0
- Version number as a sensor, in the log and in the device info.
- Experiment with a pairing code (passkey).
