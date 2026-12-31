# Manufacturing data

The included BOM and nominal placement CSV are preliminary engineering data. Mounting holes do not require components. All SMD parts are on the top side. The header is through-hole and typically hand-assembled.

**KiCad 10.0.8 exports are included** in `kicad-export/`: seven Gerber layers, PTH and NPTH Excellon drill files, a drill report, a position CSV and schematic PDF/netlist. Both ERC and DRC including schematic parity completed with zero reported violations for the configured checks. Reproduce with `python scripts/kicad_export.py`. The files are not qualified for fabrication until viewed in GerbView and checked against the chosen components and manufacturer's rules.

Recommended initial fab settings: 2-layer FR-4, 1.6 mm nominal, 1 oz copper, standard solder mask, 0.20 mm or better clearance capability, 0.25 mm traces and 0.30 mm via drill capability. These are design targets, not a manufacturer certification.
