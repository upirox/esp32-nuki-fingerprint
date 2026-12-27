# Custom PCB (sub-project)

A single carrier board that replaces the parts the indoor box is built from today: the ESP32-WROOM-32U DevKit, its screw-terminal adapter, the 230 V power supply PCB, the battery-voltage divider board, the Wago-style wiring and the loose JST pigtails. The **Adafruit PowerBoost 1000C stays a separate board**, plugged into a header on the carrier.

**Status: specification, decisions closed.** Nothing has been drawn in KiCad yet. Schematic and layout come next.

**Goal for the firmware:** the board keeps **the GPIO assignment of the current build**, so `nuki_fingerprint.yaml` runs on it unchanged. At most `esp32: flash_size` changes, if the module has more flash.

## Block diagram

```mermaid
flowchart LR
    subgraph HV["230 V zone (isolation slot)"]
        AC["L / N terminal"] --> F1["Fuses T500mA on L and N + MOV"] --> PSU["IRM-10-5 (5 V 2 A)"]
    end
    PSU -- "5V_PSU" --> SENSE["Mains sense divider -> GPIO36"]
    PSU -- "5V_PSU -> USB pad" --> PB["PowerBoost 1000C (on header)"]
    BAT["18650 pack terminal"] -- "BAT" --> PB
    BAT --> VBAT["BAT divider -> GPIO39"]
    PB -- "5V out" --> SYS["5V_SYS"]
    USB["USB-C"] -- "VBUS via Schottky" --> SYS
    USB --> UART["USB-UART + auto-program"] --> ESP["ESP32-WROOM-32UE (U.FL)"]
    SYS --> BUCK["3.3 V buck 2 A"] --> V33["3V3 (ESP)"]
    V33 --> LIM["Current-limited switch"] --> PLATE["Plate connectors P1 / P2 (alarm cables, ESD + series R)"]
    SYS --> PTC["PTC"] --> STRIP["LED strip connector (5 V level shifter)"]
    ESP --> BUZ["Indoor buzzer module connector (lid)"]
    PB -. "LBO" .-> ESP
```

## Power

| Rail | Source | Load | Notes |
|---|---|---|---|
| **5V_PSU** | IRM-10-5, on the board | PowerBoost USB input, mains-sense divider | the circuit of the current PSU PCB, with **a T500mA fuse on both L and N** (Italian sockets and boxes don't guarantee which wire is live), 10D471K varistor after the fuses, 220 µF + 100 nF output caps |
| **BAT** | 3×18650 in parallel, terminal on the board | PowerBoost Bat pad, divider to GPIO39 | the battery wires no longer go to the PowerBoost pads by hand |
| **5V_SYS** | PowerBoost 5 V output; USB VBUS through a Schottky diode | 3.3 V buck, LED strip, level shifter | when the PowerBoost is running its 5.2 V reverse-biases the USB diode: nothing flows back into the PC |
| **3V3** | synchronous buck, 2 A (candidate: TLV62569) | ESP32, USB-UART I/O | a buck instead of an LDO: on battery the PowerBoost gives at most ~1 A at 5 V, and an LDO would waste ~40 % of it |
| **3V3_PLATE** | 3V3 through a current-limited load switch (~500 mA) | the outdoor plate (R503, OLED, PIR, buzzer, ring LED) | a short in the 2 m cable trips the switch, the ESP keeps running and can report it |

Power budget (peak): ESP32 ~500 mA, plate ~150 mA, LED strip (12 × WS2812, one colour at 60 %) ~250 mA at 5 V. With the buck, the 5V_SYS load stays around 0.7 A, inside what the PowerBoost delivers on battery.

**"Protected" 3.3 V:**
- PTC + TVS on 5V_SYS before the buck;
- the buck's own current limit and thermal shutdown;
- the plate output behind its own limited switch;
- TVS / ESD arrays on every line that leaves the box.

## ESP32 section

- **Module:** ESP32-WROOM-32**UE** (U.FL connector for the external antenna, like the current 32U). N8 (8 MB flash) recommended: more room for OTA updates. N4 also works with the current partitions.
- **USB-C** (USB 2.0, 5.1 k CC pull-downs) for programming and logs. **USB-UART bridge:** CP2102N or CH340C (decision below), with ESD protection on D+/D−.
- **Auto-program:** two NPN transistors on DTR/RTS → EN / GPIO0, as on the DevKits. No buttons need pressing to flash.
- **Buttons:** EN (reset) and BOOT (GPIO0).
- EN: 10 k pull-up + 1 µF.
- Bulk decoupling: 22 µF + 100 nF at the module.
- Status LED on 3V3.
- **Antenna:** keep-out under the module's antenna end is not needed (U.FL), but the module sits at the board edge, away from the buck inductor and the 230 V zone.

## Pin map (unchanged from the current build)

| GPIO | Function | Goes to | On the board |
|---|---|---|---|
| 18 | OLED SCK | P1 | 33 Ω series, ESD |
| 23 | OLED MOSI | P1 | 33 Ω series, ESD |
| 5 | OLED CS (strapping) | P1 | 10 k pull-up (keeps the boot strap high), ESD |
| 27 | OLED DC | P1 | ESD |
| 26 | OLED RES | P1 | ESD |
| 16 | R503 TX → ESP RX | P2 | 100 Ω series, ESD |
| 17 | ESP TX → R503 RX | P2 | 100 Ω series, ESD |
| 4 | R503 WAKEUP | P2 | ESD |
| 33 | doorbell button | P2 | ESD (internal pull-up stays) |
| 32 | button ring LED + | P2 | series resistor footprint, ESD |
| 34 | PIR | P2 | **100 k pull-down on the board** (no longer soldered at the PIR), ESD |
| 19 | tamper loop | P2 | ESD |
| 25 | outdoor buzzer | P1 | ESD |
| 21 | indoor buzzer | buzzer connector | the same "low level trigger" module as today, on the lid (3V3, GND, I/O): no driver on the board, so the firmware keeps `inverted: true` |
| 13 | LED strip DIN | strip connector | 74AHCT1G125 to 5 V levels, 330 Ω series |
| 36 | mains present | internal | 12 k / 20 k divider from 5V_PSU, 100 nF |
| 39 | battery voltage | internal | 100 k / 100 k divider from BAT, 100 nF |
| 35 | PowerBoost LBO (new, optional) | PowerBoost header | 100 k pull-up; free input-only pin. LBO is unused today: a binary sensor can be added later |

Spare GPIOs on a small header for the future: 14, 22, 2 (strapping, LED-safe), with 3V3 and GND.

## Connectors

| Connector | Type (proposal) | Pins |
|---|---|---|
| 230 V in | screw terminal 5.08 mm, 2 poles | L, N |
| Battery pack | screw terminal 5.08 mm or JST-VH, 2 poles | BAT+, BAT− |
| PowerBoost | **1×8 female header**, 2.54 mm, under its pad row: the PowerBoost gets a male header soldered pin-down and plugs in | USB, Bat, Vs, EN, GND, LBO, GND, 5V |
| USB-C | 16-pin USB 2.0 receptacle | programming / logs |
| Plate **P1** (cable 1) | pluggable terminal block 3.5 mm, 9 poles | 3V3, GND (0.5 mm²) · SCK, MOSI, CS, DC, RES, outdoor buzzer · shield |
| Plate **P2** (cable 2) | pluggable terminal block 3.5 mm, 9 poles | GND, LED+ (0.5 mm²) · R503 TX, R503 RX, WAKEUP, button, PIR, tamper · shield |
| LED strip | JST-XH 3 poles (or terminal block) | 5V, DIN, GND |
| Indoor buzzer | JST-XH 3 poles | 3V3, GND, I/O (GPIO21) |
| Antenna | on the module (U.FL) | |

**Plate cables:** two shielded alarm cables **2 × 0.50 + 6 × 0.22 mm²** replace the ethernet cables and the old doorbell wires (16 conductors for 15 functions):
- **cable 1** carries power and the display: 3V3 and GND on the 0.50 mm² pair. The 13-signal limit is why the outdoor buzzer rides here too;
- **cable 2** carries the reader and the sensors: the second GND and the ring LED on the 0.50 mm² pair.

The shields go to the `shield` pole of each connector, tied to GND **on this board only** (left open at the plate). The plate side gets the same two groups: its wiring is redone when the cables are changed.

## Layout rules

- **230 V zone** in one corner:
  - at least **6 mm creepage** to the low-voltage side;
  - a **milled slot** under the IRM-10-5 isolation barrier;
  - no copper pours or vias across the gap;
  - top and bottom silkscreen warning.
- Fuse and varistor on the line side, as close as possible to the terminal.
- 2-layer board, 1.6 mm, 1 oz copper, solid GND on the bottom layer.
- Buck loop small and away from the module.
- Mounting holes M3 at the corners.
- Final size follows the layout. The box gets redesigned around it afterwards.

## Draft BOM

| Ref | Part | Candidate |
|---|---|---|
| U1 | ESP32 module | ESP32-WROOM-32UE-N8 |
| U2 | USB-UART | CP2102N-A02-GQFN24 (24 MHz internal clock, no crystal) |
| Q1, Q2 | auto-program | 2 × MMBT3904 (or UMH3N dual) |
| U3 | 3.3 V buck | TLV62569DBV + 2.2 µH inductor |
| U4 | plate 3V3 load switch | AP22653 or TPS2553 (adjustable current limit, ~500 mA) |
| U5 | 5 V level shifter | 74AHCT1G125 |
| U6, U7 | ESD arrays for the plate lines | TPD4E05U06 / SP0504 class |
| U8 | USB ESD | USBLC6-2SC6 |
| J5 | PowerBoost | 1×8 female header 2.54 mm, 8.5 mm high |
| PS1 | 230 V → 5 V | Mean Well IRM-10-5 |
| F1, F4, RV1 | 2 × fuse T500mA (L and N), varistor 10D471K | in 5×20 holders or TR5 fuses |
| F2, F3 | PTC 5V_SYS, PTC strip | 1.5 A / 0.5 A hold |
| D1 | USB OR-ing Schottky | SS14 / B5819W |
| J1–J9 | connectors | see table |

Parts are meant for **JLCPCB assembly** (the SMD side), with the through-hole parts soldered by hand: terminals, IRM-10-5, header. Exact LCSC codes get filled in with the schematic.

## Decisions (closed)

1. **230 V on the same board**, with fuses on both poles.
2. **USB-UART: CP2102N.**
3. **Plate wiring: two alarm cables** on pluggable terminal blocks (no ethernet).
4. **Indoor buzzer on the lid** as now, with a 3-pin connector for the same module.
5. **PowerBoost stacked over the board**, pressed into a female header. Because a single header row only holds one edge, the board also gets **two M2.5 pads under the PowerBoost's mounting holes** for nylon standoffs: a screw (or a printed spacer) keeps it from rocking out with vibration. The area under it is kept free of tall parts (< 7 mm). Its exact outline and pad row get checked against Adafruit's design files before the layout.

## Roadmap

1. ~~Close the open decisions.~~
2. Schematic in KiCad (`pcb/kicad/`), ERC clean, LCSC codes.
3. Layout, DRC clean, 3D check.
4. Gerbers + BOM + CPL for JLCPCB, order 5 boards.
5. Bring-up:
   - power rails without the module;
   - then flashing over USB-C;
   - then the full firmware.
6. Redesign of the indoor box around the board.
