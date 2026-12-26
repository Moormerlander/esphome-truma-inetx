# Truma iNet X → ESPHome (direct BLE connection)

🇬🇧 English · 🇩🇪 [Deutsche Version](README.de.md)

ESPHome component for a **classic ESP32**: the ESP pairs with the Truma iNet X panel by
itself and keeps the Bluetooth connection open permanently. Home Assistant only talks to
the ESP via the ESPHome API over WiFi.

No Home Assistant integration (`truma_inetx`) and no Bluetooth proxy needed.

> **Status: 1.0.7 (December 2026) – first stable release.** See [Known limitations](#known-limitations).
> Tested with an iNet X Pro panel (software 3.4.27), a Combi 6 heater and a Schaudt EBL; by testers
> also with panel software 3.5.38, Combi D 4 GEN2, Combi 4 D E, Aventa compact, Aventa Compact Plus
> 2nd gen and a Nordelettronica NE315 Gen2.
> With a **classic ESP32** (ESP32-D0WD) the connection is stable (long-term tests of several
> weeks). The ESP32-C3 is not supported, see [Hardware](#hardware).
>
> **Please report your experience** in the [Issues](https://github.com/Moormerlander/esphome-truma-inetx/issues):
> panel type and software, heater/AC, ESP32 board, how long the connection holds
> ("Last Disconnect" sensor) and, if something fails, the ESPHome log.

## Quick start

### Requirements
- A **classic ESP32**, e.g. "ESP32 DevKit" or "ESP32-WROOM-32". **Not** a C3, S3 or C6 (see [Hardware](#hardware)).
- Home Assistant with the **ESPHome add-on** (ESPHome Builder), version 2026.11 or later.
- **ESPHome 2026.12 or later:** use component **v1.0.2 or newer** (see
  [ESPHome 2026.12 / ESP-IDF 6](#esphome-202612--esp-idf-6)).
- A USB cable and Chrome or Edge for the first flash.

### 1. Clean up
- If you used the "Truma iNet X (BLE)" HA integration before: **delete** it, otherwise two devices compete for the panel.
- On the panel, under *Connected smartphones*, delete old entries, especially the one of your former Bluetooth proxy. The panel only stores a few devices.

### 2. Create the device in the ESPHome Builder
1. **+ New Device** → give it a name, e.g. `truma-inetx` → choose **ESP32**.
2. Finish the wizard. It creates a small starter YAML with an **API key**: copy it.
3. Click **Edit** on the device, replace the whole content with [`truma-inetx.yaml`](truma-inetx.yaml) and save.
4. **Language:** at the top, `packages: language:` points to `lang/de.yaml`. Change it to `lang/en.yaml` for English. The language file sets all entity names, the device names and the status texts.

### 3. Add the secrets
In the ESPHome Builder open **Secrets** (top right) and add, following [`secrets.example.yaml`](secrets.example.yaml):

```yaml
wifi_ssid: "My-WiFi"
wifi_password: "…"
api_encryption_key: "…"     # the key from step 2
ota_password: "…"           # any password
fallback_password: "…"      # any password, at least 8 characters
```

### 4. First flash over USB
1. Connect the ESP to your computer via USB.
2. On the device choose **Install → Plug into this computer**. ESPHome fetches the component from GitHub by itself.
3. From now on all updates go over WiFi.

### 5. Add it to Home Assistant
- HA reports a newly discovered ESPHome device under *Settings → Devices & services*: **Add**, and enter the API key if asked.
- You then get the ESP itself plus the devices **Truma Heater**, **Truma Power** and **Truma Panel**.

### 6. Place the ESP
As close to the panel as possible (a few metres, line of sight), with permanent power (12 V → 5 V USB adapter).

### 7. Pair the panel
1. On the panel start **"Add new device"**.
2. Right after that press **"Pair Panel"** on the ESP in HA.
3. Wait until "Connection Status" shows **"Connected"**. No code is needed. "Something went wrong" on the panel can be ignored.
4. Check: the panel lists **exactly one** entry for the ESP, with a Bluetooth symbol.

### Good to know
- **After a firmware update** the ESP usually reconnects by itself. If not: power-cycle the panel briefly, do not pair again.
- **Pair again** only if the status says "Panel rejects this device", and delete **all** old entries on the panel first.

---

## Key findings from real-world testing

1. **The ESP must appear exactly once in the panel's device list.** The panel adds a *new*
   entry on every pairing and does not replace the old one. With two entries for the same
   MAC address, the panel's Bluetooth module discards the pairing after one or two hours
   ("Panel rejects this device: pair again").
   **Always delete all old entries on the panel before pairing again.**
2. **After a connection has been closed, the panel does not accept a new one** – neither
   from the ESP nor from the Truma app – until the panel has been power-cycled (Bluetooth
   error `0x3e`). That is why, since 0.5.0, the ESP **never** closes a working connection
   itself. If something goes wrong it only restarts the Truma session over the existing
   radio link, also when you press "Reconnect".
3. **Every flash closes the connection.** Since 0.6.3 the ESP usually reconnects by itself.
   If not: power-cycle the panel briefly. The pairing survives that, no need to pair again.
4. The panel always pairs **without a code** ("Just Works"). Its Bluetooth module is a
   separate device on the Truma bus (address 0x0601, `BleDeviceManagement`).
5. While the ESP is connected, the panel shows "To pair further devices please close other
   iNet X apps". It only allows one app connection at a time.
6. Several devices report the same values (e.g. `AirHeating.Temp`). Without `address:` the
   value flips back and forth – always bind sensors to one device (heater 0x0201,
   panel 0x0101, power distribution unit 0x0405).

### Re-pairing step by step

1. Power-cycle the panel (only needed if there was a connection before or you just flashed).
2. On the panel, under *Connected smartphones*, delete **all** entries of the ESP.
3. In Home Assistant press "Remove Pairing".
4. On the panel start "Add new device", right after that press "Pair Panel" in Home Assistant.
5. Check: the panel shows **exactly one** entry with a Bluetooth symbol.

### Diagnostic sensors

- "Last Disconnect": time, reason (HCI code) and duration of the last connection
- "BLE Free Slots", "BLE Module State": state of the panel's Bluetooth module
- "Firmware Version": version of this component
- "Radio Link": connection interval and supervision timeout actually in use
- "Heap Free", "Heap Max Block": free memory and largest free block (since 1.0.1). If they
  keep falling over hours, that points to a memory leak; a very small max block makes
  crashes likely.
- "Reset Reason", "Uptime": why and when the ESP last restarted (since 1.0.1)

---

## Why this is more stable

The Home Assistant integration works, but the connection runs through many layers it does
not control. Its own documentation lists the causes:

| Problem with HA + proxy | With the dedicated ESP |
|---|---|
| HA picks **on every connection attempt** whether to use the proxy or the local adapter. But the pairing (bond) exists on only *one* of them. | There is exactly one central, and it holds the bond. |
| The panel uses a **constantly changing Bluetooth address (RPA)**. Whether the host can resolve it depends on kernel and BlueZ (regression since Linux 6.19). | The ESP stores the panel's identity key (IRK) when pairing and resolves the address itself (AES, as in the Bluetooth specification). |
| The proxy shares its connection slots with other BLE devices (battery BMS, sensors …). | The ESP does nothing else. |
| BlueZ writes without timeout, hanging disconnects, reload issues in HA. | Every stage has its own timeout. |
| Power saving / restarts of the HA host interrupt the connection. | The ESP keeps the connection while HA restarts. The values are back immediately. |

What remains are quirks of the **panel itself**:
- After a closed connection the panel does not accept a new one until it is power-cycled
  (see "Key findings").
- After a restart the internal bus is "deaf" for about 90 s. The ESP retries automatically.

---

## Hardware

- **Classic ESP32** (ESP32-WROOM / "ESP32 DevKit", `board: esp32dev`)
  Tested boards: ESP32 DevKit (ESP32-D0WD), ESP32-WROOM-32U with external antenna,
  AZ-Delivery D1 Mini ESP32 (ESP32-WROOM-32). Single boards can have faulty Bluetooth –
  see Troubleshooting.

> **Important:** With the **ESP32-C3** (and probably S3/C6) pairing and data work, but
> **reconnecting** after a drop does not. The Bluetooth stack of these chips looks up bonded
> devices through address resolution in the radio controller, and that does not find the
> panel (measured on 14 Nov 2026). The classic ESP32 resolves the address in software, just
> like the ESPHome Bluetooth proxy.
- USB power from the vehicle's 12 V system (12 V → 5 V USB adapter)
- **Placement:** as close to the panel as possible (a few metres, line of sight).

---

## Pairing in detail

1. Leave the panel on its **normal screen**.
2. In Home Assistant press **"Pair Panel"**. The ESP is now in pairing mode for 120 s (see
   sensor "Connection Status").
3. **Now** put the panel into **add-device mode** (Truma app or panel menu).
4. Wait. The log shows `Paired with the Truma panel`, then `Connected`.

Notes:
- At the end the panel may show **"Something went wrong"**. This only refers to Truma's app
  handshake and can be ignored. What counts is the Bluetooth symbol next to the entry on the
  panel and the sensor "Panel Connected".
- **On a campsite:** in pairing mode the ESP only connects to a panel that advertises
  *without a name*. Only a panel in add-device mode does that. Other panels in normal
  operation send their name and are skipped. A panel that refuses pairing is ignored for the
  rest of the pairing window.
- After pairing, the ESP **only connects to this one panel** (address resolution with the
  stored IRK).
- Status **"Panel rejects this device: pair again"**: the panel has forgotten the ESP. Clear
  the device list on the panel and pair again.

---

## Configuration

```yaml
truma_inetx:
  id: truma_hub
  time_id: ha_time          # optional: time for the panel
  user_name: "Home Assistant"
  pairing_timeout: 120s
  log_parameters: false     # true = log every value change
  language: en              # en | de: language of status, "Last Disconnect" and timer texts
  supervision_timeout: 20s  # how long the link survives without hearing the panel (2-32 s)
  time_sync: true           # set the panel clock from time_id after connecting and daily
  verify_writes: true       # restart the session if the panel takes a command and never applies it
  privacy: true             # changing Bluetooth addresses (recommended for new installations, see below)
  startup_delay: 90s        # wait after boot before connecting (default: 90 s)
  disconnect_on_shutdown: false  # test option: disconnect cleanly before a planned restart
```

**After a restart the ESP waits before it connects** (`startup_delay`, by default **90 s**
since 1.0.0; before: 28 s, which was too short for several panels with software 3.5.38). Until then the panel still holds the link from before
the restart, and a connection attempt is refused (log: `status=133` or `0x3e`) – with panel
software 3.5.38 the panel then refused every attempt until it was without power. Confirmed by
a tester: with the wait it reconnects after an OTA update by itself. `startup_delay: 0s` turns
it off. `disconnect_on_shutdown: true` (ends the link cleanly before a restart) stays as a
test option; so far it has not been needed.

**`privacy: true` – recommended for new installations.** The ESP then uses changing
(resolvable) Bluetooth addresses, like a phone. Background: after a drop, some panels
(software 3.5.38) keep a dead "ghost" link to the ESP and show it twice in their device list.
With a fixed address the panel then refuses the ESP until it is power-cycled. With privacy the
ESP gets back in by itself and the ghost entry disappears later. The example YAML has
`privacy: true` since 1.0.0.

> **Upgrading an existing installation:** privacy only works with a **fresh pairing**. Either
> keep `privacy: false` (nothing changes), or set `privacy: true`, flash, press **"Remove
> pairing"**, delete the ESP in the panel's device list and **pair again**. If you copy the
> new example YAML over an old installation without re-pairing, the ESP cannot connect.

**`privacy: false` and the identity key (since 1.0.6).** Up to 1.0.5 the ESP handed the panel
its Bluetooth identity key (IRK) at pairing, also with `privacy: false`. Under the Bluetooth
rules a device that did so has to connect from a changing private address; the panel's
Bluetooth chip may silently ignore it when it comes from its fixed address. That fits the
reconnect failures (`0x3E`) that only a power-cycled panel solved. Since 1.0.6 the ESP only
hands over the key with `privacy: true`. Found by a tester from a Bluetooth capture of the
Truma app; with the change he reconnects reliably without power-cycling the panel.

> **Only takes effect when pairing.** If your ESP runs stably: nothing to do. If you know the
> reconnect problem with `privacy: false`: update to 1.0.6, press **"Remove pairing"**, delete
> the ESP in the panel's device list and **pair again**. An OTA update keeps the pairing; a
> flash with the ESPHome web flasher erases it (then pair again).

**Power distribution unit NE315 Gen2** (Nordelettronica, address 0x0405) also reports the
leisure battery's state of charge (`L1Bat.SoC`, %), current (`L1Bat.Current`, 0.01 A,
+ = charging), nominal capacity (`L1Bat.NomCapacity`, Ah) and D+ (`PowerSupply.DPlus`). The
example YAML has these; with other units they stay "unknown".

> **Battery current depends on the unit:** the NE315 Gen2 reports the current in 0.01 A, the
> **NE364 in mA**. The example YAML uses `multiply: 0.01`. If "Leisure Battery Current" shows
> 10 times the value on the panel (e.g. −11.7 A instead of −1.2 A), change the filter of this
> sensor to `multiply: 0.001`.

The bus behind the panel is generic. Every value is a `topic` + `param` and comes from a
device with a bus address (panel 0x0101, heater 0x0201, power distribution unit 0x04xx,
gas bottles 0x06xx …). Without `address:` the device that reported the value last is used.
With `address: 0x0603` you pin it, e.g. with two gas bottles.

**Which values do I have?** Press the button "Dump All Parameters to Log". The log then
lists every parameter of every device with its current value. Alternatively
`log_parameters: true`.

| Platform | Options |
|---|---|
| `sensor` | `topic`, `param`, `address`. Raw number, scale with `filters: - multiply: 0.1`. Lists report their length. |
| `binary_sensor` | `topic`/`param`/`address` and optionally `on_values: [1]` (default: anything ≠ 0), **or** `type: connected \| paired \| pairing_mode` |
| `text_sensor` | `topic`/`param`/`address` with optional `format: timer` (readable timer) **or** `format: firmware` + `address` (firmware version of a device), **or** `type: status \| version \| last_disconnect \| link_params` |
| `number` | `topic`, `param`, `address`, `min_value`, `max_value`, `step`, `scale` (displayed = value × scale; temperatures: `0.1`) |
| `select` | `topic`, `param`, `address`, `options: {0: "Eco", 1: "Comfort"}` |
| `switch` | `topic`, `param`, `address`, `on_value` (1), `off_value` (0) |
| `button` | `type: pair \| unpair \| reconnect \| dump \| log_raw \| measure \| sync_time \| write` (for `write`: `topic`, `param`, `value`, `address`; `log_raw` logs every message in full for 2 min) |
| `climate` | `supported_modes: [HEAT, FAN_ONLY, COOL, AUTO, DRY]`, `appliance_address: 0x0201` (heater whose values are shown) |

How the thermostat entity works:
- The mode is `RoomClimate.Mode` on the panel.
- Depending on the mode, the target temperature is `AirHeating.TgtTemp`, `AirCooling.TgtTemp`
  (air conditioner) or `RoomClimate.TgtTemp` (auto).
- The current temperature is `AirHeating.Temp`.

Writes go to the device that reports the value. Only `RoomClimate` goes to the panel.

### Frost protection

The ESP itself watches for frost – also when Home Assistant or the WiFi is down (it only
needs the link to the panel). With **"Frost Protection"** on, the heater off and the room
temperature below **"Frost Protection Threshold"** (default 5 °C) for 10 minutes, it sets the
heater to **HEAT 5 °C** (the lowest set point of the panel) and notes it in **"Frost Protection
Status"**. A heating set by hand is never changed. Off by default in the example YAML.

**"Frost Protection Auto Off"** (off by default, only together with "Frost Protection"): when the
heater is on **HEAT with 5 °C**, the ESP switches it off again once the room reaches 5 °C – no
matter who set it, also after a restart. 5 °C counts as frost mode; a higher set point is real
heating and is never touched. This saves gas because the room
stays colder on average – in return the heater cycles on and off more often in cold nights. The
status then shows e.g. `Done 03:40 · 5.0 °C`.

Turn it off when the vehicle is winterized and the heater should stay off. The ESP cannot warn
you when the panel link, the gas or the battery fails – do that in Home Assistant, e.g. a
notification when "Panel Connected" is off for 10 minutes or "Fault" is on.

### Gas bottles (Truma LevelControl)

If one or two Truma LevelControl sensors are registered at the iNet X panel (the level
shows on the panel), the panel passes their values on. The example YAML has two devices,
"Truma Gas Bottle 1" and "2", each with level (%), contents (kg), temperature and the
label the bottle has at the panel (e.g. "Links"). `instance: 1` / `instance: 2` picks the
first / second bottle by bus address, so no address has to be looked up. With one bottle
or none, the other entities simply stay "unknown".

Re-pairing a LevelControl at the panel can swap bottle 1 and 2; the "Label" entity shows
which is which. Tested by a user with two LevelControl sensors (Combi 6): level and
contents match the panel (e.g. 96 % = 10.6 kg on an 11 kg bottle). Reports with other
setups are welcome as an issue.

### Combi E: energy source (Diesel/Gas, Electric 900/1800 W)

Combi heaters with 230 V heating elements (E models) can switch between fuel, electric
and mix from Home Assistant. Uncomment the two selects marked *Combi E only* in
`truma-inetx.yaml`. The setting applies to heating **and** hot water, and the heater always
keeps at least one source on (turning the fuel off switches electric to 900 W). Tested with a
Combi D 4 E GEN2; for a gas Combi E use `GasLevel` instead of `DieselLevel` (feedback welcome).

### Panel timers

The timers you set up on the panel (slots 1–6) can be armed and disarmed from Home Assistant:
switches **"Timer 1" … "Timer 6"**, the schedule of each slot as **"Timer Schedule 1" … "6"**
(e.g. `Comfort: 07:00-07:30, daily`) and **"Active Timers"** (how many are armed). The
schedule itself can only be changed on the panel. The panel always reports all six slots, so
the switches and schedules are **disabled by default** – enable the slots you use under the
device in Home Assistant. Thanks to rpodgorny's hass-truma-inetx for documenting these
parameters.

### Fan level

"Fan Level (Ventilation)" only applies in ventilation mode (climate set to *Fan only*). While
heating, the heater sets the fan speed itself – use the heating mode (Comfort/Fast) instead.

Since 1.0.5 the ESP sends ventilation in the order a Combi needs (verified on a Combi 6 by
WomoNET/ha-truma-inetx): switching to *Fan only* sets the mode first and then switches air
circulation on; leaving it switches air circulation off first and then sets the new mode. A
fan level set in *Fan only* while air circulation is off switches it on first.

### Releasing the Bluetooth link (Truma app)

Since 1.0.7 the switch **"Bluetooth Link"** (`type: ble_link`) lets the Truma app connect
without removing the pairing:

- **Off:** the ESP disconnects cleanly from the panel and does not reconnect. The pairing is
  kept. The connection status shows "Released for the Truma app (… min left)".
- **On:** the ESP connects again as usual.
- It comes back **on by itself** after `release_timeout` (default 30 min, `0s` = never), so a
  forgotten switch does not leave the ESP disconnected for good. After a restart it is always on.
- While released, all panel entities keep their last value and commands are not possible.
  **Frost protection on the ESP is paused.**

A clean disconnect is not the same as an abrupt drop (power cut, radio timeout), which can leave
a dead link on some panels: the panel ends the link itself and lets the ESP back in.

**Optional: release while Home Assistant is offline** (`release_on_ha_offline: 10min`, off by
default). If Home Assistant has been unreachable that long, the ESP releases the link, and takes
it back as soon as Home Assistant returns. Mind: **frost protection on the ESP needs the link and
pauses meanwhile** – exactly when Home Assistant is down. Also set `api: reboot_timeout: 0s`,
otherwise ESPHome restarts the ESP after 15 minutes without Home Assistant (and it connects
again).

### Commands and confirmation

Since 1.0.5 every command is checked: the device must report the new value within 15 s. If the
panel acknowledges a command and silently discards it, the ESP restarts the session (log:
`acknowledged ... but never applied it`) – the only thing measured to make commands work
again. `verify_writes: false` turns this off (the log then only warns).

Choosing a hot water step while hot water is off switches hot water on first and sends the
step once the heater reports "on" or "ready" – a step sent earlier leaves a Combi stuck in
"ready".

When nothing is reported for 45 s (heater off, quiet bus), the ESP asks the panel a small
question (keep-alive). Its answer keeps a healthy but quiet connection from being dropped
after 90 s; a dead connection cannot answer and is still detected.

### Truma Aventa Compact Plus 2nd gen (air conditioner)

[`aventa-compact-plus-2.example.yaml`](aventa-compact-plus-2.example.yaml) is a
complete configuration for the Aventa Compact Plus 2nd gen at address `0x0801`: climate with
heat, cool, auto, fan and dry, fan level, ambient light (on/off and brightness), mains
connection and diagnostics. Heating through the Aventa needs v0.8.5 or newer. Contributed and
tested by a user (Aventa firmware 1.10.5, panel 3.5.38) – thanks!

### Custom actions in Home Assistant

```yaml
api:
  actions:
    - action: truma_write
      variables:
        topic: string
        param: string
        value: int
      then:
        - lambda: 'id(truma_hub).write_param(topic, param, value);'
```

---

## How it works internally

1. **Find:** the panel advertises the service UUID `fc310002-…`. Its address changes
   constantly and is checked against the IRK stored when pairing.
2. **Connect & encrypt:** encryption (bond) first, then notifications on CMD and DATA_R.
   Upstream showed that the other way round makes the panel abort.
3. **Session:**
   - registration (the panel assigns a bus address)
   - subscribe to topics
   - send identity and time
   - parameter request to every bus device (only panel and heater answer a broadcast)
   - trigger tank measurement
4. **Keep alive:** values arrive as push messages. Tanks are measured every minute.
5. **Watchdog:** if no data arrives for 90 s, the session is restarted over the existing
   radio link. The ESP never closes the radio link itself.

Transport: every message goes through `InitDataTransfer → Ready → Data → DataAck`.
If an ack is missing, the session is restarted. The ack carries no identifier, so matching
would no longer be reliable afterwards (measured upstream).

---

## Tests

```bash
cd tests
g++ -std=c++17 -I../components/truma_inetx test_core.cpp ../components/truma_inetx/truma_core.cpp -lcrypto -o test_core
./test_core        # -v for a verbose log
```

What the tests cover:
- CBOR (RFC 8949 test vectors)
- frame building (byte-identical to the Python reference)
- RPA resolution (test vector from the Bluetooth specification)
- a complete session against a simulated panel: fragmented replies at MTU 23, devices
  without ack, writes with echo, rejected writes, stall watchdog, stray Ready/Ack packets

---

## ESPHome 2026.12 / ESP-IDF 6

Since **ESPHome 2026.12**, ESP32 builds use **ESP-IDF 6.1** (Espressif's framework) instead of
5.5. What this means for this component:

- **Component v1.0.1 and older do not compile** with it:
  `fatal error: mbedtls/aes.h: No such file or directory`. ESP-IDF 6 ships a new crypto layer
  (mbedtls 4) without that header. **v1.0.2** brings its own small AES-128 (only needed to
  recognise changing Bluetooth addresses with `privacy: true`) and builds with both old and
  new ESPHome. Fix: change `@v1.0.x` to `@v1.0.3` (or newer) in your YAML.
- **Update Home Assistant first:** according to ESPHome, devices on 2026.12 need Home
  Assistant **2026.9 or newer**. With an older Home Assistant, all entities of the updated
  device are removed and created again, which breaks dashboards and automations.
- If you pinned an old framework version in your YAML (`esp32: framework: version: …`),
  remove the line or raise it.
- Other changes in ESP-IDF 6: Picolibc replaces Newlib as C library (meant to use less memory
  and stack), legacy drivers removed, compiler warnings are errors. The firmware is only a few
  KB larger than before. No functional change for this component; first results run stable.
  The diagnostic sensors "Heap Free" and "Heap Max Block" help to compare memory use.
- After switching versions, if the build still fetches an old state or fails oddly: in the
  ESPHome Builder use **⋮ → Clean Build Files** and compile again.

---

## Troubleshooting

- Log level `DEBUG` (or `logs: { truma_inetx: VERBOSE }`). The sensor "Connection Status"
  shows the current stage.
- "Last Disconnect" shows a radio timeout (0x08): the ESP32 shares one radio between WiFi
  and Bluetooth. **Check "WiFi Signal" first: it should be better than −70 dBm.** A tester
  had drops every 1–2 hours at −81 dBm (4G router plus WireGuard); with a strong signal the
  link then ran for days without a drop. Set a **fixed WiFi channel** on your router (automatic channel changes make
  the ESP rescan), or use an ESP32 board with Ethernet (e.g. WT32-ETH01, Olimex ESP32-POE)
  so Bluetooth has the radio to itself.
- Permanent status 0x3E / `connect failed` after a disconnect or after flashing:
  power-cycle the panel. Only if the status then says "Panel rejects this device", pair again
  (see "Re-pairing step by step").
- **Pairing window closed: "no Truma panel was heard at all"**, and the log never shows a line
  `Truma advertisement from …`: the ESP receives nothing from the panel.
  1. **Keep the ESP away from the WiFi router.** Its antennas transmit on 2.4 GHz, the same
     band as Bluetooth, and drown out the panel's weak signal. A WiFi signal of −50 to −70 dBm
     is ideal; −15 dBm means the ESP sits right next to the router.
  2. Nothing else may be connected to the panel: close the Truma app on all phones and remove
     any old hass-truma-inetx integration or BLE proxy.
  3. Put the panel into add-device mode, then press "Pair Panel" (120 s window).
  4. Check with a BLE scanner app (e.g. nRF Connect) that the panel advertises
     (`Truma iNetX-xxxxxx`). If the phone sees it but the ESP doesn't, even right next to the
     panel, **the board's Bluetooth is likely faulty – try another board.** A tester had exactly
     that: a new board of the same type paired immediately.
- `the panel assigned no address` right after a panel restart: normal, goes away after
  about 1–2 minutes.
- **All heater entities stay "unknown"** (room temperature, target temperature, hot water …),
  writes to the heater are not answered: the heater may not sit at bus address `0x0201`. This
  happens e.g. when an iNet X panel replaced an older CP plus on an existing heater (seen:
  `0x0203`). Since 1.0.4 the log warns about 20 s after connecting: `The heater answers at bus
  address 0x0203 …`. You can also press **"Dump All Parameters to Log"** and look for the
  device with `Identify.Type = 2`. Then set `heater_address: "0x0203"` under `substitutions:`
  at the top of the example YAML (older YAMLs: replace every `0x0201`).
- **All entities "unavailable" now and then, but the log keeps showing panel values:** that's
  the **WiFi/API connection to Home Assistant** dropping (log: `Home Assistant …: disconnected`),
  not Bluetooth. Improve the WiFi signal (better than −65 dBm).
- **WiFi quality varies a lot between ESP32 boards.** Several cheap boards are reported to
  have poor WiFi reception (badly tuned or damaged PCB antenna, clone modules). With a weak
  signal, use a board with an **external antenna** (ESP32-WROOM-32U plus a 2.4 GHz antenna).
- **"CRASH DETECTED ON PREVIOUS BOOT"** at the top of the log: please report it in the Issues
  with this block and keep the same firmware build, so the addresses can be decoded. Please also
  add the diagnostic values "Heap Free", "Heap Max Block", "Reset Reason" and "Uptime"
  (since 1.0.1 in the example YAML).

## Known limitations

- **Reconnecting after a drop:** with panel software 3.5.38 a drop can leave a dead link on the
  panel; with a fixed address (`privacy: false`) the ESP was then refused until the panel was
  power-cycled. Since 1.0.6 the likely cause (identity key handed over without privacy) is
  fixed – after pairing again. Long-term results are still being collected.
- **Single crash report** (`Abort`) from one tester, cause still under investigation.
- **Only the classic ESP32** is supported (not C3/S3/C6).
- **iNet X Panel 2** (hardware 1.4, software 3.6.18.1): first reports show connection problems
  (the panel stops answering while the session is set up). Under investigation; test option
  `max_mtu: 23` (since 1.0.7) sends smaller packets.
- Unofficial: Truma does not support this. Use at your own risk.

---

## License & thanks

- Protocol knowledge and measurements: [rpodgorny/hass-truma-inetx](https://github.com/rpodgorny/hass-truma-inetx) (GPL-3.0)
- Original reverse engineering: [daaaaan/truma-inetx-ble](https://github.com/daaaaan/truma-inetx-ble)
- Keep-alive, command check and Combi command sequences (1.0.5): [darenshaw/truma-inet-x-ha](https://github.com/darenshaw/truma-inet-x-ha) (GPL-3.0) and [WomoNET/ha-truma-inetx](https://github.com/WomoNET/ha-truma-inetx)

The C++ code is a reimplementation; no code was taken from the unlicensed upstream protocol
module. Because logic and measurements come from the GPL project, this project is released
under **GPL-3.0** as well.

"Truma" and "iNet X" are trademarks of Truma Gerätetechnik GmbH & Co. KG. This project is
not affiliated with Truma.
