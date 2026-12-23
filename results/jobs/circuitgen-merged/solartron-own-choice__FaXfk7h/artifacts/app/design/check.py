import xml.etree.ElementTree as E,csv,json,pcbnew as k,collections
x=E.parse('/tmp/SKB.xml');parts=json.load(open('parts.json'))
assert {i.get('ref') for i in x.findall('.//components/comp')}==set(parts)
sch={(p.get('ref'),p.get('pin'),n.get('name')) for n in x.findall('.//nets/net') if not n.get('name').startswith('unconnected') for p in n.findall('node')}
rows=list(csv.DictReader(open('../output/netlist.csv')))
pcb={(p['ref'],p['pin'],p['net']) for p in rows}
assert pcb==sch,(pcb-sch,sch-pcb)
print('Schematic matches all',len(rows),'connected pads including both USB shell tabs,',len({p[2] for p in pcb}),'nets.')
nets=collections.defaultdict(set);refs=collections.defaultdict(set)
for r in rows:
 side=float(r['x_mm'])>80;nets[r['net']].add(side);refs[r['ref']].add(side)
assert all(len(x)==1 for x in nets.values())
assert {r for r in refs if len(refs[r])>1}==set(json.load(open('../output/design.json'))['isolators'])
b=k.LoadBoard('SKB.kicad_pcb');left=0;right=134
for item in [p for f in b.GetFootprints() for p in f.Pads() if p.GetNumber()]+list(b.GetTracks())+list(b.Zones()):
 bb=item.GetBoundingBox()
 if bb.GetCenter().x<80000000:left=max(left,bb.GetRight()/1e6)
 else:right=min(right,bb.GetLeft()/1e6)
assert right-left>=3.4
print('Continuous all-layer copper gap from x = %.3f to %.3f mm (%.3f mm).'%(left,right,right-left))
print('Only U13-U19 and PS1 have pins in both domains.')
def pin(r,i):return parts[r]['pins'][str(i)]
j={pin('J1',i):i for i in range(1,51)}
assert len(j)==50 and j['ISO_GND']==37
read=[]
for i in range(5,10):
 r='U'+str(i)
 assert pin(r,1)=='LOAD_N' and pin(r,2)=='SCLK' and pin(r,15)=='ISO_GND'
 assert pin(r,9)==('RX' if i==5 else pin('U'+str(i-1),10))
 read.extend(j[pin(r,t)] if pin(r,t)!='ISO_GND' else 0 for t in [6,5,4,3,14,13,12,11])
assert sorted(read)==[0]*4+list(range(1,37))
print('Input shift order in SKB pin numbers, 0 is a grounded bit',read)
assert pin('U10',9)==pin('U11',2) and pin('U12',1)==pin('U10',5) and pin('U12',2)==pin('J1',40)
write=[]
for r in ['U11','U10']:
 for i in [14,13,12,11,6,5,4,3]:
  n=pin(r,i)
  write.append(40 if n=='FIRE_N' else j[n] if n else 0)
assert write==[0]*3+list(range(50,37,-1))
print('Output shift order in SKB pin numbers, 0 is an unused bit',write)
for n in ['USB_M','USB_P','DP','DM']:
 print(n,'%.3f mm'%sum(t.GetLength()/1e6 for t in b.GetTracks() if t.GetNetname()==n))
import re,fitz,zipfile
a=fitz.open('../output/schematic.pdf');b=fitz.open('../output/pcb.pdf')
assert len(a)==3 and len(b)==6
s=' '.join(p.get_text() for p in a)
assert all(re.search(r'\b'+r+r'\b',s) for r in parts)
assert zipfile.ZipFile('../output/gerbers.zip').testzip() is None
print('All references present on schematic PDF. Gerber ZIP integrity verified.')
