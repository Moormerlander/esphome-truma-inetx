# Truma iNet X → ESPHome (direkte BLE-Verbindung)

🇬🇧 [English version](README.md) · 🇩🇪 Deutsch

ESPHome-Komponente für einen **klassischen ESP32**: Der ESP koppelt sich selbst
mit dem Truma iNet X Panel und hält die Bluetooth-Verbindung dauerhaft. Home Assistant
spricht nur noch per ESPHome-API über WLAN mit dem ESP.

Damit entfallen die HA-Integration `truma_inetx` und der Bluetooth-Proxy.

> **Status: 1.0.7 (Dezember 2026) – erste stabile Version.** Siehe [Bekannte Einschränkungen](#bekannte-einschränkungen).
> Getestet an einem iNet X Pro Panel (Software 3.4.27) mit Combi 6 und Schaudt EBL, von Testern
> auch mit Panel-Software 3.5.38, Combi D 4 GEN2, Combi 4 D E, Aventa compact, Aventa Compact Plus
> 2. Gen. und Nordelettronica NE315 Gen2. Mit einem
> **klassischen ESP32** (ESP32-D0WD) läuft die Verbindung stabil (Langzeittests über mehrere Wochen).
> Der ESP32-C3 wird nicht unterstützt, siehe [Hardware](#hardware).
>
> **Bitte berichte deine Erfahrungen** in den [Issues](https://github.com/Moormerlander/esphome-truma-inetx/issues):
> Panel-Typ und -Software, Heizung/Klimaanlage, ESP32-Board, wie lange die Verbindung hält
> (Sensor „Letzte Trennung“) und, falls etwas nicht klappt, das ESPHome-Log.

## Schnellstart

### Voraussetzungen
- Ein **klassischer ESP32**, z. B. „ESP32 DevKit“ oder „ESP32-WROOM-32“. **Kein** C3, S3 oder C6 (siehe [Hardware](#hardware)).
- Home Assistant mit dem **ESPHome-Add-on** (ESPHome Builder), ab Version 2026.11.
- **Ab ESPHome 2026.12:** Komponente **v1.0.2 oder neuer** verwenden (siehe
  [ESPHome 2026.12 / ESP-IDF 6](#esphome-202612--esp-idf-6)).
- Ein USB-Kabel und für das erste Flashen Chrome oder Edge.

### 1. Aufräumen
- War vorher die HA-Integration „Truma iNet X (BLE)“ im Einsatz: in HA **löschen**, sonst konkurrieren zwei Geräte um das Panel.
- Am Panel unter *Verbundene Smartphones* die alten Einträge löschen, vor allem den des früheren Bluetooth-Proxys. Das Panel speichert nur wenige Geräte.

### 2. Gerät im ESPHome Builder anlegen
1. **+ New Device** → Namen vergeben, z. B. `truma-inetx` → als Typ **ESP32** wählen.
2. Den Assistenten abschließen. Er erzeugt eine kleine Start-YAML mit einem **API-Schlüssel**: diesen kopieren.
3. Beim Gerät auf **Edit** klicken, den ganzen Inhalt durch [`truma-inetx.yaml`](truma-inetx.yaml) ersetzen und speichern.
4. **Sprache:** Ganz oben bei `packages: language:` steht `lang/de.yaml`. Für Englisch durch `lang/en.yaml` ersetzen. Die Sprachdatei stellt alle Entitätsnamen, die Gerätenamen und die Statustexte um.

### 3. Secrets eintragen
Im ESPHome Builder oben rechts **Secrets** öffnen und nach der Vorlage [`secrets.example.yaml`](secrets.example.yaml) ergänzen:

```yaml
wifi_ssid: "Mein-WLAN"
wifi_password: "…"
api_encryption_key: "…"     # der Schlüssel aus Schritt 2
ota_password: "…"           # frei wählbar
fallback_password: "…"      # frei wählbar, mindestens 8 Zeichen
```

### 4. Erstes Flashen per USB
1. Den ESP per USB an den Computer anschließen.
2. Beim Gerät **Install → Plug into this computer**. ESPHome lädt die Komponente dabei selbst von GitHub.
3. Ab jetzt laufen alle Updates per WLAN.

### 5. In Home Assistant hinzufügen
- HA meldet unter *Einstellungen → Geräte & Dienste* ein neu gefundenes ESPHome-Gerät: **Hinzufügen**, falls verlangt den API-Schlüssel eingeben.
- Danach gibt es den ESP selbst sowie die Geräte **Truma Heizung**, **Truma Bordnetz** und **Truma Panel**.

### 6. ESP platzieren
Möglichst nah am Panel (wenige Meter, Sichtlinie) und dauerhaft mit Strom versorgen (12 V → 5 V USB-Adapter).

### 7. Panel koppeln
1. Am Panel **„Neues Gerät hinzufügen“** starten.
2. Direkt danach in HA beim ESP **„Panel koppeln“** drücken.
3. Warten, bis der „Verbindungsstatus“ **„Verbunden“** zeigt. Einen Code braucht es nicht. „Etwas ist schiefgelaufen“ am Panel kann man ignorieren.
4. Kontrollieren: am Panel steht **genau ein** Eintrag des ESP mit Bluetooth-Symbol.

### Gut zu wissen
- **Nach einem Firmware-Update** verbindet sich der ESP meist von selbst wieder. Falls nicht: Panel kurz stromlos machen, nicht neu koppeln.
- **Neu koppeln** nur, wenn der Status „Panel lehnt den ESP ab“ zeigt, und vorher **alle** alten Einträge am Panel löschen.

---

## Wichtigste Erkenntnisse aus dem Praxistest

1. **Am Panel darf der ESP nur genau einmal in der Geräteliste stehen.** Das Panel legt
   bei jeder Kopplung einen *neuen* Eintrag an und ersetzt den alten nicht. Stehen zwei
   Einträge mit derselben MAC drin, verwirft das Bluetooth-Modul des Panels nach ein bis
   zwei Stunden die Kopplung („Panel rejects this device: pair again“).
   **Vor jedem Neu-Koppeln alle alten Einträge am Panel löschen.**
2. **Das Panel nimmt nach einer getrennten Verbindung keine neue an** – weder vom ESP noch
   von der Truma-App –, bis das Panel stromlos gemacht wurde (Bluetooth-Fehler `0x3e`).
   Deshalb trennt der ESP ab 0.5.0 eine laufende Verbindung **nie** selbst. Bei Problemen
   startet er nur die Truma-Sitzung über die bestehende Funkverbindung neu, auch beim
   Button „Neu verbinden“.
3. **Jedes Flashen trennt die Verbindung.** Seit 0.6.3 verbindet sich der ESP danach meist
   von selbst wieder. Falls nicht: Panel kurz stromlos machen. Die Kopplung übersteht das,
   neu koppeln ist nicht nötig.
4. Das Panel koppelt immer **ohne Code** („Just Works“). Das Bluetooth-Modul ist ein eigenes
   Gerät auf dem Truma-Bus (Adresse 0x0601, `BleDeviceManagement`).
5. Solange der ESP verbunden ist, zeigt das Panel „Zur Kopplung weiterer Geräte bitte andere
   iNet X Apps schliessen“. Es lässt nur eine App-Verbindung gleichzeitig zu.
6. Mehrere Geräte melden dieselben Werte (z. B. `AirHeating.Temp`). Ohne `address:` springt
   der Wert hin und her – Sensoren deshalb immer an ein Gerät binden (Heizung 0x0201,
   Panel 0x0101, Elektroblock 0x0405).

### Neu koppeln Schritt für Schritt

1. Panel stromlos machen und wieder einschalten (nur nötig, wenn vorher eine Verbindung
   bestand oder geflasht wurde).
2. Am Panel unter *Verbundene Smartphones* **alle** Einträge des ESP löschen.
3. In HA „Kopplung löschen“ drücken.
4. Am Panel „Neues Gerät hinzufügen“ starten, direkt danach in HA „Panel koppeln“.
5. Kontrollieren: am Panel steht **genau ein** Eintrag mit Bluetooth-Symbol.

### Diagnose-Sensoren

- „Letzte Trennung“: Zeitpunkt, Grund (HCI-Code) und Dauer der letzten Verbindung
- „BLE freie Plätze“, „BLE-Modul Zustand“: Zustand des Bluetooth-Moduls im Panel
- „Firmware-Version“: Version dieser Komponente
- „Funkverbindung“: tatsächlich verwendetes Verbindungsintervall und Funk-Timeout
- „Freier Speicher“, „Größter Speicherblock“: freier Arbeitsspeicher und größter freier Block
  (seit 1.0.1). Sinken die Werte über Stunden stetig, deutet das auf ein Speicherleck hin; ein
  sehr kleiner größter Block macht Abstürze wahrscheinlich.
- „Grund letzter Neustart“, „Laufzeit“: warum und wann der ESP zuletzt neu gestartet ist (seit 1.0.1)

---

## Warum das stabiler sein sollte

Die HA-Integration funktioniert, aber die Verbindung führt über viele Ebenen, die sie
selbst nicht kontrolliert. Ihre eigene Doku beschreibt die Ursachen:

| Problem mit HA + Proxy | Mit dem dedizierten ESP |
|---|---|
| HA wählt **bei jedem Verbindungsaufbau neu**, ob es über den Proxy oder den lokalen Adapter geht. Die Kopplung (Bond) existiert aber nur auf *einem* davon. | Es gibt genau einen Central, und der hat den Bond. |
| Das Panel nutzt eine **ständig wechselnde Bluetooth-Adresse (RPA)**. Ob der Host die auflösen kann, hängt von Kernel und BlueZ ab (Regression ab Linux 6.19). | Der ESP speichert beim Koppeln den Identitätsschlüssel (IRK) des Panels und löst die Adresse selbst auf (AES, wie in der BT-Spezifikation). |
| Der Proxy teilt seine Verbindungs-Slots mit anderen BLE-Geräten (Batterie-BMS, Sensoren …). | Der ESP macht nichts anderes. |
| BlueZ-Schreibzugriffe ohne Timeout, hängende Disconnects, Reload-Probleme in HA. | Jede Stufe hat ihr eigenes Timeout, und der ESP verbindet sich selbstständig neu. |
| Stromsparen/Neustarts des HA-Hosts unterbrechen die Verbindung. | Der ESP hält die Verbindung auch, wenn HA neu startet. Die Werte sind sofort wieder da. |

Was bleibt, sind Eigenheiten des **Panels selbst**:
- Nach einer getrennten Verbindung nimmt das Panel keine neue an, bis es stromlos gemacht
  wurde (siehe „Wichtigste Erkenntnisse“).
- Nach einem Neustart ist der interne Bus ca. 90 s „taub“. Der ESP wiederholt automatisch.

---

## Hardware

- **Klassischer ESP32** (ESP32-WROOM / „ESP32 DevKit“, `board: esp32dev`)
  Getestete Boards: ESP32 DevKit (ESP32-D0WD), ESP32-WROOM-32U mit externer Antenne,
  AZ-Delivery D1 Mini ESP32 (ESP32-WROOM-32). Einzelne Boards können defektes Bluetooth
  haben – siehe „Bei Problemen“.

> **Wichtig:** Mit dem **ESP32-C3** (und vermutlich S3/C6) klappen Koppeln und Datenverbindung,
> aber **keine Wiederverbindung** nach einem Abbruch. Der Bluetooth-Stack dieser Chips sucht
> gekoppelte Geräte über die Adressauflösung im Funkchip, und das findet das Panel nicht
> (gemessen am 14.11.2026). Der klassische ESP32 löst die Adresse in Software auf, genau wie
> der ESPHome-Bluetooth-Proxy, mit dem die Wiederverbindung laut Original-Projekt funktioniert.
- USB-Stromversorgung aus dem Bordnetz (12 V → 5 V USB-Adapter)
- **Platzierung:** möglichst nah am Panel (wenige Meter, Sichtlinie). Entfernung zeigt sich
  als Verbindungsabbrüche.


---

## Koppeln im Detail

1. Panel im **normalen Bildschirm** lassen.
2. In Home Assistant den Button **„Panel koppeln“** drücken. Der ESP ist jetzt 120 s im
   Kopplungsmodus (siehe Sensor „Verbindungsstatus“).
3. **Jetzt** das Panel in den **Gerät-hinzufügen-Modus** setzen (Truma-App oder Panel-Menü).
4. Warten. Im Log erscheint `Paired with the Truma panel`, danach `Connected`.

Hinweise:
- Das Panel zeigt am Ende evtl. **„Etwas ist schiefgelaufen“**. Das bezieht sich nur auf
  den App-Handshake von Truma und kann ignoriert werden. Maßgeblich sind ein grüner Balken
  über dem Bluetooth-Symbol am Panel und der Sensor „Panel verbunden“.
- **Auf dem Campingplatz:** Im Kopplungsmodus verbindet sich der ESP nur mit einem Panel,
  das *ohne Namen* wirbt. Das tut nur ein Panel im Gerät-hinzufügen-Modus. Fremde Panels
  im Normalbetrieb senden ihren Namen und werden übersprungen. Ein Panel, das die
  Kopplung verweigert, wird für den Rest des Kopplungsfensters ignoriert.
- Nach dem Koppeln verbindet sich der ESP **nur noch mit diesem einen Panel**
  (Adressauflösung über den gespeicherten IRK).
- Status **„Panel rejects this device: pair again“**: Das Panel hat den ESP vergessen.
  Geräteliste am Panel leeren und neu koppeln.

---

## Konfiguration

```yaml
truma_inetx:
  id: truma_hub
  time_id: ha_time          # optional: Uhrzeit fürs Panel
  user_name: "Home Assistant"
  pairing_timeout: 120s
  log_parameters: false     # true = jede Wertänderung ins Log
  language: de              # en | de: Sprache von Status, „Letzte Trennung“ und Zeitschaltuhren
  supervision_timeout: 20s  # so lange überlebt die Verbindung ohne Lebenszeichen vom Panel (2–32 s)
  time_sync: true           # Panel-Uhr nach dem Verbinden und täglich aus time_id stellen
  verify_writes: true       # Sitzung neu starten, wenn das Panel einen Befehl annimmt, aber nie ausführt
  privacy: true             # wechselnde Bluetooth-Adressen (empfohlen für neue Installationen, siehe unten)
  startup_delay: 90s        # nach dem Start so lange mit dem Verbinden warten (Standard: 90 s)
  disconnect_on_shutdown: false  # Testschalter: vor einem geplanten Neustart sauber trennen
```

**Nach einem Neustart wartet der ESP, bevor er sich verbindet** (`startup_delay`, seit 1.0.0
standardmäßig **90 s**; vorher 28 s, das war für mehrere Panels mit Software 3.5.38 zu kurz). So lange hält das Panel noch die
Verbindung von vor dem Neustart, und ein Verbindungsversuch wird abgelehnt (Log: `status=133`
oder `0x3e`) – mit Panel-Software 3.5.38 lehnte das Panel danach jeden Versuch ab, bis es
stromlos war. Von einem Tester bestätigt: Mit der Wartezeit verbindet sich der ESP nach einem
OTA-Update von selbst wieder. `startup_delay: 0s` schaltet das ab.
`disconnect_on_shutdown: true` (trennt vor einem Neustart sauber) bleibt als Testschalter;
gebraucht wurde er bisher nicht.

**`privacy: true` – empfohlen für neue Installationen.** Der ESP nutzt dann wechselnde
(auflösbare) Bluetooth-Adressen, wie ein Handy. Hintergrund: Nach einem Abbruch halten manche
Panels (Software 3.5.38) eine tote „Geister“-Verbindung zum ESP fest und zeigen ihn doppelt in
der Geräteliste. Mit fester Adresse lehnt das Panel den ESP dann ab, bis es stromlos war. Mit
Privacy kommt der ESP von selbst wieder hinein, und der Geister-Eintrag verschwindet später.
Die Beispiel-YAML hat seit 1.0.0 `privacy: true`.

> **Bestehende Installation aktualisieren:** Privacy wirkt nur nach **neuem Koppeln**. Entweder
> `privacy: false` lassen (dann ändert sich nichts), oder `privacy: true` setzen, flashen,
> **„Kopplung entfernen“** drücken, den ESP in der Geräteliste des Panels löschen und **neu
> koppeln**. Wer die neue Beispiel-YAML ohne neues Koppeln über eine alte Installation kopiert,
> bekommt keine Verbindung.

**`privacy: false` und der Identitätsschlüssel (seit 1.0.6).** Bis 1.0.5 hat der ESP dem Panel
beim Koppeln seinen Bluetooth-Identitätsschlüssel (IRK) mitgegeben, auch mit `privacy: false`.
Nach den Bluetooth-Regeln muss sich ein Gerät, das das getan hat, mit einer wechselnden privaten
Adresse melden; kommt es mit seiner festen Adresse, darf der Bluetooth-Chip des Panels die
Anfrage stillschweigend ignorieren. Das passt zu den Verbindungsfehlern (`0x3E`), die nur ein
stromloses Panel behoben hat. Seit 1.0.6 gibt der ESP den Schlüssel nur noch bei
`privacy: true` mit. Gefunden von einem Tester per Bluetooth-Mitschnitt der Truma-App; mit der
Änderung verbindet er sich zuverlässig neu, ohne das Panel stromlos zu machen.

> **Wirkt nur beim Koppeln.** Läuft dein ESP stabil: nichts tun. Kennst du die Hänger mit
> `privacy: false`: auf 1.0.6 aktualisieren, **„Kopplung entfernen“** drücken, den ESP in der
> Geräteliste des Panels löschen und **neu koppeln**. Ein OTA-Update behält die Kopplung; das
> Flashen mit dem ESPHome-Web-Flasher löscht sie (dann neu koppeln).

**Elektroblock NE315 Gen2** (Nordelettronica, Adresse 0x0405) meldet zusätzlich Ladezustand
(`L1Bat.SoC`, %), Strom (`L1Bat.Current`, 0,01 A, + = Laden) und Nennkapazität
(`L1Bat.NomCapacity`, Ah) der Aufbaubatterie sowie D+ (`PowerSupply.DPlus`). Die
Beispiel-YAML enthält diese Werte; bei anderen Geräten bleiben sie „Unbekannt“.

> **Batteriestrom hängt vom Elektroblock ab:** Der NE315 Gen2 meldet den Strom in 0,01 A, der
> **NE364 in mA**. Die Beispiel-YAML rechnet mit `multiply: 0.01`. Zeigt „Aufbaubatterie Strom“
> das 10-Fache des Panel-Werts (z. B. −11,7 A statt −1,2 A), beim Filter dieses Sensors
> `multiply: 0.001` eintragen.

Der Bus hinter dem Panel ist generisch. Jeder Wert ist `topic` + `param` und kommt von einem
Gerät mit Busadresse (Panel 0x0101, Heizung 0x0201, Elektroblock 0x04xx, Gasflaschen 0x06xx …).
Ohne `address:` wird das Gerät genommen, das den Wert zuletzt gemeldet hat. Mit
`address: 0x0603` legst du es fest, z. B. bei zwei Gasflaschen.

**Welche Werte gibt es bei mir?** Button „Alle Parameter ins Log“ drücken. Dann steht
jeder Parameter jedes Geräts mit aktuellem Wert im Log. Alternativ `log_parameters: true`.

| Plattform | Optionen |
|---|---|
| `sensor` | `topic`, `param`, `address`. Zahlenwert roh, skalieren mit `filters: - multiply: 0.1`. Listen liefern ihre Länge. |
| `binary_sensor` | `topic`/`param`/`address` und optional `on_values: [1]` (Standard: alles ≠ 0), **oder** `type: connected \| paired \| pairing_mode` |
| `text_sensor` | `topic`/`param`/`address` mit optional `format: timer` (Zeitschaltuhr lesbar) **oder** `format: firmware` + `address` (Firmware-Version eines Geräts), **oder** `type: status \| version \| last_disconnect \| link_params` |
| `number` | `topic`, `param`, `address`, `min_value`, `max_value`, `step`, `scale` (Anzeige = Wert × scale; Temperaturen: `0.1`) |
| `select` | `topic`, `param`, `address`, `options: {0: "Eco", 1: "Comfort"}` |
| `switch` | `topic`, `param`, `address`, `on_value` (1), `off_value` (0) |
| `button` | `type: pair \| unpair \| reconnect \| dump \| log_raw \| measure \| sync_time \| write` (bei `write`: `topic`, `param`, `value`, `address`; `log_raw` schreibt 2 min lang jede Meldung komplett ins Log) |
| `climate` | `supported_modes: [HEAT, FAN_ONLY, COOL, AUTO, DRY]`, `appliance_address: 0x0201` (Heizung, deren Werte angezeigt werden) |

Die Thermostat-Entität funktioniert so:
- Der Modus ist `RoomClimate.Mode` am Panel.
- Die Solltemperatur liegt je nach Modus in `AirHeating.TgtTemp`, `AirCooling.TgtTemp`
  (Klimaanlage) oder `RoomClimate.TgtTemp` (Auto).
- Die Isttemperatur ist `AirHeating.Temp`.

Schreibzugriffe gehen an das Gerät, das den Wert meldet. Nur `RoomClimate` geht ans Panel.

### Frostschutz

Der ESP passt selbst auf Frost auf – auch wenn Home Assistant oder das WLAN ausfällt (er braucht
nur die Verbindung zum Panel). Ist **„Frostschutz“** an, die Heizung aus und die Raumtemperatur
10 Minuten lang unter der **„Frostschutz-Schwelle“** (Standard 5 °C), stellt er die Heizung auf
**Heizen 5 °C** (der niedrigste Sollwert des Panels) und vermerkt das im **„Frostschutz Status“**.
Eine von Hand eingestellte Heizung wird nie verändert. In der Beispiel-YAML standardmäßig aus.

**„Frostschutz Auto-Aus“** (standardmäßig aus, wirkt nur zusammen mit „Frostschutz“): Steht die
Heizung auf **Heizen mit 5 °C**, schaltet der ESP sie wieder aus, sobald es innen 5 °C hat – egal
wer sie so eingestellt hat, auch nach einem Neustart. 5 °C gilt als Frostschutzbetrieb; ein
höherer Sollwert ist echtes Heizen und bleibt unangetastet. Das spart Gas, weil der Innenraum im
Mittel kälter bleibt – dafür springt die Heizung in kalten Nächten öfter an und aus. Der Status
zeigt dann z. B. `Fertig 03:40 · 5.0 °C`.

Beim Einwintern, wenn die Heizung aus bleiben soll, ausschalten. Warnen, wenn die Verbindung zum
Panel, das Gas oder die Batterie ausfällt, kann der ESP nicht – das gehört in Home Assistant,
z. B. eine Benachrichtigung, wenn „Panel verbunden“ 10 Minuten aus ist oder „Störung“ an.

### Gasflaschen (Truma LevelControl)

Sind eine oder zwei Truma LevelControl am iNet X Panel angemeldet (der Füllstand
erscheint im Panel), reicht das Panel die Werte weiter. Die Beispiel-YAML hat zwei
Geräte, „Truma Gasflasche 1“ und „2“, jeweils mit Füllstand (%), Inhalt (kg), Temperatur
und der Bezeichnung der Flasche am Panel (z. B. „Links“). `instance: 1` / `instance: 2`
wählt die erste bzw. zweite Flasche nach Busadresse, eine Adresse muss also niemand
heraussuchen. Mit nur einer oder keiner Flasche bleiben die übrigen Entitäten einfach
„Unbekannt“.

Wird eine LevelControl am Panel neu angemeldet, können Flasche 1 und 2 die Plätze
tauschen; die Entität „Bezeichnung“ zeigt, welche welche ist. Von einem Nutzer mit zwei
LevelControl (Combi 6) getestet: Füllstand und Inhalt stimmen mit dem Panel überein
(z. B. 96 % = 10,6 kg bei einer 11-kg-Flasche). Rückmeldungen mit anderen Ausstattungen
gern als Issue.

### Combi E: Energiequelle (Diesel/Gas, Elektro 900/1800 W)

Combi-Heizungen mit 230-V-Heizstäben (E-Modelle) können aus Home Assistant zwischen Brennstoff,
Elektro und Mix umschalten. Dazu in `truma-inetx.yaml` die beiden mit *Combi E only* markierten
Auswahlen einkommentieren. Die Einstellung gilt für Heizung **und** Warmwasser, und die Heizung
lässt immer mindestens eine Quelle an (Brennstoff aus → Elektro 900 W). Getestet mit einer
Combi D 4 E GEN2; bei einer Gas-Combi E `GasLevel` statt `DieselLevel` verwenden (Rückmeldung
willkommen).

### Panel-Timer

Die am Panel eingerichteten Timer (Plätze 1–6) lassen sich aus Home Assistant scharf und unscharf
schalten: Schalter **„Timer 1“ … „Timer 6“**, der Zeitplan jedes Platzes als **„Timer-Zeitplan
1“ … „6“** (z. B. `Comfort: 07:00-07:30, taeglich`) und **„Aktive Timer“** (Anzahl scharf
geschalteter). Den Zeitplan selbst kann man nur am Panel ändern. Das Panel meldet immer alle
sechs Plätze, deshalb sind Schalter und Zeitpläne **standardmäßig deaktiviert** – die genutzten
Plätze in Home Assistant beim Gerät aktivieren. Danke an rpodgornys hass-truma-inetx für die
Dokumentation dieser Parameter.

### Lüfterstufe

„Lüfterstufe (Lüften)“ wirkt nur im Modus Lüften (Klima auf *Nur Lüften*). Beim Heizen regelt die
Heizung das Gebläse selbst – dafür den Heizmodus (Komfort/Schnell) verwenden.

Seit 1.0.5 schickt der ESP das Lüften in der Reihenfolge, die eine Combi braucht (an einer
Combi 6 geprüft von WomoNET/ha-truma-inetx): Beim Wechsel auf *Nur Lüften* erst den Modus, dann
die Luftumwälzung einschalten; beim Verlassen erst die Luftumwälzung ausschalten, dann den neuen
Modus setzen. Wird in *Nur Lüften* eine Lüfterstufe gewählt, während die Luftumwälzung aus ist,
schaltet der ESP sie vorher ein.

### Bluetooth-Verbindung freigeben (Truma-App)

Seit 1.0.7 gibt der Schalter **„Bluetooth-Verbindung“** (`type: ble_link`) die Verbindung für
die Truma-App frei, ohne die Kopplung zu löschen:

- **Aus:** Der ESP meldet sich sauber vom Panel ab und verbindet sich nicht neu. Die Kopplung
  bleibt erhalten. Der Verbindungsstatus zeigt „Freigegeben für die Truma-App (noch … min)“.
- **An:** Der ESP verbindet sich wieder wie gewohnt.
- Nach `release_timeout` (Standard 30 min, `0s` = nie) schaltet er sich **von selbst wieder ein**,
  damit ein vergessener Schalter den ESP nicht dauerhaft trennt. Nach einem Neustart ist er immer an.
- Solange freigegeben, behalten alle Panel-Entitäten ihren letzten Wert, Befehle sind nicht
  möglich. **Der Frostschutz auf dem ESP pausiert.**

Eine saubere Abmeldung ist etwas anderes als ein plötzlicher Abbruch (Stromausfall, Funkabriss),
der bei manchen Panels eine tote Verbindung hinterlässt: Das Panel beendet die Verbindung selbst
und lässt den ESP später wieder herein.

**Optional: Freigabe, solange Home Assistant offline ist** (`release_on_ha_offline: 10min`,
standardmäßig aus). Ist Home Assistant so lange nicht erreichbar, gibt der ESP die Verbindung
frei und holt sie sich zurück, sobald Home Assistant wieder da ist. Achtung: **Der Frostschutz
auf dem ESP braucht die Verbindung und pausiert in dieser Zeit** – also genau dann, wenn Home
Assistant ausfällt. Außerdem `api: reboot_timeout: 0s` setzen, sonst startet ESPHome den ESP
nach 15 Minuten ohne Home Assistant neu (und er verbindet sich wieder).

### Befehle und Bestätigung

Seit 1.0.5 wird jeder Befehl geprüft: Das Gerät muss den neuen Wert innerhalb von 15 s melden.
Nimmt das Panel einen Befehl an und verwirft ihn stillschweigend, startet der ESP die Sitzung
neu (Log: `acknowledged ... but never applied it`) – nur das hat nachweislich geholfen, damit
Befehle wieder ankommen. `verify_writes: false` schaltet das ab (dann nur eine Warnung im Log).

Wird eine Warmwasserstufe gewählt, während das Warmwasser aus ist, schaltet der ESP zuerst das
Warmwasser ein und schickt die Stufe erst, wenn die Heizung „ein“ oder „bereit“ meldet – eine
früher geschickte Stufe lässt eine Combi in „bereit“ hängen.

Kommt 45 s lang keine Meldung (Heizung aus, ruhiger Bus), stellt der ESP dem Panel eine kleine
Anfrage (Keep-Alive). Die Antwort verhindert, dass eine gesunde, aber ruhige Verbindung nach
90 s getrennt wird; eine tote Verbindung kann nicht antworten und wird weiterhin erkannt.

### Truma Aventa Compact Plus 2. Generation (Klimaanlage)

[`aventa-compact-plus-2.example.yaml`](aventa-compact-plus-2.example.yaml) ist eine
komplette Konfiguration für das Aventa Compact Plus 2. Gen. unter Adresse `0x0801`: Klima mit
Heizen, Kühlen, Automatik, Lüften und Entfeuchten, Lüfterstufe, Ambientebeleuchtung (Ein/Aus und
Helligkeit), Netzanschluss und Diagnose. Heizen über das Aventa braucht v0.8.5 oder neuer.
Beigesteuert und getestet von einem Nutzer (Aventa-Firmware 1.10.5, Panel 3.5.38) – danke!

### Eigene Aktionen in Home Assistant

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

## Wie es intern funktioniert

1. **Finden:** Das Panel wirbt mit der Service-UUID `fc310002-…`. Seine Adresse wechselt
   ständig. Sie wird gegen den beim Koppeln gespeicherten IRK geprüft.
2. **Verbinden & verschlüsseln:** Erst Verschlüsselung (Bond), dann Notifications
   auf CMD und DATA_R. Upstream hat gezeigt: andersherum bricht das Panel ab.
3. **Session:**
   - Registrierung (Panel vergibt eine Busadresse)
   - Topics abonnieren
   - Identität und Uhrzeit senden
   - Parameter-Abfrage an jedes Busgerät (nur Panel und Heizung antworten auf Broadcast)
   - Tankmessung anstoßen
4. **Halten:** Werte kommen als Push. Tanks werden jede Minute neu gemessen.
5. **Überwachung:** Kommen 90 s lang keine Daten, wird die Sitzung über die bestehende
   Funkverbindung neu gestartet. Die Funkverbindung selbst trennt der ESP nie.

Transport: Jede Nachricht läuft über `InitDataTransfer → Ready → Daten → DataAck`.
Bleibt ein Ack aus, wird die Sitzung neu gestartet. Das Ack trägt keine Kennung,
deshalb wäre die Zuordnung danach nicht mehr sicher (upstream gemessen).

---

## Tests

```bash
cd tests
g++ -std=c++17 -I../components/truma_inetx test_core.cpp ../components/truma_inetx/truma_core.cpp -lcrypto -o test_core
./test_core        # -v für ausführliches Log
```

Was die Tests abdecken:
- CBOR (RFC-8949-Testvektoren)
- Frame-Aufbau (byte-identisch zur Python-Referenz)
- RPA-Auflösung (Testvektor aus der Bluetooth-Spezifikation)
- eine komplette Session gegen ein simuliertes Panel: fragmentierte Antworten bei MTU 23,
  Geräte ohne Ack, Schreiben mit Echo, abgelehnte Writes, Stall-Watchdog, verirrte
  Ready/Ack-Pakete

---

## ESPHome 2026.12 / ESP-IDF 6

Seit **ESPHome 2026.12** werden ESP32-Firmwares mit **ESP-IDF 6.1** (dem Grundgerüst von
Espressif) statt 5.5 gebaut. Was das für diese Komponente bedeutet:

- **Komponente v1.0.1 und älter lassen sich damit nicht kompilieren:**
  `fatal error: mbedtls/aes.h: No such file or directory`. ESP-IDF 6 bringt eine neue
  Krypto-Schicht (mbedtls 4) ohne diese Datei mit. **v1.0.2** hat ein eigenes kleines AES-128
  (nur nötig, um wechselnde Bluetooth-Adressen bei `privacy: true` zu erkennen) und läuft mit
  altem und neuem ESPHome. Lösung: in der YAML `@v1.0.x` auf `@v1.0.3` (oder neuer) ändern.
- **Zuerst Home Assistant aktualisieren:** Laut ESPHome brauchen Geräte mit 2026.12 Home
  Assistant **2026.9 oder neuer**. Mit einem älteren Home Assistant werden alle Entitäten des
  aktualisierten Geräts entfernt und neu angelegt – Dashboards und Automationen gehen dann kaputt.
- Wer in der YAML eine alte Framework-Version fest eingetragen hat (`esp32: framework: version: …`),
  entfernt die Zeile oder hebt sie an.
- Weitere Änderungen in ESP-IDF 6: Picolibc ersetzt Newlib als C-Bibliothek (soll weniger
  Speicher und Stack brauchen), alte Treiber entfernt, Compiler-Warnungen gelten als Fehler. Die
  Firmware ist nur wenige KB größer als vorher. Für diese Komponente keine Funktionsänderung;
  erste Ergebnisse laufen stabil. Die Diagnose-Sensoren „Freier Speicher“ und „Größter
  Speicherblock“ helfen beim Vergleich des Speicherverbrauchs.
- Holt der Build nach einem Versionswechsel noch einen alten Stand oder scheitert merkwürdig:
  im ESPHome Builder **⋮ → Clean Build Files** und neu kompilieren.

---

## Bei Problemen

- Log-Level `DEBUG` (oder `logs: { truma_inetx: VERBOSE }`). Der Sensor „Verbindungsstatus“
  zeigt die aktuelle Stufe.
- „Letzte Trennung“ zeigt einen Funk-Timeout (0x08): Der ESP32 teilt sich ein Funkteil
  zwischen WLAN und Bluetooth. **Zuerst „WLAN-Signal“ prüfen: besser als −70 dBm.** Ein Tester
  hatte bei −81 dBm (4G-Router plus WireGuard) alle 1–2 Stunden einen Abbruch; mit starkem
  Signal lief die Verbindung danach tagelang ohne Abbruch. Im Router einen **festen WLAN-Kanal** einstellen (automatische
  Kanalwechsel lassen den ESP neu suchen) oder ein ESP32-Board mit LAN verwenden
  (z. B. WT32-ETH01, Olimex ESP32-POE), dann hat Bluetooth das Funkteil für sich allein.
- Dauerhaft Status 0x3E / `connect failed` nach einer Trennung oder nach dem Flashen:
  Panel stromlos machen. Nur wenn der Status danach „Panel lehnt den ESP ab“ zeigt, neu koppeln
  (siehe „Neu koppeln Schritt für Schritt“).
- **Kopplungsfenster schließt mit „no Truma panel was heard at all“**, und im Log steht nie
  eine Zeile `Truma advertisement from …`: Der ESP empfängt vom Panel gar nichts.
  1. **ESP nicht neben den WLAN-Router legen.** Dessen Antennen senden auf 2,4 GHz, derselben
     Frequenz wie Bluetooth, und übertönen das schwache Panel-Signal. Ein WLAN-Signal von
     −50 bis −70 dBm ist ideal; −15 dBm heißt, der ESP liegt direkt am Router.
  2. Nichts anderes darf mit dem Panel verbunden sein: Truma-App auf allen Handys schließen,
     alte hass-truma-inetx-Integration oder BLE-Proxy entfernen.
  3. Panel in den Modus „Gerät hinzufügen“ bringen, dann „Panel koppeln“ drücken (120 s).
  4. Mit einer BLE-Scanner-App (z. B. nRF Connect) prüfen, ob das Panel sendet
     (`Truma iNetX-xxxxxx`). Sieht das Handy es, der ESP aber selbst direkt am Panel nicht,
     **ist sehr wahrscheinlich das Bluetooth des Boards defekt – anderes Board versuchen.**
     Genau das hatte ein Tester: Ein neues Board gleichen Typs koppelte sofort.
- `the panel assigned no address` direkt nach Panel-Neustart: normal, verschwindet nach ca. 1–2 Minuten.
- **Alle Heizungs-Entitäten bleiben „unbekannt“** (Raumtemperatur, Solltemperatur, Warmwasser …),
  Schreibbefehle an die Heizung werden nicht beantwortet: Die Heizung sitzt vermutlich nicht auf
  Busadresse `0x0201`. Das kommt z. B. vor, wenn ein iNet-X-Panel ein älteres CP plus an einer
  vorhandenen Heizung ersetzt hat (gesehen: `0x0203`). Seit 1.0.4 warnt das Log ca. 20 s nach dem
  Verbinden: `The heater answers at bus address 0x0203 …`. Alternativ **„Alle Parameter ins
  Log“** drücken und das Gerät mit `Identify.Type = 2` suchen. Dann oben in der Beispiel-YAML
  unter `substitutions:` `heater_address: "0x0203"` eintragen (ältere YAMLs: jedes `0x0201`
  ersetzen).
- **Alle Entitäten zeitweise „nicht verfügbar“, im Log kommen aber weiter Werte vom Panel:**
  Dann bricht die **WLAN-/API-Verbindung zu Home Assistant** ab (Log: `Home Assistant …:
  disconnected`), nicht Bluetooth. WLAN-Signal verbessern (besser als −65 dBm).
- **Die WLAN-Qualität von ESP32-Boards schwankt stark.** Bei mehreren billigen Boards wird
  schlechter WLAN-Empfang berichtet (schlecht abgestimmte oder beschädigte Platinenantenne,
  Nachbau-Module). Bei schwachem Signal ein Board mit **externer Antenne** verwenden
  (ESP32-WROOM-32U plus 2,4-GHz-Antenne).
- **„CRASH DETECTED ON PREVIOUS BOOT“** oben im Log: bitte mit diesem Block als Issue melden
  und denselben Firmware-Stand behalten, damit sich die Adressen auswerten lassen. Bitte auch
  die Diagnosewerte „Freier Speicher“, „Größter Speicherblock“, „Grund letzter Neustart“ und
  „Laufzeit“ mitschicken (seit 1.0.1 in der Beispiel-YAML).

## Bekannte Einschränkungen

- **Wiederverbinden nach einem Abbruch:** Mit Panel-Software 3.5.38 kann ein Abbruch eine tote
  Verbindung im Panel hinterlassen; mit fester Adresse (`privacy: false`) wurde der ESP dann
  abgelehnt, bis das Panel stromlos war. Seit 1.0.6 ist die wahrscheinliche Ursache
  (Identitätsschlüssel ohne Privacy mitgegeben) behoben – nach neuem Koppeln.
  Langzeitergebnisse werden noch gesammelt.
- **Ein einzelner Absturzbericht** (`Abort`) von einem Tester, Ursache wird noch untersucht.
- **Nur der klassische ESP32** wird unterstützt (nicht C3/S3/C6).
- **iNet X Panel 2** (Hardware 1.4, Software 3.6.18.1): Erste Meldungen zeigen
  Verbindungsprobleme (das Panel antwortet beim Sitzungsaufbau nicht mehr). Wird untersucht;
  die Testoption `max_mtu: 23` (seit 1.0.7) sendet kleinere Pakete.
- Inoffiziell: Truma unterstützt das nicht. Nutzung auf eigene Gefahr.

---

## Lizenz & Dank

- Protokollwissen und Messungen: [rpodgorny/hass-truma-inetx](https://github.com/rpodgorny/hass-truma-inetx) (GPL-3.0)
- Ursprüngliches Reverse Engineering: [daaaaan/truma-inetx-ble](https://github.com/daaaaan/truma-inetx-ble)
- Keep-Alive, Befehlsprüfung und Combi-Befehlsfolgen (1.0.5): [darenshaw/truma-inet-x-ha](https://github.com/darenshaw/truma-inet-x-ha) (GPL-3.0) und [WomoNET/ha-truma-inetx](https://github.com/WomoNET/ha-truma-inetx)

Der C++-Code ist eine Neuimplementierung, es wurde kein Code aus dem unlizenzierten
Upstream-Protokollmodul übernommen. Weil Logik und Messwissen aus dem GPL-Projekt stammen,
sollte dieses Projekt ebenfalls unter **GPL-3.0** veröffentlicht werden.

„Truma“ und „iNet X“ sind Marken der Truma Gerätetechnik GmbH & Co. KG. Dieses Projekt ist
nicht mit Truma verbunden.
