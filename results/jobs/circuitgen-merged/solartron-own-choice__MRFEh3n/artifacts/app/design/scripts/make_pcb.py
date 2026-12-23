"""Step 1 of the layout: board outline, placement, hand-made copper (RP2354A core supply after the
Raspberry Pi RP2350A minimal board), planes, isolation keep-out.  Output: layout_unrouted.kicad_pcb"""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pcbnew as pn
from sexp import parse
from pinmap import *
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..')
OX,OY,W,H=100.0,100.0,98.0,67.0      # board corner in KiCad coordinates, size
YB=43.3                              # centre line of the isolation barrier
MX,MY=46.0,58.2                      # RP2354A centre
mm=pn.FromMM
P=lambda x,y: pn.VECTOR2I(mm(OX+x),mm(OY+y))
b=pn.CreateEmptyBoard(); b.SetCopperLayerCount(4)
ds=b.GetDesignSettings()
b.SetLayerName(pn.In1_Cu,'GND.Cu'); b.SetLayerName(pn.In2_Cu,'PWR.Cu')
b.SetLayerType(pn.In1_Cu,pn.LT_POWER); b.SetLayerType(pn.In2_Cu,pn.LT_POWER)
ds.SetAuxOrigin(P(0,H)); ds.SetGridOrigin(P(0,H)); ds.SetBoardThickness(mm(1.6))
# ---------- netlist ----------
N=parse(open(sys.argv[1]).read())
comps={}; nets={}
for sec in N:
    if isinstance(sec,list) and sec[0]=='components':
        for c in sec[1:]:
            f={i[0]:i for i in c if isinstance(i,list)}
            sp=next((i for i in c if isinstance(i,list) and i[0]=='sheetpath'),None)
            comps[str(f['ref'][1])]=dict(value=str(f['value'][1]),fp=str(f['footprint'][1]),path=str(next(i[1] for i in sp[1:] if i[0]=='tstamps'))+str(f['tstamps'][1]),
              sheet=str(next(i[1] for i in sp[1:] if i[0]=='names')),ds=str(f['datasheet'][1]) if 'datasheet' in f else '',props={str(i[1][1]):str(i[2][1]) for i in c if isinstance(i,list) and i[0]=='property' and len(i)>2})
    if isinstance(sec,list) and sec[0]=='nets':
        for n in sec[1:]:
            nm=str(next(i[1] for i in n if isinstance(i,list) and i[0]=='name'))
            for i in n:
                if isinstance(i,list) and i[0]=='node': nets[(str(i[1][1]),str(i[2][1]))]=nm
net={}
def NET(n):
    if n not in net: net[n]=pn.NETINFO_ITEM(b,n); b.Add(net[n])
    return net[n]
def short(s): # full name of a sheet-local net
    return next(n for n in set(nets.values()) if n==s or n.endswith('/'+s))
io=pn.PCB_IO_KICAD_SEXPR(); F={}
def place(ref,x,y,rot=0,bottom=False):
    c=comps[ref]; lib,n=c['fp'].split(':')
    f=io.FootprintLoad(f'{D}/lib/solartron.pretty' if lib=='solartron' else f'/usr/share/kicad/footprints/{lib}.pretty',n)
    f.SetFPID(pn.LIB_ID(lib,n)); f.SetReference(ref); f.SetValue(c['value']); f.SetPath(pn.KIID_PATH(c['path']))
    f.SetSheetname(c['sheet'])
    for k in('MPN','LCSC'):
        if k in c['props']: f.SetField(k,c['props'][k]); fl=[q for q in f.GetFields() if q.GetName()==k][0]; fl.SetVisible(False); fl.SetLayer(pn.F_Fab)
    b.Add(f); f.SetPosition(P(x,y))
    if bottom: f.Flip(P(x,y),pn.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(rot)
    for p in f.Pads():
        k=nets.get((ref,p.GetNumber()))
        if k: p.SetNet(NET(k))
    f.SetField('Datasheet',c['ds']); q=[z for z in f.GetFields() if z.GetName()=='Datasheet'][0]; q.SetVisible(False)
    F[ref]=f; return f
# ---------- outline ----------
r=pn.PCB_SHAPE(b,pn.SHAPE_T_RECT); r.SetStart(P(0,0)); r.SetEnd(P(W,H)); r.SetLayer(pn.Edge_Cuts); r.SetWidth(mm(0.1)); b.Add(r)
# ---------- meter side ----------
CX=49.0
place('J3',CX,9.0,180,True)   # 180: KiCad's flip leaves the part turned; pin 1 = upper right seen from outside
CY=26.5
XC={'U17':83.5,'U16':72.3,'U15':61.1,'U11':48.6,'U12':35.0,'U14':22.6,'U13':11.4}
for i,u in enumerate(CHAIN165):
    x=XC[u]; place(u,x,CY,270)
    place(f'RN{4*i+2}',x,CY-6.0,270); place(f'RN{4*i+4}',x,CY-10.0,270)   # D4-D7 series / pull-down
    place(f'RN{4*i+1}',x,CY+6.0,270); place(f'RN{4*i+3}',x,CY+10.0,270)   # D0-D3
    place(f'C{32+i}',x+4.45,CY+5.3,270)
for u,c in(('U11','C30'),('U12','C31')): place(u,XC[u],CY,270); place(c,XC[u]+4.45,CY-7.3,90)
XO={'U10':28.5,'U8':34.9,'U6':41.3,'U5':47.7,'U7':54.1,'U9':66.7}
for u,c,rr in(('U8','C23','R12'),('U6','C21','R10'),('U5','C20','R9'),('U7','C22','R11')):
    x=XO[u]; place(u,x,YB,90); place(c,x-2.75,YB-3.3,270); place(rr,x+1.27,49.25,90)
for u,c,rr in(('U9','C24','R13'),('U10','C25','R14')):
    x=XO[u]; place(u,x,YB,270); place(c,x+2.75,YB+3.6,90); place(rr,x-1.27,37.7,90)
place('Q1',30.8,36.6,0)
place('R17',37.6,37.6,90)
place('Q2',48.6,36.3,90); place('R18',52.0,36.4,90); place('R20',45.6,36.4,90); place('R19',43.2,36.4,90)
place('U4',91.0,YB+5.08,90)
place('FB2',87.35,34.4,180); place('C27',87.35,37.7,270)
place('C28',82.7,39.55,0); place('R15',77.7,39.55,0); place('D2',73.5,39.55,180)
place('R16',69.6,37.6,90)
place('R21',86.6,6.2,0); place('C29',86.6,9.4,0)
# ---------- USB side ----------
T=lambda x,y:(MX-y,MY+x)                          # reference board (MCU at 0,0) -> this board, turned 90 deg clockwise
def ref(r_,x,y,rot): X,Y=T(x,y); place(r_,X,Y,rot-90)
ref('U1',0,0,0)
for r_,x,y,a in(('C4',2.0,-4.61,0),('C5',2.0,-5.55,0),('C6',4.2,-5.05,-90),('R4',4.2,-6.9,-90),('L1',2.0,-7.2,0),('R2',-1.1,-7.4,-90),('R3',-0.1,-7.4,-90),
  ('C7',-2.1,-7.4,90),('C8',-6.485,-3.4,180),('C9',7.085,0.4,0),('C10',-6.485,1.4,180),('C11',5.685,4.0,0),('C12',6.485,-3.0,0),('C13',-1.8,6.08,-90),
  ('C15',-6.48,-1.0,180),('C16',0.8,6.88,-90),('C17',7.08,-0.6,0),('R7',-0.4,6.9,90),('C18',-1.4,9.0,0),('C19',1.58,9.0,180),('Y1',0,12.4,0)): ref(r_,x,y,a)
place('C14',58.4,51.6,0)
place('J1',72.5,57.4,0); place('U3',60.6,57.4,180)
place('R1',63.0,62.3,90); place('C1',60.6,62.3,90)
place('F1',83.6,55.2,0); place('U2',91.3,57.2,0); place('C2',87.0,58.6,270); place('C3',95.2,58.4,270)
place('C26',87.0,47.2,90); place('FB1',87.0,51.0,90)
place('SW1',8.0,51.0,0); place('SW2',8.0,60.5,0); place('R5',14.6,50.6,0); place('R6',14.6,60.1,0)
place('J2',21.4,50.2,0); place('R8',22.0,63.5,0); place('D1',17.6,63.5,0)
missing=set(comps)-set(F); assert not missing,missing
# ---------- hand-made copper round the RP2354A ----------
nm={'+3V3':'+3V3','+1V1':'+1V1','GND':'GND','AVDD':short('VREG_AVDD'),'LX':short('VREG_LX'),'XIN':short('XIN'),'XOUT':short('XOUT'),'X2':nets[('Y1','3')],'DP':short('USB_DP'),'DM':short('USB_DM')}
def trk(n,pts,w,l=pn.F_Cu,tr=True):
    for a,c in zip(pts,pts[1:]):
        t=pn.PCB_TRACK(b); t.SetStart(P(*(T(*a) if tr else a))); t.SetEnd(P(*(T(*c) if tr else c))); t.SetWidth(mm(w)); t.SetLayer(l); t.SetNet(NET(nm.get(n,n))); t.SetLocked(True); b.Add(t)
def via(n,x,y,d=0.6,h=0.3,tr=True):
    v=pn.PCB_VIA(b); v.SetPosition(P(*(T(x,y) if tr else (x,y)))); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(NET(nm.get(n,n))); v.SetLocked(True); b.Add(v)
p3='+3V3'
trk(p3,[(0,-2.7),(0,-3.9),(-0.4,-4.3),(-2.1,-6.0),(-2.1,-6.92)],0.15); trk(p3,[(-0.4,-2.7),(-0.4,-4.3)],0.15); trk(p3,[(0,-2.7),(-0.4,-2.7)],0.2)
trk(p3,[(-1.2,2.6),(-1.2,4.6),(-1.8,5.2),(-1.8,5.6),(-2.7,5.6)],0.2); trk(p3,[(2.424,2.6),(2.8,3.0),(2.8,3.438),(3.638,3.438),(4.2,4.0),(5.2,4.0)],0.2)
trk(p3,[(2.6,0),(5.2,0),(5.6,0.4),(6.6,0.4)],0.2); trk(p3,[(3.438,-2.4),(4.6,-2.4),(5.2,-3.0),(6.0,-3.0)],0.15); trk(p3,[(-2.6,1.2),(-5.8,1.2),(-6.0,1.4)],0.2)
trk(p3,[(3.45,-2.8),(3.45,-2.4)],0.2); trk(p3,[(-3.45,-2.8),(-4.6,-2.8),(-5.2,-3.4),(-6.0,-3.4)],0.2)
g_='GND'
for pts,w,v in(([(-2.1,-7.88),(-2.1,-8.6)],.2,(-2.1,-8.6)),([(-1.8,6.56),(-1.8,7.3)],.2,(-1.8,7.3)),([(0.8,7.36),(1.6,7.4)],.2,(1.6,7.4)),([(-6.96,-1.0),(-7.7,-1.0)],.2,(-7.7,-1.0)),
  ([(7.56,-0.6),(8.0,-0.6)],.2,None),([(7.56,0.4),(8.0,0.4)],.2,None),([(6.96,-3.0),(7.6,-3.5)],.2,(7.6,-3.5)),([(-6.97,-3.4),(-6.97,-4.2)],.2,(-6.97,-4.2)),([(-6.97,1.4),(-7.7,1.4)],.2,(-7.7,1.4)),
  ([(6.17,4.0),(6.9,4.0)],.2,(6.9,4.0)),([(4.2,-4.57),(4.2,-4.2),(3.85,-3.85)],.4,(3.85,-3.85)),([(-1.88,9.0),(-2.6,9.0)],.2,(-2.6,9.0)),([(2.08,9.0),(2.8,9.0)],.2,(2.8,9.0))):
    for a,c in zip(pts,pts[1:]):
        if a!=c:
            if a[0]!=c[0] and a[1]!=c[1] and abs(abs(a[0]-c[0])-abs(a[1]-c[1]))>1e-6: trk(g_,[a,(c[0],a[1]),c],w)
            else: trk(g_,[a,c],w)
    if v: via(g_,*v)
trk(g_,[(8.0,-0.6),(8.0,0.4)],0.2); via(g_,8.0,-0.1)
via(g_,3.1,-4.9); via(g_,3.1,-5.5)
for x in(-1.2,0,1.2):
    for y in(-1.2,0,1.2): via(g_,x,y)
for a,v in(((-2.1,-6.92),(-2.9,-6.92)),((6.61,0.4),(6.61,1.2)),((5.21,4.0),(5.21,4.8)),((6.0,-3.0),(6.0,-2.2)),((-6.0,1.4),(-6.0,2.2)),((-6.0,-3.4),(-6.0,-4.2)),((4.2,-7.375),(4.2,-8.15))):
    trk(p3,[a,v],0.3); via(p3,*v)
via(p3,-2.7,5.6)
for x in(-2.52,2.52):
    for y in(-2.52,2.52): via(p3,x,y,0.5,0.25)
trk(p3,[(1.6,-4.55),(1.6,-2.52),(2.52,-2.52)],0.2)
trk('LX',[(2.0,-3.45),(2.0,-6.1),(2.7,-6.8),(2.7,-7.2)],0.3); trk(g_,[(2.4,-3.45),(2.4,-4.5),(2.515,-4.615),(2.515,-5.55)],0.2)
trk('+1V1',[(1.25,-7.2),(1.25,-5.55)],0.4); trk('+1V1',[(1.485,-5.55),(0.5,-5.55)],0.3)
trk('+1V1',[(-2.0,-2.0),(2.0,-2.0),(2.0,2.0),(-2.0,2.0),(-2.0,-2.0)],0.25)
c1='+1V1'
trk(c1,[(0,3.438),(0,5.1),(0.2,5.3),(0.2,5.8)],0.2); trk(c1,[(0.2,5.8),(0.8,6.4)],0.15); trk(c1,[(1.2,-3.45),(1.175,-4.125),(0.925,-4.375),(0.925,-5.125)],0.15)
trk(c1,[(3.438,-0.4),(6.4,-0.4),(6.6,-0.6)],0.2); trk(c1,[(-3.438,-0.8),(-5.0,-0.8),(-5.2,-1.0),(-6.0,-1.0)],0.2)
for v in((0.5,-2.15),(5.8,-0.4),(-5.2,-1.0),(0.5,-5.8),(0.2,2.15),(-2.15,-0.8),(0.2,5.8),(0.5,-5.2),(2.15,-0.4)): via(c1,*v,0.5,0.25)
B_=pn.B_Cu
trk(c1,[(0.5,-2.15),(0.5,-5.8)],0.6,B_); trk(c1,[(-5.2,-1.0),(-5.0,-0.8),(-2.15,-0.8)],0.6,B_); trk(c1,[(0.2,2.15),(0.2,5.8)],0.6,B_); trk(c1,[(5.8,-0.4),(2.15,-0.4)],0.6,B_)
trk('AVDD',[(2.8,-3.438),(2.8,-3.6)],0.2); trk('AVDD',[(2.8,-3.6),(3.64,-4.44),(3.64,-4.97),(4.2,-5.53)],0.15); trk('AVDD',[(4.2,-5.53),(4.2,-6.39)],0.2)
trk('XIN',[(-0.8,3.438),(-0.8,5.4),(-1.0,5.6),(-1.0,8.92),(-0.1,9.82),(-0.1,12.3),(-1.05,13.25)],0.15); trk('XOUT',[(-0.4,3.438),(-0.4,6.4)],0.15)
trk('X2',[(-0.4,7.37),(-0.4,7.49),(1.11,9.0),(0.912,9.0),(0.4,9.512),(0.4,11.05),(0.9,11.55)],0.15)
trk('DP',[(0.4,-3.45),(0.4,-4.0),(-1.1,-5.5),(-1.1,-6.92)],0.15); trk('DM',[(0.8,-3.45),(0.775,-4.101),(-0.1,-4.976),(-0.1,-6.92)],0.15)
def zone(n,layers,pts,pr=0,clr=0.2,mw=0.2,solid=False,tr=False,holes=(),name=''):
    z=pn.ZONE(b); ls=pn.LSET()
    for l in layers: ls.addLayer(l)
    z.SetLayerSet(ls); o=z.Outline(); o.NewOutline()
    for q in pts: o.Append(P(*(T(*q) if tr else q)))
    for h in holes:
        o.NewHole()
        for q in h: o.Append(mm(OX+q[0]),mm(OY+q[1]),0,o.HoleCount(0)-1)
    if n: z.SetNet(NET(nm.get(n,n)))
    z.SetAssignedPriority(pr); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(mw)); z.SetPadConnection(pn.ZONE_CONNECTION_FULL if solid else pn.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(max(0.3,mw))); z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName(name); b.Add(z); return z
f_=[pn.F_Cu]
sq=lambda a:[(a,a),(-a,a),(-a,-a),(a,-a)]
zone(p3,f_,sq(2.8),11,.15,.15,True,True,name='3V3 ring'); zone(c1,f_,sq(2.2),13,.15,.2,False,True,name='1V1 ring')
zone(p3,f_,[(1.5,-2.7),(1.5,-4.05),(1.25,-4.3),(1.25,-4.85),(1.7,-4.85),(1.7,-2.7)],17,.13,.15,True,True,name='VREG_VIN')
zone(g_,f_,[(2.3,-3.15),(2.3,-4.85),(2.45,-4.85),(2.45,-5.3),(2.3,-5.3),(2.3,-5.8),(3.1,-5.8),(3.4,-5.5),(3.4,-4.75),(2.5,-3.85),(2.5,-3.15)],14,.13,.15,True,True,name='VREG_PGND')
zone('LX',f_,[(1.9,-3.15),(1.9,-3.95),(1.85,-4.0),(1.85,-6.15),(2.35,-6.65),(2.35,-8.05),(3.05,-8.05),(3.05,-6.35),(2.75,-6.05),(2.3,-6.05),(2.15,-5.9),(2.15,-4.0),(2.1,-3.95),(2.1,-3.15)],15,.13,.15,True,True,name='VREG_LX')
zone(c1,f_,[(1.65,-5.3),(1.65,-8.05),(0.95,-8.05),(0.95,-6.2),(1.25,-5.9),(1.25,-5.75),(1.05,-5.75),(0.7,-6.1),(0.5,-6.1),(0.2,-5.8),(0.2,-5.2),(0.5,-4.9),(1.0,-4.9),(1.0,-5.1),(1.55,-5.1),(1.55,-5.3)],16,.13,.15,True,True,name='VREG_VOUT')
# ---------- planes ----------
GAP=2.4; E_=0.5
usb=[(E_,YB+GAP),(W-E_,YB+GAP),(W-E_,H-E_),(E_,H-E_)]; met=[(E_,E_),(W-E_,E_),(W-E_,YB-GAP),(E_,YB-GAP)]
zone('GND',[pn.In1_Cu],usb,0,.25,.25,name='GND plane'); zone('GNDISO',[pn.In1_Cu],met,0,.25,.25,name='GNDISO plane')
zone('+3V3',[pn.In2_Cu],usb,0,.25,.25,name='3V3 plane'); zone('+5V_ISO',[pn.In2_Cu],met,0,.25,.25,name='5V_ISO plane')
k=pn.ZONE(b); k.SetIsRuleArea(True); ls=pn.LSET()
for l in(pn.F_Cu,pn.In1_Cu,pn.In2_Cu,pn.B_Cu): ls.addLayer(l)
k.SetLayerSet(ls); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowZoneFills(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
o=k.Outline(); o.NewOutline()
for q in((0,YB-GAP),(W,YB-GAP),(W,YB+GAP),(0,YB+GAP)): o.Append(P(*q))
k.SetZoneName('ISOLATION BARRIER'); b.Add(k)
# keep-away areas for the autorouter only (removed by finish_pcb.py)
def keep(layers,pts,nm_):
    k=pn.ZONE(b); k.SetIsRuleArea(True); ls=pn.LSET()
    for l in layers: ls.addLayer(l)
    k.SetLayerSet(ls); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowZoneFills(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    o=k.Outline(); o.NewOutline()
    for q in pts: o.Append(P(*q))
    k.SetZoneName('TEMP '+nm_); b.Add(k)
keep((pn.F_Cu,pn.B_Cu),[T(*q) for q in((0.2,-8.3),(4.9,-8.3),(4.9,-3.95),(1.05,-3.95),(1.05,-5.0),(0.2,-5.0))],'regulator')
keep((pn.F_Cu,),[T(*q) for q in((-2.95,-2.95),(2.95,-2.95),(2.95,2.95),(-2.95,2.95))],'under MCU')
import math
for s in(-1,1):   # screw heads
    keep((pn.F_Cu,pn.B_Cu),[(CX+s*30.555+4.2*math.cos(i*math.pi/8),9+4.2*math.sin(i*math.pi/8)) for i in range(16)],'screw')

b.BuildConnectivity()
j3=F['J3']; print('J3 side',b.GetLayerName(j3.GetLayer()),[(p.GetNumber(),round(pn.ToMM(p.GetPosition().x)-OX,2),round(pn.ToMM(p.GetPosition().y)-OY,2)) for p in j3.Pads() if p.GetNumber() in('1','17','18','34','50')])
pn.SaveBoard(os.path.join(D,'layout_unrouted.kicad_pcb'),b)
