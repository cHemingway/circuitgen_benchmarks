from copper import *
from HersheyFonts import HersheyFonts
import os,csv,zipfile
from pathlib import Path
out=Path('../output');fab=Path('fab'); fab.mkdir(exist_ok=True)
def coord(p):return 'X%dY%d'%tuple(round(x*1e6) for x in p)
class Film:
 def __init__(self,name):
  self.name=name;self.codes={};self.data=[]
 def tool(self,w,h=None):
  s='R,%.6fX%.6f'%(w,h) if h else 'C,%.6f'%w
  self.data.append('D%d*'%self.codes.setdefault(s,10+len(self.codes)))
 def dot(self,x,y,w,h=None):
  self.tool(w,h); self.data.append(coord((x,y))+'D03*')
 def trace(self,l,w):
  self.tool(w)
  for i,p in enumerate(l):self.data.append(coord(p)+('D01*' if i else 'D02*'))
 def end(self):
  (fab/self.name).write_text('\n'.join(['G04 Solartron 70754 USB interface A1*','%FSLAX46Y46*%','%MOMM*%','%LPD*%']+['%%ADD%d%s*%%'%(v,k) for k,v in self.codes.items()]+['G01*']+self.data+['M02*','']))
def limits(ref):
 a=[shape(p) for p in pads if p['ref']==ref]
 x,y,s,t=sh.union_all(a).bounds
 return x,y,s,t
boxes={r:limits(r) for r in parts}
boxes.update({'J1':(4.6,20.4,71.4,35.6),'J2':(92.55,34.25,106.05,49.75),'PS1':(69.23,43.6,86.23,51.22),'J3':(98.38,3.73,113.62,6.27),'J4':(87.46,29.73,92.54,32.27)})
font=HersheyFonts();font.load_default_font();font.normalize_rendering(1)
def txt(x,y,s,h=1,mirror=False,vert=False):
 ll=list(font.lines_for_text(s))
 a,b,c,d=sh.MultiLineString(ll).bounds
 def f(u,v):
  u=(u-(a+c)/2)*h/.75*(-1 if mirror else 1);v=(v-(b+d)/2)*h/.75
  return (x-v,y+u) if vert else (x+u,y+v)
 return [[f(*p),f(*q)] for p,q in ll]
def legend():
 # Silk identifiers placed clear of mask openings
 occupied=[box(*bounds).buffer(.1) for r,bounds in boxes.items() if r!='J1']+[circle(x,y,3.35) for x,y,d in holes]+[shape(p).buffer(.22) for p in pads if p['ref']=='J1']
 marks=[];labels={};dots=[]
 def put(x,y,label,h=.85,vert=False,force=False):
  line=txt(x,y,label,h,False,vert)
  g=box(*sh.MultiLineString(line).bounds).buffer(.19)
  if not force and (not box(.25,.25,117.75,51.75).covers(g) or any(g.intersects(o) for o in occupied)):return False
  occupied.append(g);marks.extend(line);return True
 for x,y,label,h in [(22,48.7,'7075   /   PARALLEL BCD',1.65),(53,48.7,'70754   SKB     REV A1',1.25),(38,34.3,'J1   /   METER SIDE',1),(60.16,32.8,'1',.85),(15.84,32.8,'17',.85),(60.16,23.1,'34',.85),(15.84,23.1,'50',.85),(14,12,'COMMAND',1),(60,5,'ISOLATED   5V',1),(111.8,48,'J2',1),(111.8,45,'USB B',1),(90,33.6,'BOOT',.9),(105.8,8.5,'SWD',1),(106,2,'3V   CK   G   IO   R   G',.82),(108,11,'RP2354A',1.05)]:
  put(x,y,label,h)
 for ref,(a,b,c,d) in boxes.items():
  if ref[0] in 'UCROYDJ' and not ref.startswith(('C','R','D')) and ref!='J1' or ref=='PS1':
   p=next(p for p in pads if p['ref']==ref and p['pin']==1)
   x,y=p['x'],p['y']
   for u,v in {'J2':[(106.75,40.75)],'J3':[(97.65,5)],'J4':[(86.75,31)],'PS1':[(86.96,46.1)]}.get(ref,[])+[(x,y+1),(x-1.35,y),(x+1.35,y),(x,y-1),(x,y+1.4),(x-1,y+1),(x+1,y-1),(x-1.6,y),(x,y-1.5),(x-1.6,y+1.2)]:
    if (a-.1<u<c+.1 and b-.1<v<d+.1) or not (.6<u<117.4 and .6<v<51.4):continue
    g=circle(u,v,.37)
    if not any(g.intersects(o) for o in occupied):occupied.append(g);dots.append((u,v));break
   else:print('dot absent',ref)
 for ref in sorted(parts,key=lambda r:(r[0] in 'RC',r)):
  if ref in ['J1','J2']:continue
  a,b,c,d=boxes[ref];x=(a+c)/2;y=(b+d)/2
  h=.78 if ref[0] in 'RCD' else .91
  opts=[(x,d+.87,False),(x,b-.87,False),(a-.88,y,True),(c+.88,y,True)]
  if d-b>c-a:opts=opts[2:]+opts[:2]
  for u,v,r in opts+[(x,d+1.4,False),(x,b-1.4,False),(a-1.8,y,False),(c+1.8,y,False)]:
   if put(u,v,ref,h,r):labels[ref]=(u,v,r);break
 return marks,labels,dots
def csvout(file,head,rows):
 with open(file,'w') as f:
  w=csv.writer(f); w.writerow(head.split());w.writerows(rows)
def manufacture():
 for z,file in enumerate(['7075-L1.GTL','7075-L4.GBL','7075-L2.G1','7075-L3.G2']):
  f=Film(file)
  if z>=2:
   for n,l,a,b in planes:
    if l==z:f.dot((a+b)/2,26,b-a,51)
   f.data.append('%LPC*%')
   for m,x,y,d,h in plated:
    if not any(l==z and m==n and a<x<b for n,l,a,b in planes):f.dot(x,y,d+.41)
   for x,y,d in holes:f.dot(x,y,6.6)
   f.data.append('%LPD*%')
  if not z:
   for p in pads:
    if not p['d']:f.dot(p['x'],p['y'],p['w'],p['h'])
  for m,x,y,d,h in plated:f.dot(x,y,d)
  for n,w,l,line in traces:
   if l==z:f.trace(line,w)
  f.end()
 for z,file in enumerate(['7075.GTS','7075.GBS','7075.GTP']):
  f=Film(file)
  for p in pads:
   x,y,w,h,d=(p[k] for k in ['x','y','w','h','d'])
   if z==2:
    if d:continue
    if p['ref']=='U1' and p['pin']==61:
     for i in [-.81,.81]:
      for j in [-.81,.81]:f.dot(x+i,y+j,1.33,1.33)
    else:f.dot(x,y,w*.96,h*.96)
   elif d:f.dot(x,y,w+.1)
   elif z==0:f.dot(x,y,w+.05,h+.05)
  f.end()
 f=Film('7075.GKO');f.trace([(0,0),(118,0),(118,52),(0,52),(0,0)],.1);f.end()
 f=Film('7075.GTO');marks,labels,dots=legend()
 print(len(labels),'screen refs',len(dots),'polarity dots')
 for line in marks:f.trace(line,.14)
 for x,y in dots:f.dot(x,y,.43)
 for y in [1,39,40,41,42]:f.trace([(79,y-.3),(79,y+.3)],.22)
 f.end()
 f=Film('7075.GBO')
 for x,y,s,h in [(38,41,'J1     /     DD50     PLUG',1.8),(60.16,37,'1',1.1),(15.84,37,'17',1.1),(60.16,19,'34',1.1),(15.84,19,'50',1.1),(38,11,'SOLARTRON     70754',1.6),(38,6,'SKB     /     METER FACE',1),(79,26,'ISOLATION',1)]:
  for line in txt(x,y,s,h,True,x==79):f.trace(line,.17)
 f.end()
 for name,drills in [('PTH',[(x,y,d) for n,x,y,w,d in plated]),('NPTH',holes)]:
  bits=sorted(set(d for x,y,d in drills));tools=['T%02d'%(i+1) for i in range(len(bits))]
  a=['M48',';TYPE='+name,'METRIC,TZ']+[t+'C%.3f'%d for t,d in zip(tools,bits)]+['%','G05']
  for t,d in zip(tools,bits):
   a+=[t]+['X%.5fY%.5f'%(x,y) for x,y,h in drills if h==d]
  (fab/('7075-'+name+'.drl')).write_text('\n'.join(a+['M30','']))
 with zipfile.ZipFile(out/'gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
  for path in sorted(fab.iterdir()):z.write(path,path.name)
 csvout(out/'netlist.csv','ref pin net x_mm y_mm side',[(p['ref'],p['pin'],p['net'],p['x'],p['y'],'through' if p['d'] else 'top') for p in pads if p['net']])
 csvout(out/'bom.csv','ref value mpn lcsc footprint',[(p['name'],p['value'],p['mpn'],p['lcsc'],p['footprint']) for p in parts.values()])
 desc=dict(mcu='U1',dsub='J1',usb='J2',dsub_side='bottom',usb_side='top',isolators=['OK'+str(i) for i in range(1,8)]+['PS1'],tools=['tscircuit 0.0.3386','@tscircuit/core 0.0.2554','Node.js 22.24.0','Python 3.12.3','Shapely 2.2.0','ReportLab 5.2.0','Gerbonara 1.6.3','Custom grid router 1.0'])
 (out/'design.json').write_text(json.dumps(desc,indent=2)+'\n')
 Path('finished.json').write_text(json.dumps(dict(pads=pads,traces=traces,vias=vias,planes=planes,holes=holes,boxes=boxes,parts=parts)))
if __name__=='__main__':manufacture()
