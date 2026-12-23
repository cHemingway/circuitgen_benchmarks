import pcbnew as k,math,json,os,sys,csv,collections
from ids import uid
os.environ["KICAD7_FOOTPRINT_DIR"]="/usr/share/kicad/footprints"
mm=k.FromMM
def V(x,y): return k.VECTOR2I(mm(x),mm(y))
b=k.BOARD(); b.SetCopperLayerCount(4)
s=b.GetDesignSettings();s.m_MinClearance=mm(.14);s.m_TrackMinWidth=mm(.14);s.m_ViasMinSize=mm(.5);s.m_MinThroughDrill=mm(.25);s.m_HoleClearance=mm(.19);s.m_CopperEdgeClearance=mm(.35)
W,H=134,48
def line(a,c,l=k.Edge_Cuts,w=.05):
 t=k.PCB_SHAPE(b);t.SetShape(k.SHAPE_T_SEGMENT);t.SetStart(V(*a));t.SetEnd(V(*c));t.SetWidth(mm(w));t.SetLayer(l);b.Add(t)
for a,c in [((0,0),(W,0)),((W,0),(W,H)),((W,H),(0,H)),((0,H),(0,0))]:line(a,c)
def silk(x,y,v,h=.85,rot=0,l=k.F_SilkS):
 t=k.PCB_TEXT(b);t.SetLayer(l);t.SetText(v);t.SetTextSize(V(h,h));t.SetTextThickness(mm(h*.17));t.SetPosition(V(x,y));t.SetTextAngle(k.EDA_ANGLE(rot,k.DEGREES_T));t.SetMirrored(l==k.B_SilkS);b.Add(t)
nets={}; data={}; parts={}; pads=[]; fixed=[]
def net(n):
 if n not in nets:
  o=k.NETINFO_ITEM(b,n);b.Add(o);nets[n]=o
 return nets[n]
def custom(r):
 f=k.FOOTPRINT(b)
 def pad(i,x,y,w,h,d=0,paste=True):
  a=k.PAD(f);a.SetNumber(str(i));a.SetSize(V(w,h));a.SetPosition(V(x,y));a.SetPos0(V(x,y))
  a.SetShape(k.PAD_SHAPE_CIRCLE if d and i!=1 else k.PAD_SHAPE_RECT)
  if d:
   a.SetAttribute(k.PAD_ATTRIB_PTH if i else k.PAD_ATTRIB_NPTH);a.SetDrillSize(V(d,d));a.SetLayerSet(k.PAD.PTHMask())
  else:
   a.SetAttribute(k.PAD_ATTRIB_SMD);ls=k.LSET()
   for l in ([k.F_Cu,k.F_Mask] if i else [])+([k.F_Paste] if paste else []):ls.AddLayer(l)
   a.SetLayerSet(ls)
  f.Add(a)
 if r=='J1':
  for i in range(50):
   row=0 if i<17 else 1 if i<33 else 2
   col=i-[0,17,33][row]
   pad(i+1,((7.5 if row==1 else 8)-col)*2.76,(row-1)*2.845,1.7,1.7,1)
  for x in [-30.555,30.555]:pad('',x,0,3.1,3.1,3.1)
 else:
  for i in range(60):
   j=i//15;v=(i%15-7)*.4
   pad(i+1,[-3.4375,v,3.4375,-v][j],[v,3.4375,-v,-3.4375][j],.875 if j%2==0 else .2,.2 if j%2==0 else .875)
  pad(61,0,0,3.4,3.4,paste=False)
  for x in [-1.1,0,1.1]:
   for y in [-1.1,0,1.1]:pad('',x,y,.87,.87)
 return f
def add(r,val,mpn,lc,fp,x,y,ns,ang=0,label=None):
 lib,nm=fp.split(':')
 f=custom(r) if lib=='SKB' else k.FootprintLoad('/usr/share/kicad/footprints/'+lib+'.pretty',nm)
 assert f,fp
 path=k.KIID_PATH();path.push_back(k.KIID(uid(r)));f.SetPath(path)
 f.SetFPID(k.LIB_ID(lib,nm));b.Add(f);f.SetReference(r);f.SetValue(val);f.SetPosition(V(x,y));f.SetOrientationDegrees(ang)
 if r=='J1':
  # mirror only the layer, pads already in plan coordinates
  f.SetLayer(k.B_Cu)
 f.Reference().SetVisible(False);f.Value().SetVisible(False)
 if label:silk(*label[:2],r,*label[2:])
 if type(ns)==list:ns=dict(enumerate(ns,1))
 data[r]=dict(value=val,mpn=mpn,lcsc=lc,fp=fp,x=x,y=y,ang=ang,pins=ns)
 parts[r]=f
 for p in f.Pads():
  i=p.GetNumber();n=ns[int(i)] if i else None
  if n:p.SetNet(net(n))
  if i or p.GetDrillSize().x:
   a=p.GetPosition();bb=p.GetBoundingBox()
   pads.append([n or '-',a.x/1e6,a.y/1e6,bb.GetWidth()/1e6,bb.GetHeight()/1e6,int(p.GetDrillSize().x>0),r+'.'+i])
G='GND';A='3V3';D='1V1';I='ISO_GND';P='ISO_5V';B='VBUS';T='SW_5V'
res={'22k':('0402WGF2202TCE','C25768'),'220k':('0402WGF2203TCE','C25767'),'27':('0402WGF270JTCE','C25100'),'1k':('0402WGF1001TCE','C11702'),'10k':('0402WGF1002TCE','C25744'),'390':('0402WGF3900TCE','C25109'),'820':('0402WGF8200TCE','C25135'),'47':('0402WGF470JTCE','C25118')}
caps={'100n':('CL05B104KO5NNNC','C1525'),'15p':('0402CG150J500NT','C1548'),'1u':('CL05A105KA5NQNC','C52923'),'4u7':('CL10A475KO8NNNC','C19666')}
def R(i,v,x,y,n,m,ang=0,lab=None):
 add('R'+str(i),v,*res[v],'Resistor_SMD:R_0402_1005Metric',x,y,[n,m],ang,lab)
def C(i,x,y,n=A,v='100n',ang=0,lab=None):
 add('C'+str(i),v,*caps[v],'Capacitor_SMD:C_'+('0603_1608Metric' if v=='4u7' else '0402_1005Metric'),x,y,[n,I if n==P else G],ang,lab)
j=['D6_1']+['D%d_%d'%(d,w) for d in reversed(range(6)) for w in [8,4,2,1]]+'PLUS MINUS MODE_A MODE_B RANGE4 RANGE2 RANGE1 PRINT_P PRINT_L CHANGE_N OVERLOAD ISO_GND LOCK_N CONTACT_N SAMPLE_P RATIO_N FUNC42 FUNC43 TIME4 TIME2 TIME1 AUTO_N CMD1 CMD2 CMD4'.split()
assert len(j)==50
add('J1','SKB / DD50 plug','DD50P-0L2-K87','','SKB:DD50P_Vertical',37,24,j)
for x,y,a,c in [(3.4,16.1,70.6,16.1),(3.4,31.9,70.6,31.9),(3.4,16.1,3.4,31.9),(70.6,16.1,70.6,31.9)]:line((x,y),(a,c),k.B_SilkS,.15)
silk(37,14,'J1   /   SKB     70754     PLUG',1,0,k.B_SilkS)
for x,y,v in [(59,19,'1'),(15,19,'17'),(59,29,'34'),(15,29,'50')]:
 for l in [k.F_SilkS,k.B_SilkS]:silk(x,y,v,.8,0,l)
# input words, D0 first
tss='Package_SO:TSSOP-16_4.4x5mm_P0.65mm'
words=[[21,20,19,18,4,3,2,1],[25,24,23,22,8,7,6,5],[29,28,27,26,12,11,10,9],[32,31,30,0,16,15,14,13],[17,33,34,35,36,0,0,0]]
# physical sequence right to left, then return to optos
for k0,(x,word) in enumerate(zip([57,45,33,21,9],words)):
 d0,d1,d2,d3,d4,d5,d6,d7=[j[p-1] if p else I for p in word]
 n=5+k0
 add('U'+str(n),'74HCT165PW','74HCT165PW,118','C547409',tss,x,8,['LOAD_N','SCLK',d4,d5,d6,d7,None,I,'RX' if not k0 else 'Q'+str(n),'Q'+str(n+1) if k0<4 else I,d0,d1,d2,d3,I,P],0,(x,3.5))
 C(n,x+3,4.25,P,lab=(x+3,2.9,.7))
for q,x in enumerate([47,24]):
 out=[j[p-1] if p else None for p in ([38,39,40,41,42,43,44,45] if not q else [46,47,48,49,50,0,0,0])]
 if not q:out[2]='FIRE_N'
 add('U'+str(10+q),'TPIC6C595','TPIC6C595PWR','C2877043',tss,x,39,[P,'TX' if not q else 'CASCADE',*out[:4],P,'OE_N','CASCADE' if not q else None,'LATCH',*out[4:],'SCLK',I],0,(x,43.3))
 C(10+q,x-3,35.2,P,lab=(x-3,33.95,.7))
add('U12','74AHCT14','74AHCT14PW,118','C5523','Package_SO:TSSOP-14_4.4x5mm_P0.65mm',61,39,['FIRE_N','SAMPLE_P','PP_IN','PP_K',I,None,I,None,I,None,I,'CK_BUF','CK_N',P],0,(61,43.4))
C(12,64,35.2,P,lab=(64,33.9,.7))
R(1,'10k',54,37,P,'FIRE_N',lab=(54,35.7,.7))
R(2,'10k',54,41,P,'OE_N',lab=(54,42.3,.7))
R(3,'47',67,36.5,'CK_BUF','SCLK',lab=(67,35.2,.7))
R(12,'220k',58,34,'PP_IN',I,lab=(58,32.7,.7))
R(4,'22k',55,33.9,'PRINT_P','PP_IN',lab=(55,32.7,.7))
# across the isolation boundary
for a,(host,field) in enumerate(zip(['READ','CAPTURE','CLOCK','WRITE','COMMIT','ARM','IRQ_N'],['RX','LOAD_N','CK_N','TX','LATCH','OE_N','PP_K'])):
 y=3.6+a*5.25;rev=a in (0,6);n=13+a;e='LED'+str(n)
 add('U'+str(n),'TLP2361','TLP2361(V4,E','C6718066','Package_SO:SO-5_4.4x3.6mm_P1.27mm',80,y,{1:e,3:field if rev else G,4:G if rev else I,5:host if rev else field,6:A if rev else P},0 if rev else 180,(80,y,.7))
 R(n,'820' if rev else '390',74 if rev else 86,y+(-1.27 if rev else 1.27),P if rev else e,e if rev else host,lab=(71.8 if rev else 88.35,y+(-1.27 if rev else 1.27),.65))
 C(n,86 if rev else 74,y+(-1.27 if rev else 1.27),A if rev else P,ang=90,lab=(88.35 if rev else 71.8,y+(-1.27 if rev else 1.27),.65))
add('PS1','TMR 1-0511','TMR 1-0511','','Converter_DCDC:Converter_DCDC_TRACO_TMR-1-xxxx_Single_THT',85.08,44.7,{1:G,2:T,4:P,6:I},180,(90.2,44.6))
C(20,69,44,P,'4u7',90,(69,46.3,.7));C(21,89.6,41.4,T,'1u',90,(91.6,41.4,.7))
# MCU
m=dict.fromkeys(range(1,62))
m.update(dict.fromkeys([1,11,20,30,38,44,45,46,49,53,54],A));m.update(dict.fromkeys([6,23,39],D))
m.update({21:'XIN',22:'XOUT',24:'SWCLK',25:'SWDIO',26:'RUN',47:G,50:G,51:'DM',52:'DP',60:'CS_N',61:G})
m.update(dict(zip([2,3,4,5,13,8,9,10],['READ','CAPTURE','CLOCK','WRITE','COMMIT','ARM','IRQ_N','POWER'])))
add('U1','RP2354A','RP2354A','C41378174','SKB:QFN60_RP2354A',109,28,m,label=(103.3,23.3))
silk(104.6,25.15,'*',.8)
for i,(x,y,n,ang) in enumerate([(102.6,24.7,A,180),(101.5,27.25,D,180),(102.6,31.5,A,180),(106.85,33.3,A,-90),(109.8,34.65,D,-90),(112.6,33.3,A,-90),(114.4,28,A,0),(114.4,26.8,D,0),(114.4,25.6,A,0),(114.4,24.4,A,0),(107.2,22.65,A,90)]):C(i+22,x,y,n,ang=ang)
C(33,112,22.45,A,'4u7',90)
R(5,'27',109,22.6,'USB_P','DP',-90);R(6,'27',110.2,22.6,'USB_M','DM',-90)
add('J2','USB Type B','5787834-1','C592900','Connector_USB:USB_B_TE_5787834_Vertical',110.6,6.7,[B,'USB_M','USB_P',G,G],label=(100.4,7))
add('D1','USBLC6-2SC6','USBLC6-2SC6','C7519','Package_TO_SOT_SMD:SOT-23-6',109.2,18.7,['USB_M',G,'USB_P','USB_P',B,'USB_M'],-90,(105.6,18.7))
add('Y1','12 MHz','ABM8-272-T3','C20625731','Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',107.6,37.3,['XIN',G,'XTAL',G],0,(107.6,40.1))
R(7,'1k',108.7,33.95,'XOUT','XTAL',-90)
C(34,104,38.15,'XIN','15p',180,(104,39.5,.65));C(35,111.15,36.45,'XTAL','15p',0,(111.15,37.75,.65))
add('U2','AP2112K-3.3','AP2112K-3.3TRG1','C51118','Package_TO_SOT_SMD:SOT-23-5',122,10,[B,G,B,None,A],0,(122,7.1))
C(1,118.9,9.3,B,'4u7',-90,(119,7,.7));C(2,125.3,9.3,A,'4u7',-90,(125.3,7,.7))
add('U3','TLV73311','TLV73311PDBVR','C2865431','Package_TO_SOT_SMD:SOT-23-5',122,28,[A,G,A,None,D],180,(122,25.1))
C(3,125,28.6,A,'1u',90,(125,30.4,.7));C(4,118.9,28.6,D,'4u7',90,(119,30.9,.7))
add('U4','TPS22919','TPS22919DCKR','C2149796','Package_TO_SOT_SMD:SOT-363_SC-70-6',95,36,[B,G,'POWER',None,T,T],180,(95,33.7))
C(36,98,36.5,B,'1u',90,(98,38.3,.7));R(8,'10k',98,33.2,'POWER',G,lab=(98,31.9,.7))
R(9,'10k',91,29,'ARM',G,lab=(91,30.3,.7))
R(10,'10k',116,35,'RUN',A,lab=(116,33.7,.7))
R(11,'1k',100,20.5,'BOOT','CS_N',lab=(100,21.8,.7))
for i,n in enumerate(['BOOT',G,'RUN',G,'SWCLK','SWDIO',G,A]):
 x=103+i*3.7
 add('TP'+str(i+1),n,'','','TestPoint:TestPoint_Pad_D1.5mm',x,44.7,[n])
 silk(x,46.65,'0V' if n==G else n,.62)
def trace(n,points,width=.2,z=0,lock=False):
 for a,c in zip(points,points[1:]):
  t=k.PCB_TRACK(b);t.SetNet(net(n));t.SetStart(V(*a));t.SetEnd(V(*c));t.SetWidth(mm(width));t.SetLayer(k.F_Cu if not z else k.B_Cu);b.Add(t)
  if lock:fixed.append([n,*a,*c,width])
def usb(n,*p):trace(n,p,.2,lock=True)
usb('USB_M',(108.1,6.7),(108.45,6.7),(109.35,7.6),(109.35,15),(110.15,15.8),(110.15,20.6),(110.2,20.65),(110.2,22.09))
usb('USB_P',(108.1,9.9),(108.1,10.65),(108.95,11.5),(108.95,15),(108.25,15.7),(108.25,20.6),(109,21.35),(109,22.09))
usb('DP',(109,23.11),(109,23.55),(109.4,23.95),(109.4,24.56))
usb('DM',(110.2,23.11),(110.2,23.55),(109.8,23.95),(109.8,24.56))
silk(17,45.2,"7075   /   SKB",1.6)
silk(37,45.2,"ISOLATED BCD    R1",1)
silk(130.6,23,"USB    /    RP2354A",1.35,90)
silk(80,23.5,"ISOLATION     |     3.4 mm MIN",1,90,k.B_SilkS)
silk(37,38,"70754    /    INSTRUMENT SIDE",1.25,0,k.B_SilkS)
silk(122,17.6,"3V3",.9)
silk(122,21,"1V1",.9)
json.dump(data,open('parts.json','w'),indent=2)
with open('geom','w') as f:
 print(W,H,len(pads),len(fixed),file=f)
 for p in pads+fixed:print(*p,file=f)
if 'place' in sys.argv:sys.exit()
s.m_MinSilkTextHeight=mm(.6);s.m_SilkClearance=mm(.1)
s.m_NetSettings.m_DefaultNetClass.SetClearance(mm(.14))
for row in open('tracks'):
 n,z,*a=row.split();x,y,*extra=[float(i)/10 for i in a]
 if z=='V':
  v=k.PCB_VIA(b);v.SetPosition(V(x,y));v.SetWidth(mm(.5));v.SetDrill(mm(.25));v.SetLayerPair(k.F_Cu,k.B_Cu);v.SetNet(net(n));b.Add(v)
 else:trace(n,[(x,y),tuple(extra[:2])],float(a[-1]),int(z))
for n,l,x1,x2 in [(I,1,.4,78.1),(G,1,81.9,W-.4),(P,2,.4,78.1),(A,2,81.9,W-.4)]:
 z=k.ZONE(b);z.SetNet(net(n));z.SetLayer(l);z.SetLocalClearance(mm(.2));z.SetPadConnection(k.ZONE_CONNECTION_FULL);z.SetMinThickness(mm(.18));z.AddPolygon(k.VECTOR_VECTOR2I([V(x1,.4),V(x2,.4),V(x2,H-.4),V(x1,H-.4)]));b.Add(z)
k.SaveBoard("SKB.kicad_pcb",b); b=k.LoadBoard("SKB.kicad_pcb");b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard('SKB.kicad_pcb',b)
k.WriteDRCReport(b,'drc.txt',k.EDA_UNITS_MILLIMETRES,True)
