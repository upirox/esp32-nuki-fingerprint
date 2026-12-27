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
    PSU -- "5V_IN" --> PB["PowerBoost 1000C (on header)"]
    USB["USB-C"] -- "VBUS via Schottky -> 5V_IN" --> PB
    BAT["18650 pack terminal"] -- "BAT" --> PB
    BAT --> VBAT["BAT divider -> GPIO39"]
    PB -- "5V out" --> SYS["5V_SYS"]
    USB --> UART["USB-UART + auto-program"] --> ESP["ESP32-WROOM-32UE (U.FL)"]
    SYS --> BUCK["3.3 V switching regulator TRACO TSR 1-2433 (SIP-3)"] --> V33["3V3 (ESP)"]
    V33 --> LIM["Current-limited switch"] --> PLATE["Plate connectors P1 / P2 (alarm cables, ESD + series R)"]
    SYS --> PTC["PTC"] --> STRIP["LED strip connector (5 V level shifter)"]
    ESP --> BUZ["Indoor buzzer module connector (lid)"]
    PB -. "LBO" .-> ESP
```

## Power

| Rail | Source | Load | Notes |
|---|---|---|---|
| **5V_IN** | IRM-10-5, on the board; USB VBUS through a Schottky diode | PowerBoost USB (charger) input, mains-sense divider (on the PSU side of the OR-ing) | the circuit of the current PSU PCB, with **a T500mA fuse on both L and N** (Italian sockets and boxes don't guarantee which wire is live), 10D471K varistor after the fuses, 220 µF + 100 nF output caps |
| **BAT** | 3×18650 in parallel, terminal on the board | PowerBoost Bat pad, divider to GPIO39 | the battery wires no longer go to the PowerBoost pads by hand |
| **5V_SYS** | PowerBoost 5 V output only | 3.3 V regulator, LED strip, level shifter | USB feeds the PowerBoost input, not this rail: on the bench (no mains, no battery) USB alone runs the whole board through the PowerBoost, with no diode drop on 5V_SYS. With mains on, the PSU's 5.0 V reverse-biases the USB diode, so nothing flows back into the PC |
| **3V3** | **TRACO TSR 1-2433**, 1 A switching regulator in a SIP-3 through-hole package (the same family as RainIQ's TSR 1-2450) | ESP32, USB-UART I/O, plate | switching, not an LDO: on battery the PowerBoost gives at most ~1 A at 5 V, and an LDO would waste ~40 % of it. Three pins, no inductor to lay out, short-circuit and thermal protection built in |
| **3V3_PLATE** | 3V3 through a current-limited load switch (~500 mA) | the outdoor plate (R503, OLED, PIR, buzzer, ring LED) | a short in the 2 m cable trips the switch, the ESP keeps running and can report it |

Power budget (peak): ESP32 ~500 mA, plate ~150 mA, LED strip (12 × WS2812, one colour at 60 %) ~250 mA at 5 V. With the switching regulator, the 5V_SYS load stays around 0.7 A, inside what the PowerBoost delivers on battery.

**"Protected" 3.3 V:**
- PTC + TVS on 5V_SYS before the regulator;
- the regulator's own short-circuit and thermal protection;
- the plate output behind its own limited switch;
- TVS / ESD arrays on every line that leaves the box.

## ESP32 section

- **Module:** ESP32-WROOM-32**UE** (U.FL connector for the external antenna, like the current 32U). N8 (8 MB flash) recommended: more room for OTA updates. N4 also works with the current partitions.
- **USB-C** (USB 2.0, 5.1 k CC pull-downs) for programming and logs, ESD protection on D+/D−. **USB-UART bridge: Silicon Labs CP2102N** (QFN-24), the one deliberate exception to the component format, see below.
- **Auto-program:** two NPN transistors on DTR/RTS → EN / GPIO0, as on the DevKits. No buttons need pressing to flash.
- **Buttons:** EN (reset) and BOOT (GPIO0).
- EN: 10 k pull-up + 1 µF.
- Bulk decoupling: 22 µF + 100 nF at the module.
- Status LED on 3V3.
- **Antenna:** keep-out under the module's antenna end is not needed (U.FL), but the module sits at the board edge, away from the regulator and the 230 V zone.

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

## Component format

The same rule as RainIQ (`irrigation-controller`, requirement R8): **solderable without hot air**.

- Through-hole, plus "easy" SMD only: **1206** (0805 where 1206 doesn't exist), SOT-23 / SOT-23-5/6, SOT-223, SOD-123, SMA/SMB, SOIC.
- **No 0603, no QFN.**
- Fine-pitch exceptions, soldered with a stencil and a hot plate: the ESP32 module, the USB-C receptacle and the CP2102N.
- Radial PTC fuses (Bourns MF-R), Phoenix pluggable terminal blocks (MC 1,5 at 3.81 mm for signals, MSTBA 2,5 at 5.08 mm for power and 230 V), Yageo / Samsung 1206 passives: the same families as RainIQ, so the parts already in the drawer can be reused.
- Sourcing from **DigiKey** (prototype), with Farnell / TME as alternatives. JLCPCB for the bare PCB and, if worthwhile, the stencil.

**The one QFN: CP2102N** (QFN-24, 4 × 4 mm, 0.5 mm pitch), a deliberate exception to practise hot-plate reflow. It goes on the plate together with the module and the USB-C, so it adds no extra step. Layout for reflow:
- stencil aperture on the exposed pad split into a 2 × 2 window grid (~50 % paste), so the chip doesn't float on it;
- the exposed pad tied to GND with 4 vias, tented or filled, so the paste isn't sucked away;
- the pads lengthened 0.3 mm outside the body, to inspect with a loupe.

Plan B if it goes wrong: the **FT231XS** (SSOP-20, same functions, iron-solderable) gets a second footprint revision only if needed. Repair of the QFN takes hot air.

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

| Ref | Part | Candidate (DigiKey) | Package |
|---|---|---|---|
| U1 | ESP32 module, U.FL | Espressif ESP32-WROOM-32UE-N8 | module (stencil) |
| U2 | USB-UART | Silicon Labs CP2102N-A02-GQFN24R | QFN-24 (hot plate, the only QFN) |
| Q1, Q2 | auto-program | onsemi MMBT3904 (2×) | SOT-23 |
| U3 | 3.3 V regulator 1 A | TRACO TSR 1-2433 | SIP-3 THT |
| U4 | plate 3V3 current-limited switch | Diodes AP22653W6 (or TI TPS2553DBV), ~500 mA | SOT-23-6 |
| U5 | 5 V level shifter (strip DIN) | TI SN74AHCT1G125DBVR | SOT-23-5 |
| U6–U9 | ESD arrays, plate lines (4 × 4 channels) | TI TPD4E1U06DBVR | SOT-23-6 |
| U10 | USB ESD | ST USBLC6-2SC6 | SOT-23-6 |
| PS1 | 230 V → 5 V 2 A | Mean Well IRM-10-5 | THT |
| F1, F4 | fuses on L and N | T500mA 5×20 in PCB holders (or TR5) | THT |
| RV1 | varistor | 10D471K | THT |
| F2, F3 | PTC 5V_SYS, PTC strip | Bourns MF-R110 (1.1 A), MF-R050 (0.5 A) | radial THT |
| D1 | USB → 5V_IN OR-ing | Diodes 1N5819HW (B5819W) | SOD-123 |
| D2 | TVS on 5V_SYS | Littelfuse SMAJ5.0A | SMA |
| SW1, SW2 | EN, BOOT | 6 × 6 mm tactile switch | THT |
| J1 | 230 V in | Phoenix MSTBA 2,5/2-G-5,08 + plug | THT |
| J2 | battery pack | Phoenix MSTBA 2,5/2-G-5,08 + plug | THT |
| J3 | USB-C | GCT USB4105-GF-A (as RainIQ) | SMD (stencil) |
| J4, J5 | plate P1, P2 | Phoenix MC 1,5/9-G-3,81 + plug MC 1,5/9-ST-3,81 | THT |
| J6 | LED strip | JST B3B-XH-A | THT |
| J7 | indoor buzzer module | JST B3B-XH-A | THT |
| J8 | PowerBoost | 1×8 female header 2.54 mm, 8.5 mm | THT |
| J9 | spare GPIO | 1×5 male header 2.54 mm | THT |
| — | passives | Yageo RC1206 resistors, Samsung CL31 1206 capacitors, 220 µF electrolytic for the PSU output | 1206 / radial |

## Decisions (closed)

1. **230 V on the same board**, with fuses on both poles.
2. **USB-UART: CP2102N**, the only QFN on the board, reflowed on the hot plate as practice.
3. **Plate wiring: two alarm cables** on pluggable terminal blocks (no ethernet).
4. **Indoor buzzer on the lid** as now, with a 3-pin connector for the same module.
5. **PowerBoost stacked over the board**, pressed into a female header. Because a single header row only holds one edge, the board also gets **two M2.5 pads under the PowerBoost's mounting holes** for nylon standoffs: a screw (or a printed spacer) keeps it from rocking out with vibration. The area under it is kept free of tall parts (< 7 mm). Its exact outline and pad row get checked against Adafruit's design files before the layout.

## Roadmap

1. ~~Close the open decisions.~~
2. Schematic in KiCad (`pcb/kicad/`), ERC clean, DigiKey codes.
3. Layout, DRC clean, 3D check.
4. Gerbers for JLCPCB (5 boards + stencil), BOM for DigiKey.
5. Bring-up:
   - power rails without the module;
   - then flashing over USB-C;
   - then the full firmware.
6. Redesign of the indoor box around the board.
