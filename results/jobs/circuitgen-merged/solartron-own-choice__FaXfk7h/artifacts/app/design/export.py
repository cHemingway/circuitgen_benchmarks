import pcbnew as k, csv,json,re,zipfile,pathlib,collections,reportlab,fitz,sys
b=k.LoadBoard('SKB.kicad_pcb');out=pathlib.Path('../output')
parts=json.load(open('parts.json'))
def key(r):return re.split(r'\d',r)[0],int(re.search(r'\d+',r)[0])
bom=[];rows=[];picks=[];xy=[]
for ref in sorted(parts,key=key):
 f=b.FindFootprintByReference(ref);d=parts[ref]
 assert f and f.GetValue()==d['value']
 if not ref.startswith('TP'):
  bom.append([ref,d['value'],d['mpn'],d['lcsc'],str(f.GetFPID().GetLibNickname())+':'+str(f.GetFPID().GetLibItemName())])
  if ref not in ['J1','J2','PS1']:
   picks.append([ref,round(f.GetPosition().x/1e6,6),round(-f.GetPosition().y/1e6,6),'top',f.GetOrientationDegrees()%360])
 for p in sorted(f.Pads(),key=lambda p:int(p.GetNumber() or 0)):
  pin=p.GetNumber();n=p.GetNetname()
  if not pin:continue
  assert n==(d['pins'][pin] or ''),(ref,pin,n)
  a=p.GetPosition();xy.append((ref,pin,n or 'N/C',a.x,-a.y))
  if n:rows.append([ref,pin,n,f'{a.x/1e6:.6f}',f'{-a.y/1e6:.6f}','through' if p.GetDrillSize().x else 'top' if p.IsOnLayer(k.F_Cu) else 'bottom'])
def write(fn,header,rr):
 with open(fn,'w') as f:
  wr=csv.writer(f);wr.writerow(header.split());wr.writerows(rr)
write(out/'netlist.csv','ref pin net x_mm y_mm side',rows)
write(out/'bom.csv','ref value mpn lcsc footprint',bom)
write('placement.csv','ref x_mm y_mm side kicad_deg',picks)
json.dump(dict(mcu='U1',dsub='J1',usb='J2',dsub_side='bottom',usb_side='top',isolators=['U'+str(i) for i in range(13,20)]+['PS1'],tools=['KiCad '+k.GetBuildVersion(),'Python '+sys.version.split()[0],'SKB grid router 1.0','ReportLab '+reportlab.Version,'PyMuPDF '+fitz.version[0]]),open(out/'design.json','w'),indent=2)
# Independent check of X2 metadata and integer flash coordinates
ger=[];ref=pin=net=None
for l in open('fab/SKB-F_Cu.gtl'):
 if l.startswith('%TO.P,'):ref,pin=l.strip()[6:-2].split(',')[:2]
 if l.startswith('%TO.N,'):net=l.strip()[6:-2]
 if l.startswith('%TD'):ref=pin=net=None
 m=re.match('X(-?\\d+)Y(-?\\d+)D03',l)
 if m and ref and pin:ger.append((ref,pin,net,*map(int,m.groups())))
assert sorted(xy)==sorted(ger), (set(xy)-set(ger),set(ger)-set(xy))
assert len([1 for r in rows if r[0]=='J1'])==50
assert len(list(pathlib.Path('fab').glob('SKB*')))==13
with zipfile.ZipFile(out/'gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(pathlib.Path('fab').glob('SKB*')):z.write(p,p.name)
print(len(bom),'parts,',len(rows),'connected pads,',len(xy),'verified X2 flashes')
