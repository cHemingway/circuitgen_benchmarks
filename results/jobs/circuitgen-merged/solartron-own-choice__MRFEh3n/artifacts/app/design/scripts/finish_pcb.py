"""Step 3: ground pours, silkscreen, reference text.  Usage: finish_pcb.py routed.kicad_pcb out.kicad_pcb"""
import sys,math
import pcbnew as pn
OX=OY=100.0; W,H=98.0,67.0; YB,GAP,E_=43.3,2.4,0.5; MX,MY=46.0,58.2; CX=49.0
b=pn.LoadBoard(sys.argv[1]); mm=pn.FromMM; P=lambda x,y:pn.VECTOR2I(mm(OX+x),mm(OY+y)); TM=pn.ToMM
T=lambda x,y:(MX-y,MY+x)
for z in list(b.Zones()):
    if z.GetIsRuleArea() and z.GetZoneName().startswith('TEMP'): b.Delete(z)
def outline(o,pts,holes=()):
    o.NewOutline()
    for q in pts: o.Append(P(*q))
    for h in holes:
        o.NewHole()
        for q in h: o.Append(mm(OX+q[0]),mm(OY+q[1]),0,o.HoleCount(0)-1)
def pour(net,layer,pts,holes,name):
    z=pn.ZONE(b); z.SetLayer(layer); outline(z.Outline(),pts,holes); z.SetNet(b.FindNet(net)); z.SetAssignedPriority(0)
    z.SetLocalClearance(mm(.25)); z.SetMinThickness(mm(.25)); z.SetPadConnection(pn.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(.3))
    z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName(name); b.Add(z)
usb=[(E_,YB+GAP),(W-E_,YB+GAP),(W-E_,H-E_),(E_,H-E_)]; met=[(E_,E_),(W-E_,E_),(W-E_,YB-GAP),(E_,YB-GAP)]
# regulator island and the supply rings keep their own copper; the pour stays outside them
notch=[[T(*q) for q in((0.1,-8.4),(5.1,-8.4),(5.1,-3.0),(3.0,-3.0),(3.0,3.0),(-3.0,3.0),(-3.0,-3.0),(0.1,-3.0))]]
pour('GND',pn.F_Cu,usb,notch,'GND top'); pour('GND',pn.B_Cu,usb,(),'GND bottom'); pour('GNDISO',pn.F_Cu,met,(),'GNDISO top'); pour('GNDISO',pn.B_Cu,met,(),'GNDISO bottom')
for s in(-1,1):          # no ground pour under the jackscrew heads (they are at chassis potential)
    k=pn.ZONE(b); k.SetIsRuleArea(True); ls=pn.LSET()
    for l in(pn.F_Cu,pn.B_Cu): ls.addLayer(l)
    k.SetLayerSet(ls); k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); k.SetDoNotAllowZoneFills(True)
    outline(k.Outline(),[(CX+s*30.555+4.2*math.cos(i*math.pi/16),9+4.2*math.sin(i*math.pi/16)) for i in range(32)]); k.SetZoneName('JACKSCREW HEAD'); b.Add(k)
# ---------- silkscreen ----------
F={f.GetReference():f for f in b.GetFootprints()}
def bb(i,g=0.0): q=i.GetBoundingBox(); return [TM(q.GetLeft())-OX-g,TM(q.GetTop())-OY-g,TM(q.GetRight())-OX+g,TM(q.GetBottom())-OY+g]
obs={pn.F_SilkS:[],pn.B_SilkS:[]}
for f in F.values():
    for p in f.Pads():
        for sl,cu in((pn.F_SilkS,pn.F_Cu),(pn.B_SilkS,pn.B_Cu)):
            if p.IsOnLayer(cu): obs[sl].append(bb(p,.2))
    for g in f.GraphicalItems():
        if g.GetLayer() in obs and g.GetClass()!='PCB_TEXT':
            if g.GetShape()==pn.SHAPE_T_SEGMENT or g.GetShape()==pn.SHAPE_T_POLY: obs[g.GetLayer()].append(bb(g,.12))
            else: q=bb(g,.12); w=.3; obs[g.GetLayer()]+= [[q[0],q[1],q[2],q[1]+w],[q[0],q[3]-w,q[2],q[3]],[q[0],q[1],q[0]+w,q[3]],[q[2]-w,q[1],q[2],q[3]]]
def free(r,l): return r[0]>.4 and r[1]>.4 and r[2]<W-.4 and r[3]<H-.4 and not any(r[0]<o[2] and r[2]>o[0] and r[1]<o[3] and r[3]>o[1] for o in obs[l])
def text(s,x,y,h=1.0,layer=pn.F_SilkS,just=0,rot=0,force=False):
    t=pn.PCB_TEXT(b); t.SetText(s); t.SetLayer(layer); t.SetTextSize(pn.VECTOR2I(mm(h),mm(h))); t.SetTextThickness(mm(max(.13,h*.15))); t.SetPosition(P(x,y)); t.SetMirrored(layer==pn.B_SilkS); t.SetTextAngleDegrees(rot)
    t.SetHorizJustify({0:pn.GR_TEXT_H_ALIGN_CENTER,-1:pn.GR_TEXT_H_ALIGN_LEFT,1:pn.GR_TEXT_H_ALIGN_RIGHT}[just]); r=bb(t)
    if not free(r,layer): print('text clash:',s,[round(v,1) for v in r],[[round(v,1) for v in o] for o in obs[layer] if r[0]<o[2] and r[2]>o[0] and r[1]<o[3] and r[3]>o[1]][:3])
    b.Add(t); obs[layer].append(r)
exec(open(__file__.replace('finish_pcb','silk_text')).read())
hidden=[]
def body(f):
    q=[1e9,1e9,-1e9,-1e9]
    for p in f.Pads(): r=bb(p); q=[min(q[0],r[0]),min(q[1],r[1]),max(q[2],r[2]),max(q[3],r[3])]
    return q
for f in sorted(F.values(),key=lambda f:(-len(f.Pads()),f.GetReference())):
    t=f.Reference(); r_=f.GetReference(); L=pn.B_SilkS if f.IsFlipped() else pn.F_SilkS; t.SetLayer(L); t.SetVisible(True); done=False
    q=body(f); cx,cy=(q[0]+q[2])/2,(q[1]+q[3])/2; t.SetHorizJustify(pn.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pn.GR_TEXT_V_ALIGN_CENTER)
    for h in((1.0,.8) if len(f.Pads())>8 or r_[0] in'JSU' else (.8,.7)):
        t.SetTextSize(pn.VECTOR2I(mm(h),mm(h))); t.SetTextThickness(mm(.13)); cand=[]
        for a in(0,90):
            t.SetTextAngleDegrees(a); t.SetPosition(P(cx,cy)); r=bb(t); w2,h2=(r[2]-r[0])/2,(r[3]-r[1])/2
            for e in(.1,.3,.6,1.0,1.5):
                for u in(0,.4,-.4,.8,-.8,1.3,-1.3,2,-2):
                    cand+=[(e+abs(u)*.4+(a>0)*.3,a,cx+u,q[1]-h2-e),(e+abs(u)*.4+(a>0)*.3,a,cx+u,q[3]+h2+e),(e+abs(u)*.4+.05+(a>0)*.3,a,q[0]-w2-e,cy+u),(e+abs(u)*.4+.05+(a>0)*.3,a,q[2]+w2+e,cy+u)]
            if q[2]-q[0]>3 and q[3]-q[1]>2.4: cand+=[(-1+.1*abs(u)+.1*abs(v)+(a>0)*.05,a,cx+u,cy+v) for u in(0,1,-1,2,-2) for v in(0,1,-1,2,-2)]
        for _,a,x,y in sorted(cand):
            t.SetTextAngleDegrees(a); t.SetPosition(P(x,y)); r=bb(t)
            if free(r,L): done=True; obs[L].append(r); break
        if done: break
    if not done: t.SetVisible(False); hidden.append(r_)
print('refs without room on the silkscreen:',hidden)
b.GetDesignSettings().SetAuxOrigin(P(0,H))
tb=b.GetTitleBlock(); tb.SetTitle('Solartron 7075 isolated USB interface'); tb.SetRevision('A'); tb.SetDate('2026-12-23'); b.SetTitleBlock(tb)
pn.ZONE_FILLER(b).Fill(b.Zones()); pn.SaveBoard(sys.argv[2],b)
