# Custom PCB (sub-project)

A single carrier board that replaces the parts the indoor box is built from today: the ESP32-WROOM-32U DevKit, its screw-terminal adapter, the 230 V power supply PCB, the battery-voltage divider board, the Wago-style wiring and the loose JST pigtails. The **Adafruit PowerBoost 1000C stays a separate board**, plugged into a header on the carrier.

**Status: specification.** Nothing has been drawn in KiCad yet. This page fixes the architecture, the pin map and the open decisions. Schematic and layout come after that.

**Goal for the firmware:** the board keeps **the GPIO assignment of the current build**, so `nuki_fingerprint.yaml` runs on it unchanged. At most `esp32: flash_size` changes, if the module has more flash.

## Block diagram

```mermaid
flowchart LR
    subgraph HV["230 V zone (isolation slot)"]
        AC["L / N terminal"] --> F1["Fuse T500mA + MOV"] --> PSU["IRM-10-5 (5 V 2 A)"]
    end
    PSU -- "5V_PSU" --> SENSE["Mains sense divider -> GPIO36"]
    PSU -- "5V_PSU -> USB pad" --> PB["PowerBoost 1000C (on header)"]
    BAT["18650 pack terminal"] -- "BAT" --> PB
    BAT --> VBAT["BAT divider -> GPIO39"]
    PB -- "5V out" --> SYS["5V_SYS"]
    USB["USB-C"] -- "VBUS via Schottky" --> SYS
    USB --> UART["USB-UART + auto-program"] --> ESP["ESP32-WROOM-32UE (U.FL)"]
    SYS --> BUCK["3.3 V buck 2 A"] --> V33["3V3 (ESP)"]
    V33 --> LIM["Current-limited switch"] --> PLATE["Plate connectors A / B / C (ESD + series R)"]
    SYS --> PTC["PTC"] --> STRIP["LED strip connector (5 V level shifter)"]
    ESP --> BUZ["Indoor buzzer driver + connector"]
```

## Power

| Rail | Source | Load | Notes |
|---|---|---|---|
| **5V_PSU** | IRM-10-5, on the board | PowerBoost USB input, mains-sense divider | the same circuit as the current PSU PCB: T500mA fuse, 10D471K varistor, 220 µF + 100 nF output caps |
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
| 18 | OLED SCK | plate A | 33 Ω series, ESD |
| 23 | OLED MOSI | plate A | 33 Ω series, ESD |
| 5 | OLED CS (strapping) | plate A | 10 k pull-up (keeps the boot strap high), ESD |
| 27 | OLED DC | plate A | ESD |
| 26 | OLED RES | plate C | ESD |
| 16 | R503 TX → ESP RX | plate B | 100 Ω series, ESD |
| 17 | ESP TX → R503 RX | plate B | 100 Ω series, ESD |
| 4 | R503 WAKEUP | plate B | ESD |
| 33 | doorbell button | plate B | ESD (internal pull-up stays) |
| 32 | button ring LED + | plate B | series resistor footprint, ESD |
| 34 | PIR | plate C | **100 k pull-down on the board** (no longer soldered at the PIR), ESD |
| 19 | tamper loop | plate C | ESD |
| 25 | outdoor buzzer | plate C | ESD |
| 21 | indoor buzzer | on-board connector | NPN/MOSFET driver for a passive buzzer, flyback diode |
| 13 | LED strip DIN | strip connector | 74AHCT1G125 to 5 V levels, 330 Ω series |
| 36 | mains present | internal | 12 k / 20 k divider from 5V_PSU, 100 nF |
| 39 | battery voltage | internal | 100 k / 100 k divider from BAT, 100 nF |
| 35 | (new, optional) PowerBoost LBO | PowerBoost header | 100 k pull-up; free input-only pin, LBO is unused today |

Spare GPIOs on a small header for the future: 14, 22, 2 (strapping, LED-safe), with 3V3 and GND.

## Connectors

| Connector | Type (proposal) | Pins |
|---|---|---|
| 230 V in | screw terminal 5.08 mm, 2 poles | L, N |
| Battery pack | screw terminal 5.08 mm or JST-VH, 2 poles | BAT+, BAT− |
| PowerBoost | 1×8 header, 2.54 mm, matching its pad row | USB, Bat, Vs, EN, GND, LBO, GND, 5V |
| USB-C | 16-pin USB 2.0 receptacle | programming / logs |
| Plate **A** | pluggable terminal block 3.5 mm, 6 poles | GND, 3V3, SCK, MOSI, CS, DC |
| Plate **B** | pluggable terminal block 3.5 mm, 6 poles | GND, LED+, R503 TX, R503 RX, button, WAKEUP |
| Plate **C** | pluggable terminal block 3.5 mm, 4 poles | PIR, tamper, RES, buzzer |
| LED strip | JST-XH 3 poles (or terminal block) | 5V, DIN, GND |
| Indoor buzzer | JST-XH 2 poles | + / − |
| Antenna | on the module (U.FL) | |

Plate connectors **A/B/C** keep the grouping of today's JST pigtails, so the wiring from the 503 box maps 1:1.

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
| U2 | USB-UART | CP2102N-A02-GQFN24 or CH340C |
| Q1, Q2 | auto-program | 2 × MMBT3904 (or UMH3N dual) |
| U3 | 3.3 V buck | TLV62569DBV + 2.2 µH inductor |
| U4 | plate 3V3 load switch | AP22653 or TPS2553 (adjustable current limit, ~500 mA) |
| U5 | 5 V level shifter | 74AHCT1G125 |
| U6, U7 | ESD arrays for the plate lines | TPD4E05U06 / SP0504 class |
| U8 | USB ESD | USBLC6-2SC6 |
| PS1 | 230 V → 5 V | Mean Well IRM-10-5 |
| F1, RV1 | fuse T500mA, varistor 10D471K | as today |
| F2, F3 | PTC 5V_SYS, PTC strip | 1.5 A / 0.5 A hold |
| D1 | USB OR-ing Schottky | SS14 / B5819W |
| J1–J9 | connectors | see table |

Parts are meant for **JLCPCB assembly** (the SMD side), with the through-hole parts soldered by hand: terminals, IRM-10-5, header. Exact LCSC codes get filled in with the schematic.

## Open decisions

1. **230 V on the same board** (as above) or a separate PSU board like today? One board is neater. A separate one keeps mains away from the logic and lets you reuse the PCB you already have.
2. **USB-UART:** CP2102N (more robust drivers, pricier) or CH340C (cheap, no crystal, very common)?
3. **Plate connectors:** pluggable terminal blocks (screw the wires, plug-in), JST-XH (crimped) or RJ45 (if the ethernet cables go straight into the box one day)?
4. **Indoor buzzer:** on the board (smaller wiring) or on the lid with a connector (louder, as now)?
5. **PowerBoost:** stacked over the carrier on the 1×8 header with standoffs, or next to it with a short cable? Its exact outline and pad row get checked against Adafruit's design files before the layout.

## Roadmap

1. Close the open decisions.
2. Schematic in KiCad (`pcb/kicad/`), ERC clean, LCSC codes.
3. Layout, DRC clean, 3D check.
4. Gerbers + BOM + CPL for JLCPCB, order 5 boards.
5. Bring-up:
   - power rails without the module;
   - then flashing over USB-C;
   - then the full firmware.
6. Redesign of the indoor box around the board.
