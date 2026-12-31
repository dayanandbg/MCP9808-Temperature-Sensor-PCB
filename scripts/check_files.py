"""Lightweight native-file structure and mapping check, not a KiCad parser."""
import re, json, csv
from pathlib import Path
root=Path(__file__).resolve().parents[1]; hw=root/'hardware'
def parse(p):
    tokens=re.findall(r'"(?:\\.|[^"\\])*"|[^\s()"]+|[()]',p.read_text())
    stack=[]; tree=None
    for t in tokens:
        if t=='(':
            a=[]
            if stack: stack[-1].append(a)
            else:
                assert tree is None,p
                tree=a
            stack.append(a)
        elif t==')':
            assert stack,p
            stack.pop()
        else:
            assert stack,p
            stack[-1].append(json.loads(t) if t.startswith('"') else t)
    assert not stack and tree,p
    return tree

def allnodes(a,k):return [x for x in a if isinstance(x,list) and x and x[0]==k]
def node(a,k):return next(iter(allnodes(a,k)),None)
files=list(hw.glob('*.kicad_sch'))+list(hw.glob('*.kicad_pcb'))+list(hw.glob('*.kicad_sym'))+list(hw.glob('*-lib-table'))+list((hw/'TempSensor.pretty').glob('*.kicad_mod'))
for f in files:parse(f)
sch=parse(hw/'TemperatureSensor.kicad_sch'); pcb=parse(hw/'TemperatureSensor.kicad_pcb')
json.loads((hw/'TemperatureSensor.kicad_pro').read_text())
expected={(r['Reference'],r['Pin']):r['Net'] for r in csv.DictReader((root/'docs/netlist.csv').open())}
actual={}
for fp in allnodes(pcb,'footprint'):
    ref=next(x[2] for x in allnodes(fp,'fp_text') if x[1]=='reference')
    for pad in allnodes(fp,'pad'):
        net=node(pad,'net')
        if net:actual[(ref,pad[1])]=net[2].lstrip("/")
assert actual==expected,(actual,expected)
# Locate schematic labels by wire endpoint and symbol pin transformation.
labels={tuple(round(float(y),5) for y in node(x,'at')[1:3]):x[1] for x in allnodes(sch,'label')}
links={}
for w in allnodes(sch,'wire'):
    a,b=node(w,'pts')[1:]; a=tuple(round(float(y),5) for y in a[1:]); b=tuple(round(float(y),5) for y in b[1:]); links[a]=b;links[b]=a
lib={x[1]:x for x in allnodes(node(sch,'lib_symbols'),'symbol')}; schematic={}
for sym in allnodes(sch,'symbol'):
    ref=next(x[2] for x in allnodes(sym,'property') if x[1]=='Reference')
    if ref.startswith('#'):continue
    sx,sy=map(float,node(sym,'at')[1:3]); ls=lib[node(sym,'lib_id')[1]]
    for sub in allnodes(ls,'symbol'):
        for pin in allnodes(sub,'pin'):
            dx,dy=map(float,node(pin,'at')[1:3]); p=(round(sx+dx,5),round(sy-dy,5)); num=node(pin,'number')[1]; schematic[(ref,num)]=labels[links[p]]
assert schematic==expected,(schematic,expected)
for raw,temp in [(0x0190,25.0),(0x1FF0,-1.0),(0x1FFF,-0.0625),(0xE190,25.0),(0,0.0),(0x1D80,-40.0)]:
    a=raw&0x1FFF
    assert (a-0x2000 if a&0x1000 else a)/16==temp
print(f'PASS: {len(files)} balanced CAD/library files; {len(expected)} electrical pad mappings agree across schematic, PCB and CSV; 6 decoder vectors pass.')
print('Native ERC/DRC are separate checks; physical hardware testing remains pending.')
