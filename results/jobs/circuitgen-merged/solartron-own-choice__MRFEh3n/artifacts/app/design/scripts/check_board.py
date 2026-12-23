"""Independent checks on the finished board: net-by-net comparison with the schematic netlist, and the
real copper-to-copper gap between the two isolated domains on every layer.  check_board.py board netlist"""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pcbnew as pn
from sexp import parse
b=pn.LoadBoard(sys.argv[1]); H=os.path.dirname(os.path.abspath(__file__))
sch={}
for s in parse(open(sys.argv[2]).read()):
    if isinstance(s,list) and s[0]=='nets':
        for n in s[1:]:
            nm=str(next(i[1] for i in n if isinstance(i,list) and i[0]=='name'))
            for i in n:
                if isinstance(i,list) and i[0]=='node': sch[(str(i[1][1]),str(i[2][1]))]=nm
brd={}
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNumber(): brd.setdefault((f.GetReference(),p.GetNumber()),set()).add(p.GetNetname())
bad=[(k,sch.get(k),v) for k,v in brd.items() if v!={sch.get(k,'')}]+[(k,v,None) for k,v in sch.items() if k not in brd]
print('pads',len(brd),'schematic pins',len(sch),'mismatches',bad)
d=json.load(open(H+'/domains.json')); iso=set(d['iso']); usb=set(d['usb'])
for l in(pn.F_Cu,pn.In1_Cu,pn.In2_Cu,pn.B_Cu):
    A,B=pn.SHAPE_POLY_SET(),pn.SHAPE_POLY_SET(); unk=0
    its=list(b.GetTracks())+[p for f in b.GetFootprints() for p in f.Pads()]
    for i in its:
        if not i.IsOnLayer(l): continue
        S=A if i.GetNetname() in iso else B if i.GetNetname() in usb else None
        if S is None: unk+=1; continue
        i.TransformShapeToPolygon(S,l,0,2000,pn.ERROR_INSIDE)
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(l): (A if z.GetNetname() in iso else B).Append(z.GetFilledPolysList(l))
    A.Simplify(); B.Simplify(); lo,hi=0,pn.FromMM(20)
    while hi-lo>1000:
        m=(lo+hi)//2; C=pn.SHAPE_POLY_SET(A); C.Inflate(m,pn.CORNER_STRATEGY_ROUND_ALL_CORNERS,2000); C.BooleanIntersection(B)
        if C.OutlineCount(): hi=m
        else: lo=m
    print(b.GetLayerName(l),'meter/USB copper gap %.2f mm'%pn.ToMM(lo),'items without a domain:',unk)
