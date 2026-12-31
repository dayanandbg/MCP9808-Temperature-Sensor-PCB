# Prototype bring-up and verification

## Pre-fabrication

- Open the native project in KiCad; inspect schematic connections against `netlist.csv` and verify ERC/DRC, including the schematic-to-PCB comparison.
- Confirm MSOP-8 pin numbering, 0.65 mm pitch and land pattern against the exact MCP9808-E/MS package drawing. Confirm the resistor/capacitor and header land patterns against actual purchased parts.
- Inspect solder mask webs, silk clearance, annular rings, drill sizes and manufacturer capabilities. Review Gerbers and plated/non-plated drill files in GerbView. Do not order from an unverified design.
- Verify mounting hole clearance to enclosure and ensure sensor end is away from a warm host or direct airflow from fans if measuring ambient temperature.

## Assembly and low-voltage test

Use appropriate supervised electronics lab practices for soldering and testing. Disconnect power before wiring.

1. Inspect orientation of U1 (pin 1 marker aligned with board marker); inspect joints for bridges. Check continuity of GND, VDD and the I²C connections with power off. Confirm no VDD/GND short.
2. Connect GND, SDA, SCL and regulated 3.3 V to the host. Leave ALERT unconnected for the basic demo.
3. Run the I²C scan or supplied firmware. Expected address: `0x18`.
4. Read manufacturer ID register `0x06` (expected `0x0054`) and device ID register `0x07` (upper byte expected `0x04`).
5. Read ambient temperature register `0x05`, mask status bits and sign-extend the 13-bit temperature value. Divide by 16 to obtain °C. Allow at least 250 ms typical for full-resolution conversions; examples poll at 1 second.
6. Compare to a suitable reference thermometer after thermal equilibrium; log reference temperature, sensor temperature, difference, ambient conditions and uncertainty. Do not interpret the IC accuracy rating as a guaranteed board-level result.
7. Optional: verify ALERT with a host GPIO and a non-critical threshold in a normal temperature range. No high-temperature exposure is required for a basic test.

## Test record (fill in after testing)

| Check | Expected | Actual | Result |
|---|---|---|---|
| KiCad ERC | Zero configured violations | 0 | Pass |
| KiCad DRC + schematic parity | Zero violations and unconnected pads | 0 / 0 / 0 parity | Pass |
| VDD–GND short | None | Pending | Pending |
| I2C address | 0x18 | Pending | Pending |
| Manufacturer ID | 0x0054 | Pending | Pending |
| Device ID high byte | 0x04 | Pending | Pending |
| Ambient measurement | Plausible and compared with reference | Pending | Pending |

No physical or firmware-on-hardware tests have been performed.
