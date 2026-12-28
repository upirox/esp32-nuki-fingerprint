# Custom PCB (sub-project)

A single carrier board that replaces the parts the indoor box is built from today: the ESP32-WROOM-32U DevKit, its screw-terminal adapter, the 230 V power supply PCB, the battery-voltage divider board and the hand wiring. The **Adafruit PowerBoost 1000C stays a separate board**, plugged into a header on the carrier.

**Status: schematic v0.2 (JST plate connectors, carrier spares), layout v0.7: placed as in the indoor box and autorouted, 0 unconnected in our own check. ERC and DRC in KiCad to run.**

## Files

| Path | What |
|---|---|
| `kicad/nuki_carrier.kicad_pro` / `.kicad_sch` | KiCad project, one A2 sheet. Open it with KiCad 10 and run **Inspect → Electrical Rules Checker** |
| `kicad/nuki_carrier.kicad_sym`, `sym-lib-table` | project symbols: ESP32-WROOM-32UE (from Espressif's KiCad library), CP2102N, IRM-10-5, fuse, varistor, NPN, connectors, mounting hole |
| `kicad/nuki_carrier.pretty/`, `fp-lib-table` | project footprints: ESP32-WROOM-32UE (Espressif), IRM-10-5 and varistor (from the PSU PCB in production). Everything else uses KiCad's standard footprints, with the names RainIQ already uses |
| `kicad/nets.md` | every net and the pins on it, for review |
| `kicad/nuki_carrier.kicad_pcb` | the board, 92 × 106 mm, 2 layers. Open it, press **B** (fill zones), then **Inspect → Design Rules Checker** |
| `kicad/nuki_carrier.dsn` / `.ses` | Specctra files exchanged with Freerouting (kept so the import can be redone without routing again) |
| `tools/imported_footprints.kicad_pcb` | the board as KiCad wrote it after *Update PCB from Schematic* (F8), with tracks, zones and outline taken out: footprints only. Source for `place_route.py` |
| `tools/place_route.py` | placement, outline, 230 V tracks, hand fan-out (USB-C, USBLC6 → CP2102N, CP2102N pad), DSN export and SES import. `place` → Freerouting → `import`, see the script header |
| `scatola-pcb-interna.scad` | indoor enclosure for the carrier, derived from `../scatola-esp32-interna.scad` (same outer size, cable opening, battery bay and door, LED window, logo). Board against the left wall with a hole for the USB-C, 230 V bay with a wall through the board's milled slot and a screwed cover, light pipes for the PowerBoost LEDs and D2. Check it with F5/F6 in OpenSCAD |
| `tools/gen_schematic.py` | generator of the sheet. **The netlist is in this script** (`PARTS`): change it there and run `python3 pcb/tools/gen_schematic.py`, until the layout starts. After that the KiCad files become the source |

**How the sheet is drawn:** every connected pin has a short wire and a **net label**, so the connections are defined by the names. It is less pretty than a hand-drawn schematic, but every connection is explicit and the checks are reliable. Unused pins have a no-connect flag. The 3D model of the ESP32 module comes from Espressif's library: install "Espressif KiCad library" from KiCad's Plugin and Content Manager to see it.

## Principle: copy what works, invent nothing

The board is the sum of two circuits that are already proven, with no additions:

1. **The ESP32 section is a copy of Espressif's ESP32-DevKitC V4** ([schematic](https://dl.espressif.com/dl/schematics/esp32_devkitc_v4_sch.pdf)): the same USB-UART chip, regulator, auto-program transistors, buttons and values. Only the module (U.FL version) and the package sizes change.
2. **Everything else is the circuit running in production today**, moved from wires and small boards onto copper:
   - the 230 V PSU PCB;
   - the BAT and mains dividers;
   - the PowerBoost wiring;
   - the 330 Ω on the strip data line.
   
   The values are those of `nuki_fingerprint.yaml` and of the README's wiring section.

The only changes are the ones a carrier board forces, or that were decided explicitly:
- connectors instead of loose wires;
- USB-C instead of micro-USB;
- a second fuse on N;
- 1206-class parts instead of 0402.

Extras that were considered and left out are listed at the end. They can be added in a later revision if the board ever needs them.

**Firmware:** the board keeps **the GPIO assignment of the current build**, so `nuki_fingerprint.yaml` runs on it unchanged.

## Block diagram

```mermaid
flowchart LR
    subgraph HV["230 V zone (isolation slot)"]
        AC["L / N terminal"] --> F1["Fuses T1A TR5 on L and N + MOV"] --> PSU["IRM-10-5 (5 V 2 A)"]
    end
    PSU -- "5V_PSU" --> SENSE["Mains divider 12k/20k -> GPIO36"]
    PSU -- "5V_PSU" --> PB["PowerBoost 1000C (on header)"]
    BAT["18650 pack terminal"] -- "BAT" --> PB
    BAT --> VBAT["BAT divider 100k/100k -> GPIO39"]
    PB -- "5V out" --> SYS["5V_SYS"]
    USB["USB-C"] -- "VBUS via BAT760 (as DevKitC)" --> SYS
    USB --> UART["CP2102N + 2 x SS8050 (as DevKitC)"] --> ESP["ESP32-WROOM-32UE (U.FL)"]
    SYS --> LDO["AMS1117-3.3 (as DevKitC)"] --> V33["3V3"]
    V33 --> PLATE["Plate connectors P1 / P2 (alarm cables)"]
    SYS --> STRIP["LED strip connector (330 ohm on DIN)"]
    ESP --> BUZ["Indoor buzzer module connector (lid)"]
```

## Power (as today)

| Rail | Source | Load | Notes |
|---|---|---|---|
| **5V_PSU** | IRM-10-5 | PowerBoost "USB" (charger) input; mains divider | the current PSU PCB: 10D471K varistor, 470 µF + 100 nF on the output, divider 12k/20k (+ optional 100 nF) to GPIO36. **Fuses T1A (TR5) on both L and N** (Italian sockets and boxes don't guarantee which wire is live), the varistor after them |
| **BAT** | 3×18650 in parallel, terminal on the board | PowerBoost "Bat" pad; divider 100k/100k + 100 nF to GPIO39 | the battery wires no longer go to the PowerBoost pads by hand |
| **5V_SYS** | PowerBoost "5V" output; USB VBUS through a BAT760 Schottky | AMS1117, LED strip | exactly what happens today: the PowerBoost feeds the DevKit's 5V pin, and the DevKit has its own USB diode |
| **3V3** | AMS1117-3.3, as on the DevKitC | ESP32, CP2102N, the plate, the indoor buzzer module | the same regulator the plate is powered from today |

**USB with the board powered (reprogramming through the hole in the box):** safe, as on the DevKitC today.
- D1 (Schottky) lets current go only from VBUS into 5V_SYS, never back into the PC.
- The PowerBoost output (~5.2 V) is higher than VBUS minus the diode drop (~4.7 V), so with mains or battery present the board keeps running from the PowerBoost and the PC only talks to the CP2102N.
- With the PowerBoost off, the PC powers the board through D1. The PowerBoost's boost converter does not accept current back into its output, so nothing flows into the battery side.
- VBUS reaches the CP2102N only through the R8/R9 divider (VBUS sense), so the chip runs from the board's 3V3 in both cases.

## ESP32 section (DevKitC V4 copy)

| DevKitC V4 | Here | Change |
|---|---|---|
| ESP-WROOM-32 module | **ESP32-WROOM-32UE-N8** | U.FL antenna as now (32UE is the current version of the 32U); 8 MB flash |
| micro-USB, LESD5D5.0 ESD diodes (SOD-523) | **USB-C** (GCT USB4105-GF-A as RainIQ, 5.1 k CC pull-downs), **USBLC6-2SC6** | USB-C; ESD in a solderable package, same function |
| BAT760 (USB → 5V) | BAT760 (SOD-323) or 1N5819HW (SOD-123) | none |
| CP2102N-A02-GQFN28 + 10 µF / 0.1 µF | **the same chip and values** | none (the one QFN, see "Component format") |
| 2 × SS8050 + 10 k bases, 0 Ω links | the same (SOT-23) | none |
| AMS1117-3.3 + 22 µF in / out | the same (SOT-223) | none |
| EN: pull-up + 0.1 µF; C15 on GPIO0 not fitted | the same | none |
| SW1 EN, SW2 BOOT | the same, 6 × 6 mm through-hole | package |
| red power LED + 2 k, on 3V3 | **green** LED on 3V3 (ESP powered), 1 k | colour, brightness for a light pipe; today the DevKit's red LED is masked and the light pipes show the PowerBoost LEDs |
| 0402 passives | 1206 | package |

## Pin map (unchanged from the current build)

| GPIO | Function | Goes to | On the board (as today) |
|---|---|---|---|
| 18 | OLED SCK | P1 | — |
| 23 | OLED MOSI | P1 | — |
| 5 | OLED CS (strapping) | P1 | — |
| 27 | OLED DC | P1 | — |
| 26 | OLED RES | P1 | — |
| 25 | outdoor buzzer | P1 | — |
| 16 | R503 TX → ESP RX | P2 | — |
| 17 | ESP TX → R503 RX | P2 | — |
| 4 | R503 WAKEUP | P2 | — |
| 33 | doorbell button | P2 | internal pull-up |
| 32 | button ring LED + | P2 | — |
| 34 | PIR | P2 | the 100 k pull-down stays at the PIR, as now |
| 19 | tamper loop | P2 | internal pull-up |
| 21 | indoor buzzer | J7 | the same "low level trigger" module, on the lid |
| 13 | LED strip DIN | J6 | 330 Ω series |
| 36 | mains present | internal | 12 k / 20 k from 5V_PSU |
| 39 | battery voltage | internal | 100 k / 100 k from BAT + 100 nF |

The remaining module pins go to a spare header (J9) for future use: GPIO 14, 22, 2, 35, with 3V3 and GND. The PowerBoost LBO pad is routed to it too, unconnected by default (a jumper wire away from GPIO35 if a "low battery" input is ever wanted).

## Connectors

| Ref | Connector | Type | Pins |
|---|---|---|---|
| J1 | 230 V in | MKDS 1,5/2-5,08 type screw terminal, 5.08 mm, as J1 of `esp32-carrier-lab` (from stock, not to order) | L, N |
| J2 | battery pack | JST VH S2P-VH (side entry), 0.33–0.83 mm² contacts | BAT+, BAT− |
| J3 | USB-C | GCT USB4105-GF-A, on the left edge behind a hole in the box | programming / logs, without opening the box |
| J4 | plate **P1** (cable 1), 0.22 mm² wires | JST XH S7B-XH-A (side entry) | SCK, MOSI, CS, DC, RES, outdoor buzzer, shield |
| J10 | plate **P1** (cable 1), 0.50 mm² pair | JST VH S2P-VH (side entry) | 3V3, GND |
| J5 | plate **P2** (cable 2), 0.22 mm² wires | JST XH S7B-XH-A (side entry) | R503 TX, R503 RX, WAKEUP, button, PIR, tamper, shield |
| J11 | plate **P2** (cable 2), 0.50 mm² pair | JST VH S2P-VH (side entry) | GND, ring LED + |
| J6 | LED strip | JST B3B-XH-A | 5V, DIN, GND |
| J7 | indoor buzzer module | JST B3B-XH-A | 3V3, GND, I/O |
| J8 | PowerBoost | **1×8 female header** 2.54 mm, under its pad row | USB, Bat, Vs, EN, GND, LBO, GND, 5V |
| J9 | spare | 1×8 male header 2.54 mm | GPIO 14, 22, 2, 35, LBO, 3V3, GND, GND |
| — | antenna | on the module (U.FL) | |

**Plate cables:** two shielded alarm cables **2 × 0.50 + 6 × 0.22 mm²** replace the ethernet cables and the old doorbell wires: 16 conductors for 15 functions.
- **Cable 1** carries power and the display: 3V3 and GND on the 0.50 mm² pair, plus the outdoor buzzer.
- **Cable 2** carries the reader and the sensors: the second GND and the ring LED on the 0.50 mm² pair.

**Why two JST families:** XH contacts (SXH-001T-P0.6) take 0.08–0.33 mm², so the 0.22 mm² wires fit and the 0.50 mm² pair doesn't. The pair goes on a VH (SVH-21T-P1.1, 0.33–0.83 mm²). The battery uses a VH too. Crimping tools for XH and VH are needed; the 230 V input stays on the Phoenix MKDS 5.08 mm screw terminal of the lab carrier.

The shields go to pole 7 of the XH connectors, tied to GND **on this board only** and left open at the plate. The plate side gets the same two groups: its wiring is redone when the cables are changed.

**PowerBoost:** stacked over the board. It gets a male header soldered pin-down under its pad row and is pressed into J8. A single header row holds only one edge, so the board also has **two M2.5 holes under the PowerBoost's mounting holes** for nylon standoffs, so it can't rock out with vibration. **Nothing may stand above the PowerBoost at those holes** (the light pipes of DONE and of D2 pass 0.1-0.3 mm away): use M2.5 x 11 mm female-female nylon standoffs screwed from under the carrier, and let the PowerBoost rest on them, held by the header (a dab of glue on the standoff tops if wanted). No screw heads, nuts or studs on top. The area under it is kept free of parts taller than 7 mm. Its exact outline and pad row get checked against Adafruit's design files before the layout.

## Component format

The same rule as RainIQ (`irrigation-controller`, requirement R8): **solderable without hot air**.

- Allowed: through-hole, plus "easy" SMD only: **1206** (0805 where 1206 doesn't exist), SOT-23, SOT-223, SOD-123/323, SMA/SMB, SOIC.
- **No 0603, no QFN.**
- Fine-pitch exceptions, soldered with a stencil and a hot plate: the ESP32 module, the USB-C receptacle and the CP2102N.
- JST XH / VH connectors (Phoenix only for 230 V), Yageo / Samsung 1206 passives: the same families as RainIQ, so the parts in the drawer can be reused.
- Sourcing from **DigiKey** for the prototype, with Farnell / TME as alternatives. JLCPCB for the bare PCB and the stencil.

**The one QFN: CP2102N-A02-GQFN28**, the DevKitC's own chip, kept on purpose to practise hot-plate reflow. It goes on the plate together with the module and the USB-C. Layout for reflow:
- stencil aperture on the exposed pad split into a 2 × 2 window grid (~50 % paste), so the chip doesn't float;
- the exposed pad tied to GND with 4 tented vias, so the paste isn't sucked away;
- pads lengthened 0.3 mm outside the body, to inspect with a loupe.

Repair takes hot air. Plan B, only if needed: FT231XS (SSOP-20) in a second revision.

## Layout rules

- **230 V zone** in one corner:
  - at least **6 mm creepage** to the low-voltage side;
  - a **milled slot** between the 230 V block and the low-voltage side, as on `esp32-carrier-lab`;
  - no copper pours or vias across the gap;
- Fuses and varistor on the line side, as close as possible to the terminal.
- 2-layer board, 1.6 mm, 1 oz copper, solid GND on the bottom layer.
- The module at a board edge, the U.FL reachable, away from the 230 V zone.
- AMS1117 with a copper area for heat, as on the DevKitC.
- The green 3V3 LED (D2) next to the PowerBoost's LEDs, on the side the light pipes come from, so the new lid can add one more pipe for it.
- Mounting holes M3 at the corners.
- Final size follows the layout. The box gets redesigned around it afterwards.

### Placement v0.7 (92 × 106 mm)

The board is drawn as it sits in the indoor box, seen from the front with the lid off. The cables keep the entries they have today (`internal-wiring.png`), because neither the 230 V cable nor the plate cables can be re-routed. The board goes against the **left wall**, so the right side keeps about 45 mm for the connectors and the wire bends.

| Area | What sits there | Why |
|---|---|---|
| bottom right | 230 V block of `esp32-carrier-lab` (built, DRC clean), turned by 180° (J1 0.3 mm and F2 0.7 mm moved so their silkscreen stays on the board): J1 MKDS on the right edge, F1/F2 TR5, RV1, IRM-10-5 AC side, 1.5 mm tracks on B.Cu, **2 mm milled slot** above it. Outlined on Cmts.User (not printed), no GND pour | the 230 V cable comes in from the right wall at mid height, as today into the 230 V bay |
| right edge, above the slot | cable 2: J11 (VH, 0.50 mm² pair) then J5 (XH, 0.22 mm² + shield); cable 1: J10 (VH) then J4 (XH). Entries to the right | the plate cables come in from the same wall, just above the 230 V |
| bottom left | J2 battery (JST VH, entry down) | the battery comes up from the battery bay below |
| above the IRM-10-5 DC end | C1 470 µF, C2, mains sense divider, D2 green 3V3 LED + R5 | |
| middle right | PowerBoost on J8 + 2 standoffs, header edge (CHRG/DONE LEDs) down; D2 just below its edge, under the point one LED pitch left of DONE (its light pipe leans 9° up into the row of the PowerBoost pipes); battery divider under it | |
| top left | ESP32 module, U.FL up; EN/BOOT buttons on the left edge; auto-program transistors on its right | the antenna SMA is in the top wall, left |
| top edge | J6 LED strip (330 Ω next to it), J7 indoor buzzer; J9 spare header and AMS1117 below | the strip is at the top of the box |
| left edge, middle | USB-C (J3), USBLC6, CP2102N | reachable through a hole in the left wall of the box |

**Revision rule:** every change to the board (placement, routing, footprints, silkscreen) raises the printed revision by 0.1 (`REVISION` in `place_route.py`, printed next to the project name). The README status and the commit message carry the same number. Current: **v0.7**.

**Front silkscreen:** the oxid logo (20 mm, the same artwork as `esp32-carrier-lab`, one board-only footprint `LOGO1` (`nuki_carrier.pretty/Logo_oxid_20mm`) as in RainIQ, so it moves as a single item) above the PowerBoost, with the project name and revision above it as a text of the same footprint: `esp32-nuki-fingerprint v0.7` (`PROJECT`, `REVISION` in `place_route.py`).

For the box redesign: the board against the left wall with a hole in front of the USB-C; about 45 mm free between the right edge and the right wall for J1 and the JST plugs.

Design rules (`kicad/nuki_carrier.kicad_dru`, netclasses in the project) are the ones of `esp32-carrier-lab`: MAINS netclass (`AC_*` nets) ≥ 6 mm from everything else, ≥ 3 mm from the edge and the slot, 2.4 mm between L and N. The USB-C footprint gets a local exception for its own shell pads, 0.19 mm from its locating holes.

Clearances checked on the routed board (own script, pads approximated by their bounding box): 230 V copper to any low-voltage copper ≥ 7.2 mm; L to N ≥ 2.48 mm (the J1 pitch), as the 2.4 mm rule of the carrier.

Tracks: 230 V 1.5 mm (hand-routed, as on the carrier), power 0.4 mm (battery 0.8 mm, hand-routed), signals 0.2 mm, clearance 0.2 mm (project Default netclass), vias 0.6/0.3, GND pour on both layers outside the 230 V zone. The CP2102N exposed pad has 4 GND vias (tent them). Still to do by hand: copper area under the AMS1117 tab, a look at the routing.

## Draft BOM

| Ref | Part | Candidate (DigiKey) | Package |
|---|---|---|---|
| U1 | ESP32 module, U.FL | Espressif ESP32-WROOM-32UE-N8 | module (stencil) |
| U2 | USB-UART | Silicon Labs CP2102N-A02-GQFN28R | QFN-28 (hot plate) |
| U3 | 3.3 V regulator | AMS1117-3.3 (or Diodes AZ1117CH-3.3, as RainIQ) | SOT-223 |
| U4 | USB ESD | ST USBLC6-2SC6 | SOT-23-6 |
| Q1, Q2 | auto-program | SS8050 (or MMBT8050) | SOT-23 |
| D1 | USB → 5V_SYS | BAT760 / 1N5819HW | SOD-323 / SOD-123 |
| D2 | ESP power LED (3V3) | Kingbright KA-3528CGCKT green (as RainIQ) + 1 k | PLCC-2 3528 / 1206 |
| PS1 | 230 V → 5 V 2 A | Mean Well IRM-10-5 | THT |
| F1, F2 | fuses on L and N | Littelfuse 37211000411 TR5 T1A + socket 56000001009 (spares of `esp32-carrier-lab`) | THT |
| RV1 | varistor | 10D471K (Bourns MOV-10D471K, as `esp32-carrier-lab`) | THT |
| SW1, SW2 | EN, BOOT | 6 × 6 mm tactile switch | THT |
| J1–J11 | connectors | see the table above | THT / SMD |
| — | passives | Yageo RC1206 resistors, Samsung CL31 1206 capacitors (22 µF, 10 µF, 1 µF, 0.1 µF), 470 µF 10 V Panasonic EEU-FR1A471 for the PSU output (spares of `esp32-carrier-lab`) | 1206 / radial |

## Left out on purpose (possible later revisions)

None of these exist in today's working build, so they are not on the board:
- ESD arrays and series resistors on the plate lines;
- a current-limited switch for the plate 3.3 V;
- a 5 V level shifter for the strip data;
- PTC fuses on 5V_SYS and on the strip;
- a switching 3.3 V regulator. It would give ~30 % longer battery life than the LDO, but the pack lasts many hours already.

## Decisions (closed)

1. **230 V on the same board**, fuses on both poles.
2. **USB-UART: CP2102N**, as on the DevKitC: the only QFN, reflowed on the hot plate as practice.
3. **Plate wiring: two alarm cables** on pluggable terminal blocks (no ethernet).
4. **Indoor buzzer on the lid** as now, 3-pin connector for the same module.
5. **PowerBoost stacked over the board**, pressed into a female header, with standoffs.
6. **No inventions:** the DevKitC V4 schematic and today's wiring, nothing more.

## Roadmap

1. ~~Close the open decisions.~~
2. Schematic in KiCad (`pcb/kicad/`): **v0.1 generated**, ERC to run in KiCad 10, MPNs in the `MPN` field.
3. Layout: **v0.7 placed (cable entries as in the indoor box, 230 V block of the lab carrier) and autorouted**; DRC clean, 3D check and manual clean-up to do.
4. Gerbers for JLCPCB (5 boards + stencil), BOM for DigiKey.
5. Bring-up:
   - first a board with only the CP2102N and USB-C: the PC must see the serial port;
   - then the power rails;
   - then the module and flashing;
   - then the full firmware.
6. Redesign of the indoor box around the board: **first version** `scatola-pcb-interna.scad`, to check in OpenSCAD and with a test print.
