# Reproducible design source

`generate.py` recreates the native CAD files, local libraries, BOM, nominal placement CSV, layout previews and independent geometry report. It requires Python 3, Shapely and Matplotlib (see `requirements.txt`). It overwrites those generated files; do not run after manual KiCad edits unless you intentionally want to restore the generated revision.

`kicad_export.py` uses the official KiCad CLI, recommended version 8 or newer. It checks ERC and DRC (including schematic parity) before exporting. If your KiCad version does not recognize an option, consult `kicad-cli <subcommand> --help`, use the GUI equivalent, or upgrade. Verified with KiCad 10.0.8 on 2026-12-31. Optional generator geometry plotting requires Shapely; this dependency was unavailable during the latest validation.

`check_files.py` independently checks S-expression balance, schematic pin/label mapping, PCB pad mapping and example decoder arithmetic. It does not replace native KiCad rules checks. Run `python3 scripts/test_decoder.py` to exercise each firmware decoder on the host (g++ optional).
