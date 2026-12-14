# ESP32 / ESP32-S3 Mini Datalogger (KiCad 8.0 Hardware Designs)

![KiCad 8.0](https://img.shields.io/badge/KiCad-8.0-314CB0?logo=kicad&logoColor=white)
![Platform](https://img.shields.io/badge/MCU-ESP32%20%7C%20ESP32--S3-E7352C?logo=espressif&logoColor=white)
![Status](https://img.shields.io/badge/PCB%20Status-Pre--Routing%20WIP-yellow)

## Overview

This repository contains **KiCad 8.0** hardware schematics, component libraries, and PCB layouts for three industrial datalogger board variants built around Espressif's **ESP32**, **ESP32-S3**, and **ESP32-S3-MINI** modules. Each variant combines a microcontroller carrier with isolated and non-isolated industrial communication buses (**RS-485** and **CAN**), local **MicroSD** storage, expansion headers for I2C sensors and OLED displays, and a dual-input power stage supporting **230V AC mains** or **DC barrel jack** input.

> [!NOTE]
> **Repository Scope & Current Status:** This repository currently contains **hardware design files only** (no firmware source code is committed yet). All three 2-layer `.kicad_pcb` files currently have footprints imported (`117–123` footprints) with **0 routed copper segments / vias** — trace routing, DRC, and mains clearance verification must be completed prior to PCB fabrication.

---

## Electrical & High-Voltage Safety Warning

> [!CAUTION]
> **LETHAL MAINS VOLTAGE PRESENT:** The `power_module.kicad_sch` sheet includes a **230V AC mains input** (`J501`, 7.62 mm 2-pin screw terminal) feeding an EMI/surge front-end (`RV501` 10D561 varistor, `TH501` thermistor, `C502` 0.1 µF / 250 VAC capacitor, `FL501` 10 mH common-mode choke) and an `HLK-5M05` AC-DC module (`PS502`).
>
> - **Do not fabricate or energize** any PCB from these files until full PCB routing, creepage/clearance rules (IEC 62368-1 / IPC-2221), protective fusing, and enclosure insulation have been independently reviewed and verified.
> - Never touch the board or attach a USB/UART programmer while mains AC power is connected unless verified galvanic isolation is in place.
> - Use the low-voltage DC barrel jack (`J502`) and a current-limited bench power supply during initial bring-up and firmware development.

---

## Board Variants & Directory Structure

```text
ESP32S3-mini-DATALOGGER/
├── ESP32-DEVKIT-DATALOGGER/           # ESP32-WROOM-32E variant
│   ├── ESp32-DEVKIT-DATALOGGER.kicad_pro
│   ├── ESp32-DEVKIT-DATALOGGER.kicad_sch
│   ├── ESp32-DEVKIT-DATALOGGER.kicad_pcb
│   ├── wireless_module.kicad_sch
│   ├── power_module.kicad_sch
│   ├── rs485module.kicad_sch
│   ├── can_module.kicad_sch
│   └── Components/                    # Local KiCad symbols, footprints & STEP 3D models
├── ESP32-S3-DEVKIT-DATALOGGER/        # ESP32-S3-WROOM-1 variant
│   ├── ESp32-DEVKIT-DATALOGGER.kicad_pro
│   ├── ESp32-DEVKIT-DATALOGGER.kicad_sch
│   ├── ESp32-DEVKIT-DATALOGGER.kicad_pcb
│   ├── wireless_module.kicad_sch
│   ├── power_module.kicad_sch
│   ├── rs485module.kicad_sch
│   ├── can_module.kicad_sch
│   └── Components/
├── ESP32-S3-MINI-DEVKIT-DATALOGGER/   # ESP32-S3-MINI variant
│   ├── ESP32-S3-MINI-DEVKIT-DATALOGGER.kicad_pro
│   ├── ESP32-S3-MINI-DEVKIT-DATALOGGER.kicad_sch
│   ├── ESP32-S3-MINI-DEVKIT-DATALOGGER.kicad_pcb
│   ├── wireless_module.kicad_sch
│   ├── power_module.kicad_sch
│   ├── rs485module.kicad_sch
│   ├── can_module.kicad_sch
│   └── Components/
├── README.md
└── SECURITY.md
```

| Directory | KiCad Project File | MCU Module (Schematic) | PCB Layers | PCB Footprints | Routing Status |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `ESP32-DEVKIT-DATALOGGER` | `ESp32-DEVKIT-DATALOGGER.kicad_pro` | `ESP32-WROOM-32E` (`U203`) | 2 (`F.Cu`, `B.Cu`) | 123 | Pre-routing (0 traces) |
| `ESP32-S3-DEVKIT-DATALOGGER` | `ESp32-DEVKIT-DATALOGGER.kicad_pro` | `ESP32-S3-WROOM-1` (`U201`) | 2 (`F.Cu`, `B.Cu`) | 117 | Pre-routing (0 traces) |
| `ESP32-S3-MINI-DEVKIT-DATALOGGER` | `ESP32-S3-MINI-DEVKIT-DATALOGGER.kicad_pro` | `ESP32-S3-MINI-S3-WROOM-1` (`U201`) | 2 (`F.Cu`, `B.Cu`) | 117 | Pre-routing (0 traces) |

---

## Hardware Architecture

### Power Distribution Block Diagram

```text
  Mains Input (230V AC, J501) ─► [RV501 / TH501 / C502 / FL501] ─► [HLK-5M05 (PS502)] ─┐
                                                                                        ├─► [5V Bus]
  DC Barrel Jack (J502) ────────────────────────────────────────────────────────────────┘      │
                                                                                               ├──► [AMS1117-3.3 (U501)] ─► 3.3V (ESP32 / SD / Sensors)
                                                                                               └──► [B0505S-1WR3 (PS501)] ─► Isolated 5V (CAN / RS-485)
```

### Schematic Sheets & Key Components (Verified BOM Summary)

All three variants share the same 4-sheet hierarchical schematic structure:

| Schematic Sheet | Subsystem | Verified Key Components |
| :--- | :--- | :--- |
| `wireless_module.kicad_sch` | MCU, Storage, Control & Expansion | ESP32 / ESP32-S3 module (`U201` / `U203`), `4066` quad bilateral switch (`U202`), `MMBT3904` auto-reset/boot transistors (`Q201`, `Q202`), `Micro_SD_Card` slot (`J205`), Omron `B3FS` tactile switches (`SW201`, `SW202`), expansion headers (`J201`–`J207`), solder jumpers (`JP201`–`JP206`), test points (`TP201`–`TP234`) |
| `power_module.kicad_sch` | AC/DC Input, Regulation & Isolation | `HLK-5M05` AC-DC 5V module (`PS502`), `B0505S-1WR3` 5V-to-5V 1W isolated DC-DC (`PS501`), `AMS1117-3.3` 3.3V LDO (`U501`), `10D561` MOV (`RV501`), NTC thermistor (`TH501`), `10mH` EMI choke (`FL501`), `0.1µF/250VAC` cap (`C502`), 7.62 mm screw terminal (`J501`), DC barrel jack (`J502`), red status LED (`D501`) |
| `rs485module.kicad_sch` | 3-Channel RS-485 Interface | `MAX485E` (`U301`, `U303`), `MAX3486` (`U302`), `SM712_SOT23` TVS surge diodes (`D301`–`D303`), `120Ω` termination resistors (`R307`, `R318`, `R321`), `RJ45` jacks (`J301`–`J303`), 2-pin sockets (`J304`–`J306`) |
| `can_module.kicad_sch` | Dual CAN Bus Interface | `ISO1050DUB` isolated CAN transceiver (`U401`), `TJA1051T` CAN transceiver (`U402`), `SM712_SOT23` TVS diode (`D401`), `120Ω` termination resistors (`R401`–`R403`), solder jumpers (`JP401`, `JP402`), `RJ45` (`J401`), 2-pin socket (`J402`) |

### Bundled Custom Libraries

Each variant includes project-relative (`${KIPRJMOD}`) symbol, footprint, and 3D STEP libraries under `Components/`:
- **`B0505S-1WR3`**: Symbol (`B0505S-1WR3.kicad_sym`), footprint (`CONV_B0505S-1WR3.kicad_mod`), and 3D STEP model (`B0505S-1WR3.step`).
- **`MMDT2227-7-F`**: Symbol and footprint library under `Components/LIB_MMDT2227-7-F/`.

> [!NOTE]
> Schematics also reference symbols originally sourced from external libraries (`SamacSys_Parts:HLK-5M05`, `PCM_4ms_Connector`, and `PCM_4ms_Resistor`). Symbols are cached inside the `.kicad_sch` files so schematics open directly in KiCad 8.0, though updating footprints from library requires those third-party libraries to be installed in KiCad's Plugin and Content Manager (PCM) or global library table.

---

## Target Peripherals & Planned Software Capabilities

The board expansion headers and interfaces are designed to support:

- **I2C Sensors & Display**:
  - **MPU6050** — Accelerometer and gyroscope for tilt/vibration sensing (`Adafruit_MPU6050`).
  - **BME680** — Temperature, humidity, barometric pressure, and air quality (`Adafruit_BME680`).
  - **OLED Display** — Real-time sensor readings and diagnostic status (`Adafruit_SSD1306`).
- **Industrial Communication**:
  - **RS-485** (3 channels via `MAX485E` / `MAX3486`), **CAN** (isolated `ISO1050DUB` + `TJA1051T`), and UART/RS-232 expansion.
- **Local Storage**:
  - **MicroSD Card** (`J205`) for FAT32 CSV data logging.
- **Recommended Firmware Toolchains** (for developing firmware on this hardware):
  - [ESP-IDF](https://github.com/espressif/esp-idf) or [Arduino IDE](https://www.arduino.cc/) with ESP32 board support.

---

## Opening the Designs in KiCad 8.0

### Prerequisites
- [KiCad 8.0](https://www.kicad.org/) or newer.

### Quick Start
1. Clone the repository:
   ```bash
   git clone https://github.com/Zektopic/ESP32S3-mini-DATALOGGER.git
   cd ESP32S3-mini-DATALOGGER
   ```
2. Launch **KiCad 8.0** and open the `.kicad_pro` file for your target variant:
   - `ESP32-DEVKIT-DATALOGGER/ESp32-DEVKIT-DATALOGGER.kicad_pro`
   - `ESP32-S3-DEVKIT-DATALOGGER/ESp32-DEVKIT-DATALOGGER.kicad_pro`
   - `ESP32-S3-MINI-DEVKIT-DATALOGGER/ESP32-S3-MINI-DEVKIT-DATALOGGER.kicad_pro`
3. Open the **Schematic Editor** to inspect the root sheet and its four hierarchical sub-sheets (`wireless_module`, `power_module`, `rs485module`, `can_module`).
4. Run **ERC** (Electrical Rules Check) in the Schematic Editor and complete layout routing + **DRC** (Design Rules Check) in the **PCB Editor** before exporting Gerbers or BOM files.

---

## Troubleshooting

1. **Missing Footprint/Symbol Warnings in KiCad**:
   - Ensure you open the `.kicad_pro` project file (not an individual `.kicad_sch` standalone) so `${KIPRJMOD}` resolves `sym-lib-table` and `fp-lib-table`.
2. **No Display on OLED (during bring-up)**:
   - Verify I2C `SDA`/`SCL` pull-ups, wiring, and device I2C address (`0x3C` / `0x3D`).
3. **No Data on MicroSD Card**:
   - Confirm the MicroSD card is formatted as FAT32 and verify SPI chip-select and power rail (`3.3V`).
4. **RS-485 / CAN Communication Issues**:
   - Verify baud rate, differential polarity (`A`/`B`, `CANH`/`CANL`), `120Ω` bus termination resistors, and isolated `5V` rail from `B0505S-1WR3` (`PS501`).

---

## Contributing

Contributions (routing improvements, ERC/DRC fixes, BOM updates, and firmware) are welcome via pull requests. Please avoid committing KiCad temporary lock files (`*.lck`), autosaves (`#auto_saved_files#`), or local cache files (`fp-info-cache`).

---

## Security

See [`SECURITY.md`](SECURITY.md) for electrical safety notes and private vulnerability reporting. Do not open public issues for security vulnerabilities or critical safety defects.

---

## License

No `LICENSE` file is currently included in this repository. Please contact the repository owner before using these hardware designs in commercial or redistributed products.
