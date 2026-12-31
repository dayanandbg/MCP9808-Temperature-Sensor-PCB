# Temperature Sensor PCB — MCP9808

![Revision](https://img.shields.io/badge/revision-A-informational) ![Status](https://img.shields.io/badge/status-prototype%20design-yellow)

A compact, two-layer KiCad breakout board for the Microchip MCP9808 precision digital temperature sensor. Designed for a regulated 3.3 V microcontroller host (RP2040, ESP32, STM32 or similar) over I²C. The board has no onboard MCU or regulator.

![KiCad 3D view of bare PCB](docs/pcb-preview.png)

*Native KiCad 10.0.8 rendering of the bare PCB, not a photograph. Component 3D models are not assigned. See [front copper and silkscreen](docs/pcb-front.svg), [bottom copper](docs/pcb-back.svg), and [schematic PDF](docs/schematic.pdf).*

## Specifications

| Parameter | Design |
|---|---|
| Sensor | MCP9808-E/MS, MSOP-8, 0.65 mm pitch |
| Host supply | Regulated 3.3 V only for this board |
| Interface | I²C, 100 kHz recommended for initial tests |
| 7-bit I²C address | `0x18` (A2/A1/A0 tied to ground) |
| Sensor operating range | −40 to +125 °C (IC rating, not a qualified board range) |
| IC accuracy | ±0.5 °C maximum from −20 to +100 °C per datasheet |
| Resolution | 0.0625 °C at power-up default; not the same as accuracy |
| Board size | 32 × 22 mm |
| PCB stack | 2 copper layers, nominal 1.6 mm FR-4; 1 oz copper suggested |
| Mounting | Two 2.2 mm non-plated holes for M2 hardware |
| Assembly | Top-side SMD components and through-hole header |

## Circuit architecture

- U1: digital sensor; SDA, SCL and open-drain ALERT exposed to host.
- R1–R3: 4.7 kΩ pull-ups to VDD; R1 = SDA, R2 = SCL, R3 = ALERT.
- C1: 100 nF ceramic decoupling, physically adjacent to U1.
- A0, A1 and A2 are permanently grounded; no address jumpers.
- A short interconnected ground route between U1 ground pads and the host provides a local ground reference. There is no full ground pour, regulator, ESD protector or level shifter. Keep leads short and avoid heat sources for ambient measurements.

## Header J1

Pin 1 has a square pad. Viewed from the top, header pins go from top to bottom.

| Pin | Signal | Host connection |
|---|---|---|
| 1 | SDA | I²C data |
| 2 | SCL | I²C clock |
| 3 | ALERT (ALT on silk) | Optional GPIO input; leave unconnected if unused |
| 4 | GND | Common ground |
| 5 | VDD (3V3 on silk) | Regulated 3.3 V |

Do not connect the board to mains, an unregulated source, or a 5 V logic bus. If the host already has strong pull-ups, evaluate the equivalent resistance and bus capacitance before fitting R1/R2.

## Open the project

1. Install [KiCad](https://www.kicad.org/download/) (version 8 or newer recommended; files use KiCad 7-era syntax).
2. Keep the entire `hardware/` directory intact and open `hardware/TemperatureSensor.kicad_pro`.
3. Open the schematic editor and PCB editor. Project-local symbol and footprint libraries are included; no third-party library download is required.
4. Run **Electrical Rules Checker** and **Design Rules Checker**, review footprint dimensions against the component datasheet, and resolve any errors. Review schematic/PCB parity, silk and mask before fabrication.
5. Generate Gerber and drill files from KiCad after validation. Alternatively run `python scripts/kicad_export.py` with KiCad CLI 8+ available on PATH.

## Repository contents

```text
hardware/                Native KiCad project, schematic, PCB and libraries
  TemperatureSensor.kicad_pro
  TemperatureSensor.kicad_sch
  TemperatureSensor.kicad_pcb
  TempSensor.kicad_sym
  TempSensor.pretty/     Local footprints
  sym-lib-table
  fp-lib-table
manufacturing/           BOM, nominal placement data, export instructions
docs/                    Native layout previews, schematic, validation reports, netlist and test plan
firmware/Arduino/         Wire library example (no extra libraries)
firmware/MicroPython/     RP2040 example
scripts/                 Reproducible CAD generator, CLI export and checks
.github/workflows/       Optional GitHub Actions KiCad validation/export
```

## Verification status — design validation (2026-12-31)

| Check | Result |
|---|---|
| Native KiCad 10.0.8 schematic ERC | 0 violations (configured checks) |
| Native PCB DRC including schematic parity | 0 violations, 0 unconnected pads, 0 footprint parity errors |
| Native manufacturing export | Seven Gerber layers, separate plated/non-plated Excellon drill files, placement CSV, schematic PDF and netlist |
| Source-structure and pin mapping | 10 CAD/library files parsed; 21 electrical pad mappings agree |
| Host decoder tests | 7 input vectors each for Arduino C++ and MicroPython decode functions; both passed |
| Fabrication and physical bring-up | Not performed |

The initial native check found six layout warnings and 22 schematic-parity warnings. Removed the unused ground stub; enlarged the five pin labels to 0.8 mm; aligned PCB net names and the sensor datasheet field with the schematic. Re-ran ERC and DRC including parity. No warnings or errors remained for enabled checks. The [native ERC](docs/erc.rpt) and [native DRC](docs/drc.rpt) include ignored/default checks and exact scope. Previous modeled geometry results are retained as historical material in `docs/legacy/`; they are not validation of the changed layout. The source generator was updated to match the revised CAD but its optional Shapely-based plotting/check stage was unavailable in the current environment.

The included [exports](manufacturing/kicad-export/) are design outputs, not a release for manufacturing. Inspect the exact package dimensions, Gerbers and plated/non-plated drill files in GerbView, and confirm manufacturer capabilities before ordering. There is no fabricated board, on-hardware firmware test, calibration or measured temperature result yet. The host tests cover the decoder functions, not full firmware, bus electrical performance or sensor accuracy.

See [bring-up plan](docs/bring-up.md) and [host decoder test results](docs/decoder-test.txt).

## References

- [Microchip MCP9808 product page](https://www.microchip.com/en-us/product/MCP9808)
- [MCP9808 data sheet DS20005095B](https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/DataSheets/MCP9808-0.5C-Maximum-Accuracy-Digital-Temperature-Sensor-Data-Sheet-DS20005095B.pdf) (pinout, address, package, thermal considerations and temperature register)

## License

No license has been chosen on the repository owner's behalf. Select a hardware/software license before public distribution if you intend to grant reuse rights.
