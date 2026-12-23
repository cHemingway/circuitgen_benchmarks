"""Step 2: two-layer negotiated rip-up router (0.1 mm grid) for this board.
Nets with an inner plane only get a short stub and a via.  Usage: router.py in.kicad_pcb out.kicad_pcb"""
import sys,math,json,os,time,random
SEED=int(os.environ.get('SEED','0')); random.seed(SEED)
import numpy as np, numba as nb
import pcbnew as pn
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
G=0.1; OX=OY=100.0; W,H=98.0,67.0; YB,GAP=43.3,2.4
NX,NY=int(round(W/G))+1,int(round(H/G))+1
CLR=0.15; VR,VD=0.3,0.3; EDGE=0.5
PLANE={'GND','+3V3','GNDISO','+5V_ISO'}
WIDE={**{k:.15 for k in('MCU_MISO','MCU_LATCH','MCU_SCK','MCU_MOSI','nMCU_OE','nMCU_DRDY')},'+5V':.4,'VBUS':.4,'Net-(U4-+VIN)':.4,'Net-(U4-+VO)':.4,'GND':.25,'GNDISO':.25,'+3V3':.25,'+5V_ISO':.25}
b=pn.LoadBoard(sys.argv[1]); mm=pn.ToMM
names=[]; idx={}
def nid(n):
    if n not in idx: idx[n]=len(names); names.append(n)
    return idx[n]
nid('')
# object: kind(0 capsule,1 rect) x0 y0 x1 y1 r net layer(0 F,1 B,2 both) hole
obj=[]; pads=[]
for f in b.GetFootprints():
    for p in f.Pads():
        x,y=mm(p.GetPosition().x)-OX,mm(p.GetPosition().y)-OY; sx,sy=mm(p.GetSize().x),mm(p.GetSize().y)
        a=round(p.GetOrientationDegrees())%180
        if a==90: sx,sy=sy,sx
        else: assert a==0,(f.GetReference(),a)
        hole=mm(p.GetDrillSize().x); lay=2 if hole else (0 if p.IsOnLayer(pn.F_Cu) else 1)
        if not hole and not (p.IsOnLayer(pn.F_Cu) or p.IsOnLayer(pn.B_Cu)): continue
        n=nid(p.GetNetname())
        if p.GetNetname()=='' : n=-1-len(pads)
        sh=p.GetShape()
        if sh==pn.PAD_SHAPE_CIRCLE: o=(0,x,y,x,y,sx/2,n,lay,hole)
        elif sh==pn.PAD_SHAPE_OVAL:
            d=abs(sx-sy)/2; o=(0,x-(d if sx>sy else 0),y-(d if sy>sx else 0),x+(d if sx>sy else 0),y+(d if sy>sx else 0),min(sx,sy)/2,n,lay,hole)
        else: o=(1,x-sx/2,y-sy/2,x+sx/2,y+sy/2,0.0,n,lay,hole)
        pads.append((f.GetReference()+'.'+p.GetNumber(),x,y,n,lay,len(obj))); obj.append(o)
for t in b.GetTracks():
    n=nid(t.GetNetname()); s=t.GetStart(); x,y=mm(s.x)-OX,mm(s.y)-OY
    if t.Type()==pn.PCB_VIA_T: obj.append((0,x,y,x,y,mm(t.GetWidth(pn.F_Cu))/2,n,2,mm(t.GetDrill())))
    else: e=t.GetEnd(); obj.append((0,x,y,mm(e.x)-OX,mm(e.y)-OY,mm(t.GetWidth())/2,n,0 if t.GetLayer()==pn.F_Cu else 1,0.0))
CH=next(i for i,n in enumerate(names) if n.endswith('CHASSIS')); CLRCH=0.52
FIX=np.array(obj,float)
@nb.njit(cache=False)
def dist(o,x,y):
    if o[0]==1:
        dx=max(o[1]-x,0.0,x-o[3]); dy=max(o[2]-y,0.0,y-o[4]); return math.sqrt(dx*dx+dy*dy)
    ax,ay,bx,by=o[1],o[2],o[3],o[4]; vx,vy=bx-ax,by-ay; L=vx*vx+vy*vy
    t=0.0 if L==0 else max(0.0,min(1.0,((x-ax)*vx+(y-ay)*vy)/L))
    return math.sqrt((x-ax-t*vx)**2+(y-ay-t*vy)**2)-o[5]
@nb.njit(cache=False)
def stamp(O,net,hw,clr0,vr,vh,G,NX,NY,T,V,sm,own):
    """add 1 to T[layer] where a track centre of 'net' would violate, to V where a via centre would"""
    e=1e-6
    for k in range(O.shape[0]):
        o=O[k]; same=o[6]==net; clr=0.52 if (net==CH or o[6]==CH) else clr0
        rt=hw+clr; rv=vr+clr
        R=max(rt,rv,vh/2+0.25+o[8]/2)+o[5]+G
        i0=max(0,int((min(o[1],o[3])-R)/G)); i1=min(NX-1,int((max(o[1],o[3])+R)/G)+1)
        j0=max(0,int((min(o[2],o[4])-R)/G)); j1=min(NY-1,int((max(o[2],o[4])+R)/G)+1)
        for i in range(i0,i1+1):
            for j in range(j0,j1+1):
                d=dist(o,i*G,j*G)
                if not same:
                    if d<rt-e:
                        if o[7]!=1: T[0,i,j]+=1
                        if o[7]!=0: T[1,i,j]+=1
                    if d<rv-e: V[i,j]+=1
                else:
                    if own and d<=0.0:
                        pass
                    if sm and o[8]==0 and o[0]==1 and d<vr-e: V[i,j]+=1      # no via in SMD pads
                    if o[8]>0 and math.hypot(i*G-(o[1]+o[3])/2,j*G-(o[2]+o[4])/2)<vh/2+0.25+o[8]/2-e: V[i,j]+=1
@nb.njit(cache=False)
def mark(O,sel,G,NX,NY,M,val):
    for k in sel:
        o=O[k]; R=o[5]+G
        i0=max(0,int((min(o[1],o[3])-R)/G)); i1=min(NX-1,int((max(o[1],o[3])+R)/G)+1)
        j0=max(0,int((min(o[2],o[4])-R)/G)); j1=min(NY-1,int((max(o[2],o[4])+R)/G)+1)
        for i in range(i0,i1+1):
            for j in range(j0,j1+1):
                d=dist(o,i*G,j*G)
                if (o[0]==1 and d<=0.0) or (o[0]==0 and d<=(-0.02 if o[8]>0 else -0.07)):
                    if o[7]!=1: M[0,i,j]=val
                    if o[7]!=0: M[1,i,j]=val
DI=np.array([1,-1,0,0,1,1,-1,-1]); DJ=np.array([0,0,1,-1,1,-1,1,-1])
@nb.njit(cache=False)
def push(hk,hv,n,k,v):
    i=n
    while i>0:
        p=(i-1)>>1
        if hk[p]<=k: break
        hk[i]=hk[p]; hv[i]=hv[p]; i=p
    hk[i]=k; hv[i]=v; return n+1
@nb.njit(cache=False)
def pop(hk,hv,n):
    k0=hk[0]; v0=hv[0]; n-=1; k=hk[n]; v=hv[n]; i=0
    while True:
        c=2*i+1
        if c>=n: break
        if c+1<n and hk[c+1]<hk[c]: c+=1
        if hk[c]>=k: break
        hk[i]=hk[c]; hv[i]=hv[c]; i=c
    hk[i]=k; hv[i]=v; return k0,v0,n
@nb.njit(cache=False)
def search(HT,HV,ST,SV,HIST,HISTV,M,pen,viacost,toplane,bx0,bx1,by0,by1,NX,NY,DI,DJ,dist_,par,hk,hv,FC):
    dist_[:]=1e18; par[:]=-1; n=0; N=NX*NY
    for l in range(2):
        for i in range(NX):
            for j in range(NY):
                if M[l,i,j]==1:
                    q=l*N+i*NY+j; dist_[q]=0.0; par[q]=-2; n=push(hk,hv,n,0.0,q)
    best=-1; bestc=1e18
    while n>0:
        k,q,n=pop(hk,hv,n)
        if k>=bestc: break
        l=q//N; r=q%N; i=r//NY; j=r%NY; d=dist_[q]
        h=0.0
        if not toplane:
            dx=max(bx0-i,0,i-bx1); dy=max(by0-j,0,j-by1); h=max(dx,dy)+0.414*min(dx,dy)
        if k>d+h+1e-6: continue
        if M[l,i,j]==2: 
            return q,0
        if toplane and HV[i,j]==0:
            c=d+viacost+pen*SV[i,j]+HISTV[i,j]
            if c<bestc: bestc=c; best=q
        pq=par[q]; pdi=0; pdj=0
        if pq>=0 and pq//N==l: pr=pq%N; pdi=i-pr//NY; pdj=j-pr%NY
        for a in range(8):
            ii=i+DI[a]; jj=j+DJ[a]
            if ii<0 or jj<0 or ii>=NX or jj>=NY or HT[l,ii,jj]>0: continue
            c=(1.0 if a<4 else 1.4142)*(1.0+HIST[l,ii,jj]+pen*ST[l,ii,jj])
            if (pdi or pdj):
                dot=pdi*DI[a]+pdj*DJ[a]
                if not(pdi==DI[a] and pdj==DJ[a]): c+=0.3 if dot>0 else 3.0
            qq=l*N+ii*NY+jj; nd=d+c
            if nd<dist_[qq]-1e-9 and n<hk.shape[0]-2:
                dist_[qq]=nd; par[qq]=q; hh=0.0
                if not toplane:
                    dx=max(bx0-ii,0,ii-bx1); dy=max(by0-jj,0,jj-by1); hh=max(dx,dy)+0.414*min(dx,dy)
                n=push(hk,hv,n,nd+hh,qq)
        if HV[i,j]==0 and HT[1-l,i,j]==0:
            qq=(1-l)*N+i*NY+j; nd=d+viacost+pen*SV[i,j]+HISTV[i,j]
            if nd<dist_[qq]-1e-9 and n<hk.shape[0]-2: dist_[qq]=nd; par[qq]=q; n=push(hk,hv,n,nd+h,qq)
    return best,1
# static region masks
SC=np.zeros((NX,NY),bool); BT=np.zeros((2,NX,NY),np.int32); BV=np.zeros((NX,NY),np.int32)
xs=np.arange(NX)*G; ys=np.arange(NY)*G
def edge(r): return (xs[:,None]<EDGE+r-1e-6)|(xs[:,None]>W-EDGE-r+1e-6)|(ys[None,:]<EDGE+r-1e-6)|(ys[None,:]>H-EDGE-r+1e-6)
KEEP=[]
for z in b.Zones():
    if z.GetIsRuleArea():
        ls=z.GetLayerSet(); o=z.Outline(); KEEP.append((ls.Contains(pn.F_Cu),ls.Contains(pn.B_Cu),z.GetZoneName(),o))
        for i in range(NX):
            bb=o.BBox()
            if xs[i]+OX<mm(bb.GetLeft())-.4 or xs[i]+OX>mm(bb.GetRight())+.4: continue
            for j in range(NY):
                if ys[j]+OY<mm(bb.GetTop())-.4 or ys[j]+OY>mm(bb.GetBottom())+.4: continue
                p=pn.VECTOR2I(pn.FromMM(OX+float(xs[i])),pn.FromMM(OY+float(ys[j])))
                if o.Collide(p,pn.FromMM(0.12)):
                    if ls.Contains(pn.F_Cu): BT[0,i,j]+=1
                    if ls.Contains(pn.B_Cu): BT[1,i,j]+=1
                if o.Collide(p,pn.FromMM(0.31)):
                    BV[i,j]+=1
                    if 'screw' in z.GetZoneName(): SC[i,j]=True
Hist=np.zeros((2,NX,NY)); HistV=np.zeros((NX,NY)); N=NX*NY
dist_=np.empty(2*N); par=np.empty(2*N,np.int64); hk=np.empty(12*N); hv=np.empty(12*N,np.int64)
routes={}   # net -> list of objects
bynet={}
for k,o in enumerate(obj):
    if o[6]>0: bynet.setdefault(int(o[6]),[]).append(k)
def touching(objs):
    """union-find over touching copper objects"""
    n=len(objs); p=list(range(n))
    def f(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    A=np.array(objs,float)
    for i in range(n):
        for j in range(i):
            if f(i)!=f(j) and (A[i][7]==2 or A[j][7]==2 or A[i][7]==A[j][7]):
                a,c=A[i],A[j]
                pts=[(a[1],a[2]),(a[3],a[4]),((a[1]+a[3])/2,(a[2]+a[4])/2)]; qts=[(c[1],c[2]),(c[3],c[4]),((c[1]+c[3])/2,(c[2]+c[4])/2)]
                if any(dist(c,x,y)<=0 for x,y in pts) or any(dist(a,x,y)<=0 for x,y in qts): p[f(i)]=f(j)
    g={}
    for i in range(n): g.setdefault(f(i),[]).append(i)
    return list(g.values())
def route_net(n,pen):
    name=names[n]; w=WIDE.get(name,.2); fixed=[obj[k] for k in bynet[n]]
    others=[o for m,r in routes.items() if m!=n for o in r]
    HT=BT.copy(); HV=BV.copy(); e=edge(w/2)
    if name.endswith('CHASSIS'): HT[:,SC]=0      # screw heads are chassis anyway
    e=edge(w/2); HT[:,e]+=1; HV[edge(VR)]+=1
    stamp(FIX,n,w/2,CLR,VR,VD,G,NX,NY,HT,HV,True,False)
    ST=np.zeros((2,NX,NY),np.int32); SV=np.zeros((NX,NY),np.int32)
    if others: stamp(np.array(others,float),n,w/2,CLR,VR,VD,G,NX,NY,ST,SV,False,False)
    mine=[]; fails=0
    while True:
        allo=fixed+mine; comps=touching(allo); A=np.array(allo,float)
        HV2=HV.copy()
        if mine: stamp(np.array(mine,float),n,w/2,CLR,VR,VD,G,NX,NY,np.zeros((2,NX,NY),np.int32),HV2,False,False)
        if name in PLANE:
            todo=[c for c in comps if not any(allo[k][8]>0 for k in c)]
            if not todo: break
            src=todo[0]; dst=[k for c in comps if c is not src and any(allo[q][8]>0 for q in c) for k in c]; tp=True
        else:
            if len(comps)<2: break
            comps.sort(key=len); src=comps[0]; dst=[k for c in comps[1:] for k in c]; tp=False
        M=np.zeros((2,NX,NY),np.int8)
        if dst: mark(A,np.array(dst),G,NX,NY,M,2)
        mark(A,np.array(src),G,NX,NY,M,1)
        t=np.argwhere(M==2); bx=(t[:,1].min(),t[:,1].max(),t[:,2].min(),t[:,2].max()) if len(t) else (0,0,0,0)
        # own pads are always enterable
        HT2=HT.copy(); HT2[M>0]=0
        q,mode=search(HT2,HV2,ST,SV,Hist,HistV,M,pen,6.0 if tp else 10.0,tp,*bx,NX,NY,DI,DJ,dist_,par,hk,hv,0)
        if q<0:
            fails+=1; print('   FAIL',name,[next((p[0] for p in pads if p[5]==bynet[n][k]),'?') for k in src if k<len(fixed)][:4]); 
            if tp:
                # drop this one: mark as connected by a fake flag so the rest can go on
                fixed=[o for k,o in enumerate(fixed) if k not in src]; mine=[o for k,o in enumerate(mine) if k+len([0 for _ in range(0)]) not in ()]; continue
            break
        path=[q]
        while par[path[-1]]>=0: path.append(par[path[-1]])
        nodes=[(int(p//N),int(p%N//NY),int(p%N%NY)) for p in path]
        new=[]
        if mode==1: new.append((0,nodes[0][1]*G,nodes[0][2]*G,nodes[0][1]*G,nodes[0][2]*G,VR,n,2,VD))
        k=0
        while k<len(nodes)-1:
            if nodes[k][0]!=nodes[k+1][0]:
                new.append((0,nodes[k][1]*G,nodes[k][2]*G,nodes[k][1]*G,nodes[k][2]*G,VR,n,2,VD)); k+=1; continue
            d=(nodes[k+1][1]-nodes[k][1],nodes[k+1][2]-nodes[k][2]); m=k+1
            while m<len(nodes)-1 and nodes[m+1][0]==nodes[k][0] and (nodes[m+1][1]-nodes[m][1],nodes[m+1][2]-nodes[m][2])==d: m+=1
            new.append((0,nodes[k][1]*G,nodes[k][2]*G,nodes[m][1]*G,nodes[m][2]*G,w/2,n,nodes[k][0],0.0)); k=m
        # tie path ends to pad centres
        for nd in(nodes[0],nodes[-1]):
            for k in bynet[n]:
                o=obj[k]
                if o[0]==1 and o[7]==nd[0] and dist(np.array(o,float),nd[1]*G,nd[2]*G)<=0:
                    cx,cy=(o[1]+o[3])/2,(o[2]+o[4])/2
                    if min(o[3]-o[1],o[4]-o[2])>=w and (abs(cx-nd[1]*G)>1e-6 or abs(cy-nd[2]*G)>1e-6): 
                        new.append((0,nd[1]*G,nd[2]*G,cx,cy,w/2,n,nd[0],0.0))
                    break
        if not new: new.append((0,nodes[0][1]*G,nodes[0][2]*G,nodes[0][1]*G+1e-3,nodes[0][2]*G,w/2,n,nodes[0][0],0.0))
        mine+=new
    routes[n]=mine; return fails
def conflicts():
    bad={}
    items=[(n,o) for n,r in routes.items() for o in r]
    if not items: return bad
    A=np.array([o for _,o in items],float); own=[n for n,_ in items]
    return conf(A)
@nb.njit(cache=False)
def conf(A):
    out=[]
    for i in range(A.shape[0]):
        for j in range(i):
            a,c=A[i],A[j]
            if a[6]==c[6] or not(a[7]==2 or c[7]==2 or a[7]==c[7]): continue
            if min(a[1],a[3])-max(c[1],c[3])>1.2 or min(c[1],c[3])-max(a[1],a[3])>1.2 or min(a[2],a[4])-max(c[2],c[4])>1.2 or min(c[2],c[4])-max(a[2],a[4])>1.2: continue
            # segment-segment distance by sampling the shorter one
            L=math.hypot(a[3]-a[1],a[4]-a[2]); m=int(L/0.05)+1; dm=1e9; px=0.0; py=0.0
            for k in range(m+1):
                x=a[1]+(a[3]-a[1])*k/m; y=a[2]+(a[4]-a[2])*k/m; d=dist(c,x,y)-a[5]
                if d<dm: dm=d; px=x; py=y
            if dm<(0.505 if (a[6]==CH or c[6]==CH) else 0.149-0.012): out.append((a[6],c[6],px,py,max(0.0,a[7]),max(0.0,c[7])))
    return out
def main():
    t0=time.time(); order=[]
    for n,ks in bynet.items():
        nm=names[n]
        if not nm or nm.startswith('unconnected'): continue
        P=[obj[k] for k in ks]; span=(max(p[1] for p in P)-min(p[1] for p in P))+(max(p[2] for p in P)-min(p[2] for p in P))
        order.append(((0 if nm in PLANE else 1),span,n))
    order=[n for *_,n in sorted(order,key=lambda q:(q[0],q[1]*random.uniform(1,1+.3*SEED),q[2]))]
    todo=order; pen=0.6; F=0
    for it in range(int(os.environ.get('ITERS','40'))):
        fails=0
        for n in todo: routes.pop(n,None) if it else None; fails+=route_net(n,pen)
        c=conflicts(); c=list(c) if c else []
        hot=set()
        for a,d,x,y,la,lc in c:
            hot|={int(a),int(d)}; i,j=int(round(x/G)),int(round(y/G))
            for l in((0,1) if la==2 or lc==2 else (int(la),)):
                Hist[l,max(0,i-2):i+3,max(0,j-2):j+3]+=0.6
            HistV[max(0,i-3):i+4,max(0,j-3):j+4]+=2.0
        print(f'iter {it} routed {len(todo)} conflicts {len(c)} nets {len(hot)} fails {fails} t={time.time()-t0:.0f}s',flush=True)
        if len(c)<=4:
            for a,d,x,y,la,lc in c: print('   ',names[int(a)],'/',names[int(d)],round(x,2),round(y,2),la,lc)
        if not hot: break
        best=globals().setdefault('BEST',[999,0]); best[:]=[len(c),it] if len(c)<best[0] else best
        if it-best[1]>15: break
        if it-best[1]>3 and it%3==0:      # stalled: also rip up everything close to the conflicts
            for a,d,x,y,la,lc in c:
                for n,rr in routes.items():
                    if any(dist(np.array(o,float),x,y)<2.5 for o in rr): hot.add(n)
        random.seed(it+1000*SEED); todo=[n for n in order if n in hot]; random.shuffle(todo); pen=min(pen*1.35,40)
    for n,r in routes.items():
        net=b.FindNet(names[n])
        for o in r:
            if o[8]>0: v=pn.PCB_VIA(b); v.SetPosition(pn.VECTOR2I(pn.FromMM(OX+o[1]),pn.FromMM(OY+o[2]))); v.SetWidth(pn.FromMM(2*o[5])); v.SetDrill(pn.FromMM(o[8])); v.SetNet(net); b.Add(v)
            else:
                if abs(o[1]-o[3])+abs(o[2]-o[4])<2e-3: continue
                t=pn.PCB_TRACK(b); t.SetStart(pn.VECTOR2I(pn.FromMM(OX+o[1]),pn.FromMM(OY+o[2]))); t.SetEnd(pn.VECTOR2I(pn.FromMM(OX+o[3]),pn.FromMM(OY+o[4]))); t.SetWidth(pn.FromMM(2*o[5])); t.SetLayer(pn.F_Cu if o[7]==0 else pn.B_Cu); t.SetNet(net); b.Add(t)
    pn.SaveBoard(sys.argv[2],b)
main()
