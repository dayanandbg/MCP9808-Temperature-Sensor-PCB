from pathlib import Path
import uuid, json, csv, math
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]; H=ROOT/'hardware'; D=ROOT/'docs'; M=ROOT/'manufacturing'
for p in [H/'TempSensor.pretty',D,M]: p.mkdir(parents=True,exist_ok=True)
name='TemperatureSensor'; lib='TempSensor'; root=str(uuid.uuid5(uuid.NAMESPACE_URL,'tempsensor-rev-a-root'))
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,'tempsensor-rev-a/'+s))
def q(s): return json.dumps(str(s),ensure_ascii=False)
def n(v): return f'{v:.6f}'.rstrip('0').rstrip('.') or '0'
def xy(p): return ' '.join(n(v) for v in p)
N=['','VDD','GND','SDA','SCL','ALERT']; nets={v:i for i,v in enumerate(N)}
# Pin definition: number, name, electrical type, net, local schematic x,y, orientation
U=[(1,'SDA','bidirectional','SDA',-12.7,5.08,0),(2,'SCL','input','SCL',-12.7,2.54,0),(3,'ALERT','open_collector','ALERT',-12.7,0,0),(4,'GND','power_in','GND',0,-10.16,90),(5,'A2','input','GND',12.7,-2.54,180),(6,'A1','input','GND',12.7,0,180),(7,'A0','input','GND',12.7,2.54,180),(8,'VDD','power_in','VDD',0,10.16,270)]
J=[(i+1,z,'passive',z,7.62,5.08-i*2.54,180) for i,z in enumerate(['SDA','SCL','ALERT','GND','VDD'])]
R=[(1,'~','passive','',-5.08,0,0),(2,'~','passive','',5.08,0,180)]
C=[(1,'~','passive','VDD',0,5.08,270),(2,'~','passive','GND',0,-5.08,90)]
F=[(1,'~','power_out','',0,-2.54,90)]
MH=[]
# ref, symbol, value, footprint, pcb location, schematic location, pins
parts=[]
def part(ref,sym,val,fp,loc,sch,pins): parts.append(dict(ref=ref,sym=sym,val=val,fp=fp,loc=loc,sch=sch,pins=pins))
part('U1','MCP9808','MCP9808-E/MS','MSOP-8_3x3_P0.65',(73,60),(114.3,76.2),U)
part('J1','Header5','HOST_1x05','Header_1x05_P2.54',(53,55),(45.72,76.2),J)
for i,z in enumerate(['SDA','SCL','ALERT']):
 part('R'+str(i+1),'Resistor','4.7k','R_0603',(60.8,55+2.54*i),(76.2,106.68+i*12.7),[(a,b,c,z if a==1 else 'VDD',x,y,t) for a,b,c,_,x,y,t in R])
part('C1','Capacitor','100nF','C_0603_Vertical',(77.8,59.825),(160.02,76.2),C)
for ref,loc,sch in [('H1',(55,69),(160.02,109.22)),('H2',(78.5,53),(185.42,109.22))]: part(ref,'MountingHole','M2_Mount','MountingHole_2.2mm',loc,sch,MH)
for i,z in enumerate(['VDD','GND']): part('#FLG0'+str(i+1),'PowerFlag','PWR_FLAG','',None,(45.72+i*25.4,48.26),[(a,b,c,z,x,y,t) for a,b,c,_,x,y,t in F])
# PCB pad specs: number, x,y relative, size, drill, shape
padspec={ 'MSOP-8_3x3_P0.65':[(i+1,-2.1,-.975+.65*i,1.45,.4,0,'rect') for i in range(4)]+[(8-i,2.1,-.975+.65*i,1.45,.4,0,'rect') for i in range(4)], 'Header_1x05_P2.54':[(i+1,0,2.54*i,1.7,1.7,1,'rect' if i==0 else 'circle') for i in range(5)], 'R_0603':[(1,-.8,0,.9,.95,0,'rect'),(2,.8,0,.9,.95,0,'rect')], 'C_0603_Vertical':[(1,0,-.8,.95,.9,0,'rect'),(2,0,.8,.95,.9,0,'rect')], 'MountingHole_2.2mm':[('',0,0,2.2,2.2,2.2,'circle')] }
# schematic library, standalone plus embedded cache
E=lambda size=1.27,extra='':f'(effects (font (size {size} {size})) {extra})'
def prop(k,v,x,y,hide=False,size=1.27): return f'(property {q(k)} {q(v)} (at {n(x)} {n(y)} 0) {E(size,"hide" if hide else "")})'
def rect(x1,y1,x2,y2):return f'(rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.254) (type default)) (fill (type background)))'
def poly(points):return '(polyline (pts '+' '.join(f'(xy {xy(p)})' for p in points)+') (stroke (width 0.254) (type default)) (fill (type none)))'
def pin(p):
 a,b,c,_,x,y,t=p; length=2.54 if abs(x)!=12.7 else 5.08
 if c=='power_out': length=2.54
 return f'(pin {c} line (at {xy((x,y))} {t}) (length {length}) (name {q(b)} {E(1.0)}) (number {q(a)} {E(1.0)}))'
syms={ 'MCP9808':('U',U,rect(-7.62,7.62,7.62,-7.62),False), 'Header5':('J',J,rect(-3.81,7.62,5.08,-7.62),False), 'Resistor':('R',R,rect(-2.54,.9,2.54,-.9),True), 'Capacitor':('C',C,poly([(-2.54,.8),(2.54,.8)])+poly([(-2.54,-.8),(2.54,-.8)])+poly([(0,2.54),(0,.8)])+poly([(0,-.8),(0,-2.54)]),True), 'MountingHole':('H',MH,'(circle (center 0 0) (radius 2.54) (stroke (width 0.254) (type default)) (fill (type none)))',True), 'PowerFlag':('#FLG',F,poly([(0,0),(0,2.54),(-1.27,1.27),(0,0),(1.27,1.27),(0,2.54)]),True)}
def symdef(key,embedded=False):
 r,ps,body,hide=syms[key]; pn='(pin_names hide) (pin_numbers hide)' if hide else '(pin_names (offset 0.508))'
 fp=next(p['fp'] for p in parts if p['sym']==key)
 return f'(symbol {q(lib+":"+key if embedded else key)} {pn} (in_bom {"no" if key in ["PowerFlag","MountingHole"] else "yes"}) (on_board {"no" if key=="PowerFlag" else "yes"}) '+prop('Reference',r,0,10.16)+prop('Value',key,0,7.62)+prop('Footprint',lib+':'+fp if fp else '',0,0,True)+prop('Datasheet','https://www.microchip.com/en-us/product/MCP9808' if key=='MCP9808' else '',0,0,True)+f'(symbol {q(key+"_0_1")} {body}) (symbol {q(key+"_1_1")} '+''.join(pin(p) for p in ps)+'))'
(H/'TempSensor.kicad_sym').write_text('(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n'+'\n'.join(symdef(k) for k in syms)+')\n')
(H/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "TempSensor") (type "KiCad") (uri "${KIPRJMOD}/TempSensor.kicad_sym") (options "") (descr "Project-local symbols")))\n')
(H/'fp-lib-table').write_text('(fp_lib_table (version 7) (lib (name "TempSensor") (type "KiCad") (uri "${KIPRJMOD}/TempSensor.pretty") (options "") (descr "Project-local footprints")))\n')
sch=[f'(kicad_sch (version 20230121) (generator eeschema) (uuid {root}) (paper "A4") (title_block (title "MCP9808 Precision Temperature Sensor") (rev "A") (comment 1 "3.3 V I2C breakout | Address 0x18"))', '(lib_symbols '+'\n'.join(symdef(k,True) for k in syms)+')']
for p in parts:
 r,k,v,fp,loc,s,ps=[p[a] for a in ['ref','sym','val','fp','loc','sch','pins']]; x,y=s
 if k=='MCP9808': pr=(x+7.62,y-12.7); pv=(x+7.62,y-10.16)
 elif k=='Header5':pr=(x,y-10.16);pv=(x,y-7.62)
 elif k=='Capacitor':pr=(x+5.08,y-1.27);pv=(x+6.35,y+1.27)
 elif k=='PowerFlag':pr=(x,y-5.08);pv=(x,y-5.08)
 else:pr=(x,y-5.08);pv=(x,y-2.54) if k=='Resistor' else (x,y+5.08)
 sch.append(f'(symbol (lib_id {q(lib+":"+k)}) (at {xy(s)} 0) (unit 1) (in_bom {"no" if k in ["PowerFlag","MountingHole"] else "yes"}) (on_board {"no" if k=="PowerFlag" else "yes"}) (dnp no) (uuid {uid(r)}) '+prop('Reference',r,*pr,k=='PowerFlag')+prop('Value',v,*pv)+prop('Footprint',lib+':'+fp if fp else '',x,y,True)+prop('Datasheet','https://www.microchip.com/en-us/product/MCP9808' if k=='MCP9808' else '',x,y,True)+''.join(f'(pin {q(a)} (uuid {uid(r+"pin"+str(a))}))' for a,*_ in ps)+f'(instances (project {q(name)} (path {q("/"+root)} (reference {q(r)}) (unit 1)))))')
 for a,b,c,z,dx,dy,t in ps:
  start=(x+dx,y-dy); dd={0:(-5.08,0),180:(5.08,0),90:(0,5.08),270:(0,-5.08)}[t]; end=(start[0]+dd[0],start[1]+dd[1]);
  sch.append(f'(wire (pts (xy {xy(start)}) (xy {xy(end)})) (stroke (width 0) (type default)) (uuid {uid(r+"wire"+str(a))}))')
  # horizontal label anchor at wire end, text extends outwards; for right endpoint use 0, left endpoint use 180.
  angle=180 if t==0 else 0
  sch.append(f'(label {q(z)} (at {xy(end)} {angle}) {E(1.0,"(justify left bottom)")} (uuid {uid(r+"label"+str(a))}))')
for i,(s,pos) in enumerate([('I2C HOST / POWER',(38.1,60.96)),('TEMPERATURE SENSOR',(109.22,50.8)),('BUS PULL-UPS',(71.12,96.52)),('DECOUPLING',(152.4,60.96)),('MECHANICAL',(160.02,96.52)),('A0/A1/A2 tied low: 7-bit I2C address 0x18',(101.6,99.06)),('Supply from regulated 3.3 V host; no regulator or level shifter.',(35.56,154.94))]): sch.append(f'(text {q(s)} (at {xy(pos)} 0) {E(1.27,"(justify left)")} (uuid {uid("note"+str(i))}))')
sch.append(f'(sheet_instances (path "/" (page "1")))\n)'); (H/(name+'.kicad_sch')).write_text('\n'.join(sch)+'\n')
# board objects
P=[]; T=[]; V=[]; S=[]; outline=(50,50,82,72)
def track(net,layer,points,w=.25):
 for a,b in zip(points,points[1:]):
  if a!=b:T.append((net,layer,a,b,w))
def via(net,p): V.append((net,p,.65,.30))
for i,z in enumerate(['SDA','SCL','ALERT']):
 y=round(55+2.54*i,3); dest=59.025+.65*i; xx=68.0-(dest-y) if i else 64.1
 # the fanout uses parallel 45-degree sections, ending at x=68.125 or 68.0
 track(z,'F.Cu',[(53,y),(58.9,y),(60,y),(60,y+1.1),(63,y+1.1),(64.1,y),(xx,y),(xx+dest-y,dest),(70.9,dest)])
 track('VDD','F.Cu',[(61.6,y),(62.65,y)],.3); via('VDD',(62.65,y))
track('VDD','B.Cu',[(62.65,55),(62.65,57.54),(62.65,60.08),(62.65,65.16),(53,65.16)],.4)
track('VDD','B.Cu',[(62.65,65.16),(79,65.16),(79,59.025)],.4); via('VDD',(79,59.025))
track('VDD','F.Cu',[(75.1,59.025),(77.8,59.025),(79,59.025)],.3)
track('GND','F.Cu',[(53,62.62),(68.355,62.62),(69,61.975),(70,60.975),(70.9,60.975)],.3); via('GND',(69,61.975))
for y in [59.675,60.325,60.975]: track('GND','F.Cu',[(75.1,y),(76.3,y)],.25)
track('GND','F.Cu',[(76.3,59.675),(76.3,60.325),(76.3,60.625),(76.3,60.975),(76.3,61.4)],.3)
track('GND','F.Cu',[(76.3,60.625),(77.8,60.625)],.3); via('GND',(76.3,61.4))
track('GND','B.Cu',[(69,61.975),(73,61.975),(75.725,61.975),(76.3,61.4)],.5)
# actual footprint graphics, library + board embedded
# line graphics use no side-dependent transformations, all footprints at 0 degrees

def fline(a,b,l,w=.12):return f'(fp_line (start {xy(a)}) (end {xy(b)}) (stroke (width {w}) (type solid)) (layer {q(l)}))'
def frect(a,b,l,w=.12):return f'(fp_rect (start {xy(a)}) (end {xy(b)}) (stroke (width {w}) (type solid)) (fill none) (layer {q(l)}))'
def ftext(kind,s,p,l,hide=False,sz=.8):return f'(fp_text {kind} {q(s)} (at {xy(p)}) (layer {q(l)}) {"hide" if hide else ""} (effects (font (size {sz} {sz}) (thickness 0.13))))'
def footprint(fp,p=None):
 r=p['ref'] if p else 'REF**'; v=p['val'] if p else fp; loc=p['loc'] if p else (0,0)
 a=[f'(footprint {q(lib+":"+fp if p else fp)} (version 20221018) (generator pcbnew) (layer "F.Cu")' if not p else f'(footprint {q(lib+":"+fp)} (layer "F.Cu") (tstamp {uid(r+"fp")}) (at {xy(loc)}) (path {q("/"+root+"/"+uid(r))})']
 if p and p['ref']=='U1': a.append('(property "Datasheet" "https://www.microchip.com/en-us/product/MCP9808")')
 attr='through_hole' if fp.startswith('Header') else 'exclude_from_pos_files exclude_from_bom' if fp.startswith('Mount') else 'smd'; a.append(f'(attr {attr})')
 refpos={'MSOP-8_3x3_P0.65':(0,-2.15),'Header_1x05_P2.54':(0,-2.1),'R_0603':(0,-1.0),'C_0603_Vertical':(0,-2.05),'MountingHole_2.2mm':(0,-2.05)}[fp]
 # hide H references only on board; physical mounting hole has no silk requirement.
 a += [ftext('reference',r,refpos,'F.SilkS',fp.startswith('Mount')),ftext('value',v,(0,0),'F.Fab',True)]
 if fp.startswith('MSOP'):
  a += [frect((-1.5,-1.5),(1.5,1.5),'F.Fab',.1),frect((-3.15,-1.8),(3.15,1.8),'F.CrtYd',.05), fline((-1.5,-1.65),(1.5,-1.65),'F.SilkS'),fline((-1.5,1.65),(1.5,1.65),'F.SilkS'),fline((-2.8,-1.55),(-2.0,-1.55),'F.SilkS')]
 elif fp.startswith('Header'):
  a += [frect((-1.27,-1.27),(1.27,11.43),'F.SilkS'),frect((-1.27,-1.27),(1.27,11.43),'F.Fab',.1),frect((-1.55,-1.55),(1.55,11.71),'F.CrtYd',.05)]
 elif fp.startswith('R_'):
  a += [frect((-.8,-.4),(.8,.4),'F.Fab',.1),frect((-1.5,-.75),(1.5,.75),'F.CrtYd',.05)]
 elif fp.startswith('C_'):
  a += [frect((-.4,-.8),(.4,.8),'F.Fab',.1),frect((-.75,-1.5),(.75,1.5),'F.CrtYd',.05)]
 else:
  a += ['(fp_circle (center 0 0) (end 1.75 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))']
 for num,x,y,w,h,dr,shape in padspec[fp]:
  z=next((b[3] for b in p['pins'] if b[0]==num),'') if p else ''; type_='np_thru_hole' if not num else 'thru_hole' if dr else 'smd'; layers='"*.Cu" "*.Mask"' if dr else '"F.Cu" "F.Paste" "F.Mask"'; net=f'(net {nets[z]} {q("/"+z)})' if z else ''
  a.append(f'(pad {q(num)} {type_} {shape} (at {xy((x,y))}) (size {xy((w,h))}) '+(f'(drill {dr})' if dr else '')+f' (layers {layers}) {net})')
  if p:P.append((r,num,z,(round(loc[0]+x,6),round(loc[1]+y,6)),w,h,dr,shape))
 return '\n'.join(a)+')'
for fp in padspec:(H/'TempSensor.pretty'/(fp+'.kicad_mod')).write_text(footprint(fp)+'\n')
board=['(kicad_pcb (version 20221018) (generator pcbnew) (general (thickness 1.6)) (paper "A4") (title_block (title "MCP9808 Temperature Sensor") (rev "A"))','(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (32 "B.Adhes" user "B.Adhesive") (33 "F.Adhes" user "F.Adhesive") (34 "B.Paste" user) (35 "F.Paste" user) (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (40 "Dwgs.User" user "User.Drawings") (41 "Cmts.User" user "User.Comments") (42 "Eco1.User" user "User.Eco1") (43 "Eco2.User" user "User.Eco2") (44 "Edge.Cuts" user) (45 "Margin" user) (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard") (48 "B.Fab" user) (49 "F.Fab" user))','(setup (pad_to_mask_clearance 0.02) (allow_soldermask_bridges_in_footprints no) (pcbplotparams (layerselection 0x00010fc_ffffffff) (plot_on_all_layers_selection 0x0000000_00000000) (disableapertmacros false) (usegerberextensions false) (usegerberattributes true) (usegerberadvancedattributes true) (creategerberjobfile true) (dashed_line_dash_ratio 12) (dashed_line_gap_ratio 3) (svgprecision 4) (plotframeref false) (viasonmask false) (mode 1) (useauxorigin false) (hpglpennumber 1) (hpglpenspeed 20) (hpglpendiameter 15) (dxfpolygonmode true) (dxfimperialunits true) (dxfusepcbnewfont true) (psnegative false) (psa4output false) (plotreference true) (plotvalue false) (plotinvisibletext false) (sketchpadsonfab false) (subtractmaskfromsilk true) (outputformat 1) (mirror false) (drillshape 1) (scaleselection 1) (outputdirectory "../manufacturing/gerbers")))']
board += [f'(net {i} {q('/'+z if z else '')})' for i,z in enumerate(N)]
for p in parts:
 if p['loc']: board.append(footprint(p['fp'],p))
board.append('(gr_rect (start 50 50) (end 82 72) (stroke (width 0.05) (type default)) (fill none) (layer "Edge.Cuts"))')
for s,pos,sz in [('TEMP SENSOR',(65.5,51.65),1.15),('MCP9808 | REV A',(68.5,69.8),.9),('I2C 0x18',(73,66.9),.85),('3V3 ONLY',(60.5,67.9),.8)]+[(z,(56.4,55+i*2.54),.8) for i,z in enumerate(['SDA','SCL','ALT','GND','3V3'])]:
 S.append((s,pos,sz)); board.append(f'(gr_text {q(s)} (at {xy(pos)}) (layer "F.SilkS") (effects (font (size {sz} {sz}) (thickness 0.13))))')
for i,(z,l,a,b,w) in enumerate(T):board.append(f'(segment (start {xy(a)}) (end {xy(b)}) (width {w}) (layer {q(l)}) (net {nets[z]}) (tstamp {uid("track"+str(i))}))')
for i,(z,p,d,h) in enumerate(V):board.append(f'(via (at {xy(p)}) (size {d}) (drill {h}) (layers "F.Cu" "B.Cu") (net {nets[z]}) (tstamp {uid("via"+str(i))}))')
board.append(')'); (H/(name+'.kicad_pcb')).write_text('\n'.join(board)+'\n')
# Project settings keep defaults for other entries; KiCad supplies missing defaults.
(H/(name+'.kicad_pro')).write_text(json.dumps({'meta':{'filename':name+'.kicad_pro','version':1},'board':{'design_settings':{'rules':{'min_clearance':.2,'min_track_width':.2,'min_via_diameter':.6,'min_through_hole_diameter':.3,'min_copper_edge_clearance':.3}}},'net_settings':{'classes':[{'name':'Default','clearance':.2,'track_width':.25,'via_diameter':.65,'via_drill':.3,'microvia_diameter':.3,'microvia_drill':.1,'diff_pair_width':.25,'diff_pair_gap':.25,'diff_pair_via_gap':.25,'pcb_color':'rgba(0, 0, 0, 0.000)','schematic_color':'rgba(0, 0, 0, 0.000)','wire_width':6,'bus_width':12,'line_style':0}], 'meta':{'version':3},'net_colors':None,'netclass_assignments':None,'netclass_patterns':[]}},indent=2)+'\n')
# Geometric validation based on same source as board generation.
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
obj=[]
for r,a,z,p,w,h,dr,shape in P:
 g=Point(p).buffer(w/2) if shape=='circle' else box(p[0]-w/2,p[1]-h/2,p[0]+w/2,p[1]+h/2)
 for l in ['F.Cu','B.Cu'] if dr else ['F.Cu']:
  obj.append((z,l,g,f'{r}.{a}',bool(dr and not a)))
for i,(z,l,a,b,w) in enumerate(T):obj.append((z,l,LineString([a,b]).buffer(w/2),f'track{i}',False))
for i,(z,p,d,h) in enumerate(V):
 for l in ['F.Cu','B.Cu']: obj.append((z,l,Point(p).buffer(d/2),f'via{i}',False))
issues=[]; minclear=100
for i,(z,l,g,r,hole) in enumerate(obj):
 for zz,ll,gg,rr,hh in obj[:i]:
  if l!=ll or z==zz:continue
  d=g.distance(gg);minclear=min(minclear,d)
  if d<.1999:issues.append(f'{l}: {r} {z} vs {rr} {zz}: {d:.3f} mm')
 if not hole and not box(50.3,50.3,81.7,71.7).covers(g):issues.append(f'edge clearance {r}')
# Union connected copper including plated holes and vias using graph
from collections import deque
for z in N[1:]:
 ids=[i for i,o in enumerate(obj) if o[0]==z]; adj=defaultdict(list)
 for i in ids:
  for j in ids:
   if j>=i: continue
   a,b=obj[i],obj[j]
   if (a[1]==b[1] and a[2].distance(b[2])<1e-6) or (a[1]!=b[1] and a[3]==b[3]):adj[i].append(j);adj[j].append(i)
 seen={ids[0]}; queue=deque(seen)
 while queue:
  for j in adj[queue.popleft()]:
   if j not in seen:seen.add(j);queue.append(j)
 if len(seen)!=len(ids):issues.append(f'{z}: disconnected {[obj[j][3] for j in ids if j not in seen]}')
report=f'Independent source-geometry check\nNets: {len(N)-1}; pads: {len(P)}; segments: {len(T)}; vias: {len(V)}\nMinimum different-net copper/NPTH clearance: {minclear:.3f} mm (target 0.200 mm)\n'+ ('FAIL:\n'+'\n'.join(issues) if issues else 'PASS: all five nets connected; no modeled copper clearance or edge clearance failures.')+'\nNot a KiCad ERC/DRC or fabrication sign-off.\n'
(D/'geometry-check.txt').write_text(report);print(report)
# export BOM, connectivity, and assembly coordinate data
with (M/'bom.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Reference','Value','Footprint','Quantity','Manufacturer part / specification']);
 for refs,val,fp,mpn in [('U1','MCP9808-E/MS',parts[0]['fp'],'Microchip MCP9808-E/MS'),('R1 R2 R3','4.7k','R_0603','0603 1% 0.1W'),('C1','100nF','C_0603_Vertical','0603 X7R >= 10V'),('J1','1x05','Header_1x05_P2.54','2.54 mm vertical male header')]:w.writerow([refs,val,fp,len(refs.split()),mpn])
with (M/'placement.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Reference','Value','X_mm','Y_mm','Rotation_deg','Side']);
 for p in parts:
  if p['loc'] and not p['ref'].startswith('H'):w.writerow([p['ref'],p['val'],*p['loc'],0,'top'])
with (D/'netlist.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Net','Reference','Pin']);
 for r,a,z,*_ in P:
  if z:w.writerow([z,r,a])
# Render exact design geometry; not a KiCad screenshot.
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
for layer,filename in [('F.Cu','pcb-front.png'),('B.Cu','pcb-back.png')]:
 fig,ax=plt.subplots(figsize=(10,7),facecolor='#111827');ax.set_facecolor('#111827');ax.add_patch(Rectangle((50,50),32,22,facecolor='#124f45',edgecolor='#7dd3b0',lw=2));
 for z,l,g,r,hole in obj:
  if l!=layer:continue
  x,y=g.exterior.xy;ax.fill(x,y,color='#efbe62' if not hole else '#111827',alpha=1 if not r.startswith('track') else .8,zorder=3 if not r.startswith('track') else 2)
 for r,a,z,p,w,h,dr,shape in P:
  if dr:ax.add_patch(Circle(p,dr/2,color='#111827',zorder=5))
 for z,p,d,h in V:ax.add_patch(Circle(p,h/2,color='#111827',zorder=5))
 if layer=='F.Cu':
  for text,pos,sz in S:ax.text(*pos,text,ha='center',va='center',color='white',fontsize=sz*7,zorder=6)
  for p in parts:
   if not p['loc'] or p['ref'].startswith('H'):continue
   r=p['ref'];x,y=p['loc']; off=-2.15 if r=='U1' else -2.05 if r in ['C1','J1'] else -1
   ax.text(x,y+off,r,ha='center',va='center',color='white',fontsize=7,zorder=6)
   if r=='U1':ax.add_patch(Rectangle((x-1.5,y-1.5),3,3,facecolor='#20262a',edgecolor='#e8e8e8',lw=.7,zorder=4))
   if r.startswith('R'):ax.add_patch(Rectangle((x-.65,y-.4),1.3,.8,facecolor='#263238',zorder=4))
   if r=='C1':ax.add_patch(Rectangle((x-.4,y-.65),.8,1.3,facecolor='#c6a979',zorder=4))
 ax.set(xlim=(49,83),ylim=(73,49),aspect='equal');ax.axis('off');ax.set_title('MCP9808  |  '+('TOP' if layer=='F.Cu' else 'BOTTOM COPPER — TOP VIEW')+'  |  REV A',color='white',fontsize=15,pad=15);fig.savefig(D/filename,dpi=170,bbox_inches='tight',facecolor=fig.get_facecolor());plt.close(fig)
if issues:raise SystemExit(1)
