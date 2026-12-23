from gerbonara import GerberFile,ExcellonFile
import shapely as sh
from shapely.geometry import Point,box,LineString
from pathlib import Path
import csv,collections
import networkx as nx
def read(f):
 g=GerberFile.open('fab/'+f)
 last=True;group=[];r=sh.Polygon()
 for o in g.objects:
  for p in o.to_primitives():
   if p.polarity_dark!=last:
    m=sh.union_all(group);r=r.union(m) if last else r.difference(m)
    group=[];last=not last
   if hasattr(p,'r'):a=Point(p.x,p.y).buffer(p.r,32)
   elif hasattr(p,'x1'):a=LineString([(p.x1,p.y1),(p.x2,p.y2)]).buffer(p.width/2,16)
   else:a=box(p.x-p.w/2,p.y-p.h/2,p.x+p.w/2,p.y+p.h/2)
   group.append(a)
 return r.union(sh.union_all(group))
def verify():
 graph=nx.Graph();trees=[]
 for l,file in enumerate(['7075-L1.GTL','7075-L2.G1','7075-L3.G2','7075-L4.GBL']):
  s=read(file)
  elements=sh.get_parts(s)
  print(file,len(elements),'copper islands')
  trees.append(sh.STRtree(elements))
  graph.add_nodes_from((l,i) for i in range(len(elements)))
  for a in ExcellonFile.open('fab/7075-NPTH.drl').objects:
   assert s.distance(Point(a.x,a.y))>3.24
 for h in ExcellonFile.open('fab/7075-PTH.drl').objects:
  p=Point(h.x,h.y)
  for l,t in enumerate(trees):
   j,=t.query(p,predicate='intersects')
   if l==0:k=(0,j)
   else:graph.add_edge(k,(l,j))
 islands={k:i for i,c in enumerate(nx.connected_components(graph)) for k in c}
 bynet=collections.defaultdict(set);byc=collections.defaultdict(set)
 for row in csv.DictReader(open('../output/netlist.csv')):
  n=row['net'];p=Point(float(row['x_mm']),float(row['y_mm']))
  j,=trees[0].query(p,predicate='intersects');c=islands[(0,j)]
  bynet[n].add(c);byc[c].add(n)
 for d in [bynet,byc]:
  for k,v in d.items():assert len(v)==1,(k,v)
 print(len(bynet),'connected nets verified against CAM, no opens or shorts')
 from extract import pads,parts
 for p in pads:
  if not p['net']:
   j,=trees[0].query(Point(p['x'],p['y']),predicate='intersects')
   assert islands[0,j] not in byc
 assert len(set(islands.values()))==len(bynet)+sum(not p['net'] for p in pads)
 for r in parts:
  domains={p['x']<79 for p in pads if p['ref']==r}
  assert (len(domains)==2)==r.startswith(('PS','OK'))
 for s in ['GTS','GBS','GTP','GBO','GTO','GKO']:
  g=GerberFile.open('fab/7075.'+s)
  print(s,len(g.objects))
if __name__=='__main__':verify()
