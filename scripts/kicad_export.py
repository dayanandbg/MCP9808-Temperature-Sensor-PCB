"""Run official KiCad 8+ checks and exports. Requires kicad-cli on PATH."""
from pathlib import Path
import shutil
import subprocess
import sys
root = Path(__file__).resolve().parents[1]
hw = root / 'hardware'
out = root / 'manufacturing' / 'kicad-export'
out.mkdir(parents=True, exist_ok=True)
cli = shutil.which('kicad-cli')
if not cli:
    sys.exit('KiCad CLI not found. Install KiCad 8+ and add kicad-cli to PATH.')
sch = hw / 'TemperatureSensor.kicad_sch'
pcb = hw / 'TemperatureSensor.kicad_pcb'
def run(*args):
    subprocess.run([cli, *map(str, args)], cwd=hw, check=True)
run('version')
# Stop on any rule-check violation. Read reports before resolving errors.
run('sch','erc','--exit-code-violations','-o',out/'erc.rpt',sch)
run('pcb','drc','--exit-code-violations','--schematic-parity','-o',out/'drc.rpt',pcb)
run('sch','export','pdf','-o',out/'schematic.pdf',sch)
run('sch','export','netlist','-o',out/'schematic.net',sch)
netlist = out/'schematic.net'
netlist.write_text(netlist.read_text().replace(str(sch), 'hardware/TemperatureSensor.kicad_sch'))
gerbers = out / 'gerbers'; gerbers.mkdir(exist_ok=True)
run('pcb','export','gerbers','--layers','F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.SilkS,Edge.Cuts','-o',str(gerbers)+'/',pcb)
run('pcb','export','drill','--format','excellon','--excellon-separate-th','--generate-report','--report-path',out/'drill-report.txt','-o',str(gerbers)+'/',pcb)
run('pcb','export','pos','--format','csv','--units','mm','-o',out/'positions.csv',pcb)
print('Export complete. Inspect all files in GerbView before fabrication.')
