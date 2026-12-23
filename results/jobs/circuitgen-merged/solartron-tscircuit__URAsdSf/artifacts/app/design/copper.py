from extract import *
import shapely as sh
from shapely.geometry import box,Point,LineString
from itertools import combinations
traces=[]; vias=[]
for l in open('paths'):
 n,w,*a=l.split()
 points=[]
 for x,y,z in zip(a[::3],a[1::3],a[2::3]):
  q=(int(x)/10,int(y)/10);z=int(z)
  if points and z!=layer:
   assert points[-1]==q
   if len(points)>1:traces.append((n,float(w),layer,points))
   vias.append((n,*q));points=[]
  layer=z;points.append(q)
 if len(points)>1:traces.append((n,float(w),layer,points))
for n,lines in fixed.items():
 for l in lines:traces.append((n,.2,0,l))
# supplemental short ground spokes from the exposed paddle
for x,y,u,v in [(103.2,22,102.4,22),(101.6,25.2,101.6,24.5)]:
 vias.append(('GND_USB',x,y));traces.append(('GND_USB',.36,0,[(x,y),(u,v)]))
def circle(x,y,r):return Point(x,y).buffer(r,quad_segs=32)
def rect(x,y,w,h):return box(x-w/2,y-h/2,x+w/2,y+h/2)
def shape(p):return circle(p['x'],p['y'],p['w']/2) if p['d'] else rect(p['x'],p['y'],p['w'],p['h'])
def pn(p):return p['net'] or 'NC_'+p['ref']+'_'+str(p['pin'])
objs=[[] for i in range(4)]
plated=[]
for p in pads:
 for l in range(4 if p['d'] else 1):objs[l].append((pn(p),shape(p),p['ref']+'.'+str(p['pin'])))
 if p['d']:plated.append((pn(p),p['x'],p['y'],p['w'],p['d']))
for i,(n,w,l,line) in enumerate(traces):objs[l].append((n,LineString(line).buffer(w/2),str(i)))
for i,(n,x,y) in enumerate(vias):
 for l in range(4):objs[l].append((n,circle(x,y,.25),'via'+str(i)))
 plated.append((n,x,y,.5,.25))
# plane voids for unlike-net barrels and mounting screws
planes=[('GND_ISO',2,.5,77.4),('GND_USB',2,80.6,117.5),('V5_ISO',3,.5,77.4),('V3V3',3,80.6,117.5)]
for n,l,a,b in planes:
 g=box(a,.5,b,51.5).difference(sh.union_all([circle(x,y,d/2+.205) for m,x,y,d,h in plated if m!=n]+[circle(x,y,3.3) for x,y,d in holes]))
 objs[l].append((n,g,'plane'))
def validate():
 print('pads',len(pads),'vias',len(vias),'traces',len(traces))
 links=collections.defaultdict(list)
 for l,items in enumerate(objs):
  gs=[g for n,g,t in items]
  tree=sh.STRtree(gs)
  ds=[]
  for i,j in zip(*tree.query(gs,predicate='dwithin',distance=.31)):
   if i<=j:continue
   n,g,t=items[i];m,h,u=items[j]
   if m==n:continue
   d=g.distance(h)
   ds.append(d)
   if d<.1399:print('clearance',l,round(d,4),n,t,m,u,sh.shortest_line(g,h))
  print('minimum',l,min(ds))
  for n in set(n for n,g,t in items):
   uni=sh.union_all([g for m,g,t in items if m==n])
   for g in sh.get_parts(uni):
    links[n].append(set((x,y) for m,x,y,d,h in plated if m==n and g.covers(Point(x,y))))
 for n,v in links.items():
  while len(v)>1:
   i=next((j for j in range(1,len(v)) if v[0]&v[j]),None)
   if i==None:print('open',n,len(v),v[:2]);break
   v[0]|=v.pop(i)
 for n,x,y in vias:
  for p in pads:
   if not p['d'] and shape(p).distance(Point(x,y))<.399:print('via at pad',n,x,y,p['ref'])
 for a,b in combinations(plated,2):
  if math.dist(a[1:3],b[1:3])<.22+(a[-1]+b[-1])/2:print('drill',a,b)
if __name__=='__main__':validate()
