"""Writes net classes and board rules into the KiCad project file (JLCPCB 4-layer capabilities with margin)."""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sexp import parse
f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','solartron_7075_interface.kicad_pro')
t=json.load(open('/usr/share/kicad/template/kicad.kicad_pro')); t['meta']['filename']=os.path.basename(f)
nets={}
for s in parse(open(sys.argv[1]).read()):
    if isinstance(s,list) and s[0]=='nets':
        for n in s[1:]: nets[str(next(i[1] for i in n if isinstance(i,list) and i[0]=='name'))]={str(i[1][1]) for i in n if isinstance(i,list) and i[0]=='node'}
iso={'GNDISO','+5V_ISO'}
# flood from the meter-side supply nets through everything except parts that bridge the barrier
BR={'U4','U5','U6','U7','U8','U9','U10'}; ch=True
parts=set()
while ch:
    ch=False
    for n,c in nets.items():
        if n in iso: new=c-BR-parts; 
        else: continue
        if new: parts|=new; ch=True
    for n,c in nets.items():
        if n not in iso and c&parts: iso.add(n); ch=True
extra={'U4':['Net-(U4-+VO)'],'x':['Net-(U9-K)','Net-(U10-K)']}
for l in extra.values(): iso|=set(l)
usb=set(nets)-iso
assert 'GND' not in iso and '+3V3' not in iso and 'GNDISO' in iso
pw={'+5V_ISO','Net-(U4-+VO)'}; upw={'+5V','VBUS','Net-(U4-+VIN)','+3V3'}
base=dict(bus_width=12,diff_pair_gap=0.25,diff_pair_via_gap=0.25,diff_pair_width=0.2,line_style=0,microvia_diameter=0.3,microvia_drill=0.1,pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)',tuning_profile='',wire_width=6)
def cls(n,p,cl,w,vd=0.6,vh=0.3): c=dict(base); c.update(name=n,priority=p,clearance=cl,track_width=w,via_diameter=vd,via_drill=vh); return c
t['net_settings']['classes']=[cls('Default',2147483647,0.13,0.2),cls('Meter',10,0.13,0.2),cls('MeterPower',5,0.13,0.4),cls('USBPower',4,0.13,0.4)]
t['net_settings']['netclass_patterns']=[{'netclass':'MeterPower' if n in pw else 'Meter','pattern':n} for n in sorted(iso) if not n.startswith('unconnected')]+[{'netclass':'USBPower','pattern':n} for n in sorted(upw)]+[{'netclass':'Meter','pattern':'unconnected-('+u+'-*'} for u in sorted({n.split('(')[1].split('-')[0] for n in iso if n.startswith('unconnected')})]
t['net_settings'].update(meta={'version':5},netclass_assignments=None,net_colors=None)   # version 0 makes KiCad drop the patterns
r=t['board']['design_settings']['rules']
r.update(min_clearance=0.125,min_track_width=0.15,min_via_diameter=0.45,min_through_hole_diameter=0.25,min_via_annular_width=0.1,min_hole_to_hole=0.25,min_copper_edge_clearance=0.4,min_hole_clearance=0.2,solder_mask_to_copper_clearance=0.0,min_text_height=0.7,min_text_thickness=0.1,min_silk_clearance=0.0)
json.dump(t,open(f,'w'),indent=2)
json.dump(dict(iso=sorted(iso),usb=sorted(usb)),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'domains.json'),'w'),indent=1)
print(len(iso),'meter nets',len(usb),'usb nets'); print([n for n in sorted(usb) if not n.startswith('unconn')])
print([n for n in iso if n.startswith('unconn')])
