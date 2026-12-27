<div align="center">

# ESP32 Datalogger Boards

**Three KiCad boards for logging industrial buses and sensors to a memory card, with Wi-Fi and Bluetooth**

![KiCad 10](https://img.shields.io/badge/KiCad-10-314CB0?logo=kicad&logoColor=white)
![MCU](https://img.shields.io/badge/MCU-ESP32%20%7C%20ESP32--S3-E7352C?logo=espressif&logoColor=white)
![Revision](https://img.shields.io/badge/Revision-2.0-2ea44f)
![ERC and DRC](https://img.shields.io/badge/ERC%20%2F%20DRC-0%20errors-2ea44f)
![Built](https://img.shields.io/badge/Hardware-not%20built%20yet-orange)

<img src="docs/images/s3-3d.png" alt="ESP32-S3 Datalogger, 3D view from KiCad" width="860">

</div>

> [!CAUTION]
> **These boards carry 230 V mains, which can kill.** The mains side was designed and checked on a computer only. No board has been built or tested. **A qualified person must check the mains side, the finished board and its case before it is ever connected to the mains.** For all firmware work, use the 5 V jack and leave the mains terminal empty.

## Contents

[The three boards](#the-three-boards) · [Features](#features) · [Block diagram](#block-diagram) · [Power](#power) · [Connectors](#connectors) · [Pin map](#pin-map) · [Silkscreen and layout](#silkscreen-and-layout) · [Order and build](#order-and-build) · [What was fixed in 2.0](#what-was-fixed-in-revision-20) · [Checks](#checks) · [Enclosures](#enclosures) · [Repository layout](#repository-layout)

## The three boards

All three have the same outline, connectors, circuits and mounting holes. Only the processor module and the pins wired to it differ.

| | ESP32 | ESP32-S3 | ESP32-S3-MINI |
| :-- | :-: | :-: | :-: |
| | <img src="docs/images/esp32-top.png" width="260" alt="ESP32 Datalogger, top"> | <img src="docs/images/s3-top.png" width="260" alt="ESP32-S3 Datalogger, top"> | <img src="docs/images/mini-top.png" width="260" alt="ESP32-S3-MINI Datalogger, top"> |
| **Module** | ESP32-WROOM-32E-N4 | ESP32-S3-WROOM-1-N8 | ESP32-S3-MINI-1-N8 |
| **Processor** | 2 x LX6, 240 MHz | 2 x LX7, 240 MHz | 2 x LX7, 240 MHz |
| **Flash** | 4 MB | 8 MB | 8 MB |
| **Radio** | Wi-Fi 4, Bluetooth and BLE 4.2 | Wi-Fi 4, BLE 5 | Wi-Fi 4, BLE 5 |
| **Native USB** | no | on the header (D-, D+) | on the header (D-, D+) |
| **Spare pins on the header** | 4 | 12 | 12 |
| **Project folder** | [`ESP32-DEVKIT-DATALOGGER`](ESP32-DEVKIT-DATALOGGER) | [`ESP32-S3-DEVKIT-DATALOGGER`](ESP32-S3-DEVKIT-DATALOGGER) | [`ESP32-S3-MINI-DEVKIT-DATALOGGER`](ESP32-S3-MINI-DEVKIT-DATALOGGER) |
| **Schematic** | [PDF](ESP32-DEVKIT-DATALOGGER/fab/datalogger-esp32-schematic.pdf) | [PDF](ESP32-S3-DEVKIT-DATALOGGER/fab/datalogger-s3-schematic.pdf) | [PDF](ESP32-S3-MINI-DEVKIT-DATALOGGER/fab/datalogger-mini-schematic.pdf) |

**Which one?** Take the ESP32-S3 for new work: it has more free pins and native USB. Take the MINI for the same thing with a smaller module, and the ESP32 if your firmware needs classic Bluetooth.

## Features

- **3 x RS-485**, each with its own transmit, receive and direction pin, surge clamp and termination jumper, on RJ45 and on a 3-pin header
- **2 x CAN**: CAN 1 is electrically isolated and uses the CANopen RJ45 pinout, CAN 2 is a plain port on a 3-pin header
- **microSD** card on SPI, with a pull-up on every data line
- **I2C sockets** for an OLED display, a BME680 and an MPU6050
- **230 V mains or 5 V DC**, both can be plugged in at once
- **2 x 16 GPIO header** with every pin named on both sides of the board
- **Automatic programming** with a 3.3 V USB serial adapter, plus RESET and BOOT buttons
- 120 x 100 mm, two layers, all parts on the top side, four M3 holes

## Block diagram

```mermaid
flowchart LR
    AC["230 V AC<br/>J501"] --> F1["Fuse T500mA<br/>NTC, varistor, X2,<br/>choke"] --> HLK["HLK-5M05<br/>isolated 5 V"] --> D1["Ideal diode"]
    DC["5 V DC jack<br/>J502"] --> F2["2 A resettable fuse<br/>TVS, eFuse"] --> D2["Ideal diode"]
    PG["Programmer 5 V<br/>J202"] --> D3["Ideal diode"]
    D1 --> V5(("5 V"))
    D2 --> V5
    D3 --> V5
    V5 --> LDO["AMS1117"] --> V3(("3.3 V"))
    V5 --> ISO["B0505S<br/>isolated 5 V"]
    V3 --> MCU["ESP32 module"]
    MCU <--> RS["3 x RS-485<br/>THVD1410"]
    MCU <--> C1["CAN 1, isolated<br/>ISO1050"]
    ISO --> C1
    MCU <--> C2["CAN 2<br/>TJA1051T/3"]
    MCU <--> SD["microSD"]
    MCU <--> I2C["OLED, BME680,<br/>MPU6050"]
```

## Power

| Input | Connector | Protection |
| :-- | :-- | :-- |
| 230 V AC | J501 screw terminal, left edge | T500mA 250 V fuse first in the live wire, inrush limiter, 10D561K varistor, X2 capacitor with bleeder, 10 mH choke, HLK-5M05 isolated module (5 V, 1 A) |
| 5 V DC, centre positive | J502, 5.5 x 2.1 mm jack | 2 A resettable fuse, TVS diode, TPS25200 eFuse: about 2 A limit, cuts off a wrong adapter such as 12 V |
| 5 V from the programmer | J202 | ideal diode, so it never feeds back into your PC |

Three ideal diodes join the inputs, so they can be connected together and none feeds another. J502 takes **5 V only**: a higher voltage does not power the board.

The mains side sits at the left edge behind an 8 mm strip without copper that runs across the whole board. Only the HLK-5M05 crosses it. The boards have no earth connection, so they need a **plastic case**.

![Mains and power schematic](docs/images/schematic-power.png)

## Connectors

| Ref | What | Pins |
| :-- | :-- | :-- |
| J301, J302, J303 | RS-485 1 to 3, RJ45 | 1 and 8 = B, 2 and 7 = A, 3 and 6 = ground |
| J304, J305, J306 | RS-485 1 to 3, 3-pin KK | A, B, G |
| J401 | CAN 1, isolated, RJ45 (CiA 303-1) | 1 = H, 2 = L, 3 and 7 = isolated ground |
| J402 | CAN 2, 3-pin KK | H, L, G |
| J202 | Programming, 3.3 V levels | DTR, TX, RX, 5V, RTS, G |
| J201 | External reset button | EN, G |
| J203 | OLED | G, 3V3, SCL, SDA |
| J204, J206 | BME680, MPU6050 | 3V3, G, SCL, SDA |
| J205 | microSD | |
| J207 | GPIO, 2 x 16 | see below |

> [!IMPORTANT]
> The RJ45 jacks are **not Ethernet**. Never plug them into a network switch. Sensor modules come with different pin orders, so compare the names on the board with your module first. Fit a TERM jumper only on the boards at the two ends of a cable.

## Pin map

| Function | ESP32 | ESP32-S3 and ESP32-S3-MINI |
| :-- | :-- | :-- |
| RS-485 1: TX, RX, DE | IO27, IO34, IO26 | IO17, IO18, IO16 |
| RS-485 2: TX, RX, DE | IO13, IO35, IO12 | IO21, IO47, IO45 |
| RS-485 3: TX, RX, DE | IO4, IO36, IO2 | IO48, IO14, IO46 |
| CAN 1 (isolated): TX, RX | IO17, IO16 | IO39, IO40 |
| CAN 2: TX, RX | IO15, IO39 | IO41, IO42 |
| microSD: CS, MOSI, SCK, MISO | IO5, IO23, IO18, IO19 | IO10, IO11, IO12, IO13 |
| I2C: SDA, SCL | IO21, IO22 | IO8, IO9 |
| Serial console: TX, RX | IO1, IO3 | IO43, IO44 |
| USB: D-, D+ | none | IO19, IO20 |
| BOOT button | IO0 | IO0 |

Pull a DE pin high to send, low to receive. The ESP32 and ESP32-S3 have **one CAN controller**, so the firmware uses CAN 1 or CAN 2, not both at once. They have three UARTs: with all three RS-485 ports in use, print logs over USB (S3 boards) or share UART 0.

<details>
<summary><b>GPIO header J207, all 32 pins</b></summary>

Pin 1 is at the arrow. Odd pins are the lower row, even pins the upper row.

| Pins | ESP32 | ESP32-S3 and MINI |
| :-: | :-- | :-- |
| 1, 2 | 5V, 5V | 5V, 5V |
| 3, 4 | GND, GND | GND, GND |
| 5, 6 | 3V3, 3V3 | 3V3, 3V3 |
| 7, 8 | EN, IO0 | EN, IO0 |
| 9, 10 | TX, RX | TX, RX |
| 11, 12 | SDA, SCL | SDA, SCL |
| 13, 14 | SCK, MISO | SCK, MISO |
| 15, 16 | MOSI, CS | MOSI, CS |
| 17, 18 | IO32, IO33 | D-, D+ |
| 19, 20 | IO25, IO14 | IO4, IO5 |
| 21, 22 | IO34, IO27 | IO6, IO7 |
| 23, 24 | IO35, IO13 | IO15, IO3 |
| 25, 26 | IO39, IO15 | IO1, IO2 |
| 27, 28 | IO36, IO4 | IO35, IO36 |
| 29, 30 | IO16, IO17 | IO37, IO38 |
| 31, 32 | GND, GND | GND, GND |

- **ESP32:** IO14, IO25, IO32 and IO33 are free. The other numbered pins also go to a CAN or RS-485 chip. IO2 and IO12 must be low at power up, and the board holds them low.
- **ESP32-S3 and MINI:** IO1 to IO7, IO15 and IO35 to IO38 are free. IO3 has a boot role. With a module that has octal PSRAM (R8 or R16), leave IO35, IO36 and IO37 open.

</details>

## Silkscreen and layout

| Top | Bottom |
| :-: | :-: |
| <img src="docs/images/s3-top.png" width="430" alt="Top side with silkscreen"> | <img src="docs/images/s3-bottom.png" width="430" alt="Bottom side with silkscreen"> |

- A border line runs round every board on both sides, with rounded corners, and opens where a connector or the antenna crosses it.
- Each bus has its own frame and title. Every connector pin is named on the top and on the bottom.
- Two dashed lines mark the mains strip, with a warning on both sides.
- The module antenna hangs free in a notch at the top right corner.
- Part numbers that did not fit are on the assembly drawing in each `fab` folder.

## Order and build

Everything a board house needs is in the `fab` folder of each board.

| File | Use |
| :-- | :-- |
| `*-gerbers.zip` | upload this to order the bare board |
| `bom.csv` | parts list with maker part numbers |
| `positions.csv` | part positions for machine assembly |
| `*-assembly.pdf`, `*-schematic.pdf` | drawings for building and fault finding |
| `*.step` | 3D model of the whole board |

**Board settings:** 2 layers, 1.6 mm FR-4, 1 oz copper, any colour. The smallest track is 0.25 mm, the smallest gap 0.2 mm and the smallest hole 0.3 mm, so standard service is enough.

**First power up**

1. Build the low voltage side and leave F501 out.
2. Power J502 from a bench supply at 5 V with the current limit at 500 mA. Check 5 V at TP501 and 3.3 V at TP502.
3. Connect a 3.3 V USB serial adapter to J202 and load the firmware.
4. Have a qualified person check the mains side before F501 goes in.

**Before you order:** check stock, and hold the real RJ45 jacks, mains terminal, choke and DC jack against a 1:1 print of the assembly drawing. Check the choke FL501 with a meter before you fit it: pins 1 and 2 must be one winding, pins 3 and 4 the other. This was read from drawings and not confirmed by the maker's text.

## What was fixed in revision 2.0

The first version had its parts placed but nothing connected, and the checks showed 60 to 110 errors on each board. All of the points below are fixed on all three boards.

<details open>
<summary><b>Safety and power</b></summary>

| Problem in the first version | Now |
| :-- | :-- |
| No fuse on the mains input, and the X2 capacitor stayed charged after unplugging | T500mA fuse first in the live wire, two 1 MΩ bleeder resistors |
| No spacing rules or gap between mains and low voltage | 8 mm strip across the board, checked by rule and by a separate calculation |
| Choke named 10 mH, but its part number was a 2.2 mH type | Würth 744821110, 10 mH |
| Mains module and DC jack outputs tied straight together | Ideal diodes, both can be plugged in |
| DC jack without any protection | Resettable fuse, TVS diode and eFuse |
| Isolated converter without capacitors or minimum load | Both added |

</details>

<details open>
<summary><b>CAN and RS-485</b></summary>

| Problem in the first version | Now |
| :-- | :-- |
| CAN chips sat on a net named `+3.3V` while the supply was `+3V3`, so they had no power | One 3.3 V net |
| Isolated and plain CAN shared the same wires, which removed the isolation | Two separate ports, 6 mm apart except at the converter's own pins |
| TJA1051T supplied with 3.3 V (it needs 4.5 V or more), S pin open | TJA1051T/3 with 5 V supply and 3.3 V logic |
| CAN RJ45 connected to nothing | Wired to the CANopen standard |
| Three RS-485 receiver outputs tied together | Own transmit, receive and direction pins for each port |
| Direction pins never reached the processor | Connected, held in receive at power up |
| 5 V and 3.3 V transceivers mixed on one supply, putting 5 V on 3.3 V pins | Three equal 3.3 V transceivers |
| Termination always on | Jumper on each port |
| Bus connectors without ground | Ground on every one |

</details>

<details open>
<summary><b>Processor, memory card and board</b></summary>

| Problem in the first version | Now |
| :-- | :-- |
| EN pin without a pull-up, reset button behind an open jumper, and a jumper that could put 5 V on EN | 10 kΩ and 1 µF on EN, button connected, jumper removed |
| `RST` net was really the BOOT pin | Named correctly |
| Card select on IO45, the flash voltage pin | Moved to IO10 on the S3 boards |
| USB D+ and D- swapped | Corrected |
| Card socket and headers without footprints, no pull-ups on the card | Real parts, all pull-ups fitted |
| 4066 switch connected to nothing | Removed |
| On the ESP32 board, many signals led nowhere | Every signal connected |
| The MINI board used a renamed WROOM-1 with a footprint that does not exist | Real ESP32-S3-MINI-1 |
| Button footprint did not match the named part | Omron B3FS with its own footprint |
| No outline, mounting holes or antenna space | 120 x 100 mm, four M3 holes, antenna notch |
| No copper tracks at all | Fully routed, ground on both sides |

</details>

## Checks

| Check | ESP32 | ESP32-S3 | ESP32-S3-MINI |
| :-- | :-: | :-: | :-: |
| KiCad circuit check (ERC) | 0 errors | 0 errors | 0 errors |
| KiCad layout check (DRC), with circuit comparison | 0 errors | 0 errors | 0 errors |
| Unconnected pins | 0 | 0 | 0 |
| Mains copper to low voltage copper | 8.4 mm | 8.4 mm | 8.4 mm |
| Live to neutral copper after the fuse | 3.8 mm | 3.8 mm | 3.8 mm |
| Mains copper to board edge | 5.3 mm | 5.3 mm | 5.3 mm |
| Track pieces, vias | 2287, 326 | 2497, 376 | 2432, 378 |

Every module pin and header label was also compared with the module's pin table by a separate script.

**Not checked:** nothing has been built, measured or tested for heat, radio range, interference or electrical safety. These distances are design values and not a safety approval. The isolation of CAN 1 protects against ground differences on the bus. It is not mains isolation, because the converter's pins are only 2.54 mm apart.

## Enclosures

A 3D printable case fits all three boards, with a closed-off 230 V end of its own. It measures 151 x 107 x 33 mm.

| | |
| :-: | :-: |
| <img src="docs/images/case-closed.png" width="430" alt="Case, closed"> | <img src="docs/images/case-open.png" width="430" alt="Case, taken apart"> |
| <img src="docs/images/case-lid.png" width="430" alt="Lid from above"> | <img src="docs/images/case-base.png" width="430" alt="Board in the base"> |

- **230 V end:** cable gland, separate wiring space, a wall along the isolation gap, no openings
- **From outside:** all RJ45 and 3-pin ports, DC jack, microSD card, RESET, BOOT and the power light
- **Header cover:** one screw gives access to the GPIO, programming and sensor headers

STL, STEP and [FreeCAD](enclosure/freecad) files, print settings, the parts to buy and the assembly steps are in [`enclosure/`](enclosure/README.md).

> [!CAUTION]
> The case has never been printed. A qualified person must check it, with the board in it, before the mains is connected.

## Repository layout

```text
├── ESP32-DEVKIT-DATALOGGER/          ESP32 board
├── ESP32-S3-DEVKIT-DATALOGGER/       ESP32-S3 board
├── ESP32-S3-MINI-DEVKIT-DATALOGGER/  ESP32-S3-MINI board
│   ├── *.kicad_pro, *.kicad_sch, *.kicad_pcb, *.kicad_dru
│   ├── libs/          symbols, footprints and 3D models used by the board
│   ├── fab/           gerbers, parts list, positions, PDFs, STEP model
│   └── Components/    libraries of the first version, no longer used
├── docs/              pictures and mechanical data
├── enclosure/         printable case: STL, STEP, FreeCAD and the source
└── SECURITY.md        safety notes and how to report a problem
```

Open the `.kicad_pro` file of a board in [KiCad 10](https://www.kicad.org/) or newer. All special parts are in the project, so nothing else has to be installed. Tools > Design Rules Checker also runs the mains spacing rules from the `.kicad_dru` file.

```bash
git clone https://github.com/Zektopic/ESP32S3-mini-DATALOGGER.git
```

This repository holds hardware only. Firmware can be written with [ESP-IDF](https://github.com/espressif/esp-idf) or [Arduino](https://github.com/espressif/arduino-esp32).

## Contributing

Pull requests are welcome. Run ERC and DRC before you send one, and leave out KiCad lock, backup and cache files.

## Security and licence

Please report electrical safety problems privately, as described in [`SECURITY.md`](SECURITY.md). There is no licence file yet, so ask the owner before you reuse the designs.
