"""Generates the hierarchical KiCad schematic for the Solartron 7075 interface."""
import os,sys,math,uuid,json,copy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sexp import parse,dump,Q
from pinmap import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); PRJ='solartron_7075_interface'
KL='/usr/share/kicad/symbols/'
U=lambda s:str(uuid.uuid5(uuid.UUID('7075a000-0000-4000-8000-000000007075'),s))
_c={}
def raw(lib,n):
    if lib not in _c: _c[lib]=parse(open(f'{OUT}/lib/solartron.kicad_sym' if lib=='solartron' else KL+lib+'.kicad_sym').read())
    return next(x for x in _c[lib] if isinstance(x,list) and x[0]=='symbol' and x[1]==n)
def libsym(lib,n):
    s=raw(lib,n); e=[x for x in s if isinstance(x,list) and x[0]=='extends']
    if e:
        p=copy.deepcopy(raw(lib,e[0][1])); pn=str(p[1])
        own={x[1]:x for x in s if isinstance(x,list) and x[0]=='property'}
        for i,x in enumerate(p):
            if isinstance(x,list) and x[0]=='property' and x[1] in own: p[i]=copy.deepcopy(own.pop(x[1]))
            if isinstance(x,list) and x[0]=='symbol': x[1]=Q(n+str(x[1])[len(pn):])
        p[1]=Q(n); s=p
    else: s=copy.deepcopy(s)
    s[1]=Q(f'{lib}:{n}'); return s
def libpins(s):
    r={}
    for u in s:
        if isinstance(u,list) and u[0]=='symbol':
            unit=int(u[1].split('_')[-2])
            for p in u:
                if isinstance(p,list) and p[0]=='pin':
                    d={i[0]:i for i in p if isinstance(i,list)}
                    r[str(d['number'][1])]=(float(d['at'][1]),float(d['at'][2]),unit,str(p[1]))
    return r
PARTS={}   # ref -> fields for BOM
g=lambda v:round(round(v/1.27)*1.27,4)
class Sheet:
    def __init__(s,name,file,title,paper='A3'):
        s.name,s.file,s.title,s.paper=name,file,title,paper; s.items=[]; s.libs={}; s.n=0; s.ends=[]
        s.uuid=U('file'+file); s.path=None; s.pinpos={}
    def id(s,k=''): s.n+=1; return U(f'{s.file}/{s.n}/{k}')
    def sym(s,lib,ref,val,x,y,rot=0,mirror='',fp='',mpn='',lcsc='',rv=None,vv=None,ds=None,unit=1,rj='',show=True,desc=''):
        x,y=g(x),g(y); full=lib; l,n=lib.split(':')
        if full not in s.libs: s.libs[full]=libsym(l,n)
        L=s.libs[full]; pins=libpins(L); a=math.radians(rot); pw=ref.startswith('#')
        for num,(px,py,un,t) in pins.items():
            if mirror=='x': py=-py
            if mirror=='y': px=-px
            rx=px*math.cos(a)-py*math.sin(a); ry=px*math.sin(a)+py*math.cos(a)
            s.pinpos[(ref,num)]=(round(x+rx,4),round(y-ry,4))
        props={p[1]:p[2] for p in L if isinstance(p,list) and p[0]=='property'}
        if not fp: fp=props.get('Footprint','')
        if ds is None: ds=props.get('Datasheet','')
        ta=90 if rot in(90,270) else 0
        def P(k,v,px,py,hide=False,j=''): return [ 'property',Q(k),Q(v),['at',round(px,3),round(py,3),ta],['effects',['font',['size','1.27','1.27']]]+([['justify',j]] if j else [])+([['hide','yes']] if hide else [])]
        rv=rv or (0,-6.35); vv=vv or (0,-3.81)
        it=['symbol',['lib_id',Q(full)],['at',x,y,rot]]
        if mirror: it.append(['mirror',mirror])
        it+=[['unit',unit],['exclude_from_sim','no'],['in_bom','no' if pw else 'yes'],['on_board','yes'],['dnp','no'],['uuid',Q(s.id(ref))],
             P('Reference',ref,x+rv[0],y+rv[1],pw or not show,rj),P('Value',val,x+vv[0],y+vv[1],not show,rj),P('Footprint',fp,x,y,True),P('Datasheet',ds,x,y,True)]
        if not pw:
            it+=[P('MPN',mpn,x,y,True),P('LCSC',lcsc,x,y,True)]
            PARTS[ref]=dict(value=val,mpn=mpn,lcsc=lcsc,footprint=fp)
        it+=[['pin',Q(k),['uuid',Q(s.id(ref+k))]] for k in pins]
        it.append(['instances',['project',Q(PRJ),['path',Q('@PATH@'),['reference',Q(ref)],['unit',unit]]]])
        s.items.append(it); return ref
    def p(s,ref,num): return s.pinpos[(ref,str(num))]
    def wire(s,*pts):
        for a,b in zip(pts,pts[1:]):
            a=(round(a[0],4),round(a[1],4)); b=(round(b[0],4),round(b[1],4))
            if a==b: continue
            assert a[0]==b[0] or a[1]==b[1],(a,b)
            s.items.append(['wire',['pts',['xy',*a],['xy',*b]],['stroke',['width',0],['type','default']],['uuid',Q(s.id('w'))]])
    def dot(s,x,y): s.items.append(['junction',['at',round(x,4),round(y,4)],['diameter',0],['color',0,0,0,0],['uuid',Q(s.id('j'))]])
    def nc(s,ref,*nums):
        for n in nums: s.items.append(['no_connect',['at',*s.p(ref,n)],['uuid',Q(s.id('nc'))]])
    def lab(s,net,pt,d='r',kind='label',shape='bidirectional'):
        # d: direction in which the text runs away from the point
        rot={'r':0,'u':90,'l':180,'d':270}[d]; j={'r':'left','u':'left','l':'right','d':'right'}[d]
        it=[kind,Q(net)]+([['shape',shape]] if kind=='global_label' else [])+[['at',round(pt[0],4),round(pt[1],4),rot],['effects',['font',['size','1.27','1.27']],['justify',j]+(['bottom'] if kind=='label' else [])],['uuid',Q(s.id(net))]]
        s.items.append(it)
    def glab(s,net,pt,d='r',shape='bidirectional'): s.lab(net,pt,d,'global_label',shape)
    def pwr(s,net,pt,rot=0):
        sy={'GND':'power:GND','GNDISO':'power:GNDD','+3V3':'power:+3V3','+1V1':'power:+1V1','+5V':'power:+5V','VBUS':'power:VBUS','+5V_ISO':'power:+5VD','CHASSIS':'power:GNDPWR'}[net]
        s.n+=1; dn=net in('GND','GNDISO','CHASSIS')
        k=4.6 if dn else -4.3
        s.sym(sy,f'#PWR{['usb','iso','inp','com'].index(s.file[:3])+1}{s.n:03d}',net,pt[0],pt[1],rot,rv=(0,0),vv=(0,k) if rot in(0,) else ((0,-k) if rot==180 else ((5.5,0) if (rot==90)==dn else (-7.4,0))))
    def flag(s,pt): s.n+=1; s.sym('power:PWR_FLAG',f'#FLG{['usb','iso','inp','com'].index(s.file[:3])+1}{s.n:03d}','PWR_FLAG',pt[0],pt[1],0,rv=(0,0),vv=(0,-4.5))
    def text(s,t,x,y,sz=1.9,bold=False): s.items.append(['text',Q(t),['exclude_from_sim','no'],['at',x,y,0],['effects',['font',['size',sz,sz]]+([['bold','yes']] if bold else []),['justify','left','top']],['uuid',Q(s.id('t'))]])
    def box(s,x0,y0,x1,y1,title=None,dash=True):
        s.items.append(['rectangle',['start',x0,y0],['end',x1,y1],['stroke',['width',0.2],['type','dash' if dash else 'solid']],['fill',['type','none']],['uuid',Q(s.id('b'))]])
        if title: s.text(title,x0+1.5,y0+1.5,2.2,True)
    def junctions(s):
        """add dots where >=3 wire ends/pins meet or a wire end/pin lands on a wire's middle"""
        W=[(tuple(map(float,i[1][1][1:])),tuple(map(float,i[1][2][1:]))) for i in s.items if i[0]=='wire']
        pts={}
        for a,b in W:
            for q in(a,b): pts[q]=pts.get(q,0)+1
        for q in s.pinpos.values(): pts[q]=pts.get(q,0)+1
        for q,c in pts.items():
            mid=sum(1 for a,b in W if q!=a and q!=b and ((a[0]==b[0]==q[0] and min(a[1],b[1])<q[1]<max(a[1],b[1])) or (a[1]==b[1]==q[1] and min(a[0],b[0])<q[0]<max(a[0],b[0]))))
            w=sum(1 for a,b in W if q in(a,b))
            if (mid and c) or (c>=3 and w>=2): s.dot(*q)
    def write(s,root,page,extra=()):
        s.junctions()
        path=f'/{root}/{s.path}' if s.path else f'/{root}'
        d=['kicad_sch',['version','20250114'],['generator',Q('make_sch')],['uuid',Q(s.uuid)],['paper',Q(s.paper)],
           ['title_block',['title',Q(s.title)],['date',Q('2026-12-23')],['rev',Q('A')],['company',Q('Solartron 7075 / 70754 isolated USB interface')],['comment',1,Q('Signals isolated by U5-U10 (TLP2361), power by U4 (IB0505LS-1WR3)')]],
           ['lib_symbols']+list(s.libs.values())]+s.items+list(extra)
        if not s.path: d.append(['sheet_instances',['path',Q('/'),['page',Q('1')]]])
        open(f'{OUT}/{s.file}','w').write(dump(d).replace('@PATH@',path)+'\n')
R0402='Resistor_SMD:R_0402_1005Metric'; R0603='Resistor_SMD:R_0603_1608Metric'; C0402='Capacitor_SMD:C_0402_1005Metric'; C0603='Capacitor_SMD:C_0603_1608Metric'; C0805='Capacitor_SMD:C_0805_2012Metric'
RP={'27':('0402WGF270JTCE','C25100',R0402),'33':('0402WGF330JTCE','C25105',R0402),'1k':('0402WGF1001TCE','C11702',R0402),
 '470':('0603WAF4700T5E','C23179',R0603),'1k ':('0603WAF1001T5E','C21190',R0603),'2k':('0603WAF2001T5E','C22975',R0603),'10k':('0603WAF1002T5E','C25804',R0603),'100':('0603WAF1000T5E','C22775',R0603),'1M':('0603WAF1004T5E','C22935',R0603),
 '330 1/4W':('1206W4F3300T5E','C17930','Resistor_SMD:R_1206_3216Metric')}
CP={'100n':('CL05B104KO5NNNC','C1525',C0402),'4u7':('CL05A475MP5NRNC','C23733',C0402),'4u7w':('CL05A475MP5NRNC','C23733','solartron:C_0402_WideGap'),'15p':('0402CG150J500NT','C1548',C0402),'4u7 ':('CL10A475KO8NNNC','C19666',C0603),'10u':('CL21A106KAYNNNE','C15850',C0805),'4n7':('0805B472K500NT','C1744',C0805)}
def R(s,ref,v,x,y,rot=0):
    m,l,f=RP[v]
    kw=dict(rv=(0,-2.8),vv=(0,2.8)) if rot in(90,270) else dict(rv=(2.2,-1.3),vv=(2.2,1.3),rj='left')
    s.sym('Device:R',ref,v.strip(),x,y,rot,fp=f,mpn=m,lcsc=l,**kw)
def C(s,ref,v,x,y,rot=0):
    m,l,f=CP[v]
    kw=dict(rv=(0,-3.4),vv=(0,3.4)) if rot in(90,270) else dict(rv=(2.8,-1.6),vv=(2.8,1.6),rj='left')
    s.sym('Device:C',ref,v.strip().rstrip('w'),x,y,rot,fp=f,mpn=m,lcsc=l,**kw)
G=2.54
def sheet_mcu():
    s=Sheet('USB, MCU and USB-side power','usb_mcu.kicad_sch','USB, RP2354A and USB-side power')
    # ---- USB connector ----
    s.box(12.8,22,112,92,'USB-B (vertical, top side)')
    s.sym('Connector:USB_B','J1','USB-B vertical',38.1,55.88,fp='solartron:USB_B_Vertical_BF180',mpn='BF 180',lcsc='C6081376',rv=(0,-12),vv=(0,-9.5),ds='https://datasheet.lcsc.com/datasheet/pdf/fbfc73e624611d7d845ab8bcf680a99d.pdf')
    vb,dp,dm,gn,sh=[s.p('J1',i) for i in('1','3','2','4','SH')]
    s.sym('Power_Protection:USBLC6-2SC6','U3','USBLC6-2SC6',71.12,55.88,fp='Package_TO_SOT_SMD:SOT-23-6',mpn='USBLC6-2SC6',lcsc='C7519',rv=(11,-6),vv=(11,-3.6))
    s.wire(vb,(71.12,vb[1])); s.wire((60.96,vb[1]),(60.96,38.1),(93.98-3.81,38.1)); s.pwr('VBUS',(60.96,38.1))
    s.wire(dp,s.p('U3',1)); s.wire(dm,s.p('U3',3)); s.wire(s.p('U3',2),(71.12,68.58)); s.pwr('GND',(71.12,68.58))
    R(s,'R2','27',93.98,55.88,90); s.wire(s.p('U3',6),s.p('R2',1)); s.wire(s.p('U3',4),(81.28,58.42),(81.28,66.04),(90.17,66.04)); R(s,'R3','27',93.98,66.04,90)
    s.lab('USB_DP',s.p('R2',2)); s.lab('USB_DM',s.p('R3',2))
    s.wire(gn,(38.1,83.82)); s.pwr('GND',(38.1,83.82))
    s.wire(sh,(35.56,71.12),(15.24,71.12)); R(s,'R1','1M',22.86,76.2); s.wire((22.86,71.12),s.p('R1',1))
    C(s,'C1','4n7',15.24,76.2); s.wire((15.24,71.12),s.p('C1',1)); s.wire(s.p('C1',2),(15.24,81.28),(38.1,81.28)); s.wire(s.p('R1',2),(22.86,81.28))
    s.lab('USB_SHIELD',(33.02,71.12),'l')
    # ---- input power ----
    s.box(114,22,206,68,'USB-side supply: 5 V in, 3.3 V out')
    s.sym('Device:Polyfuse','F1','500mA hold',93.98,38.1,90,fp='Fuse:Fuse_1206_3216Metric',mpn='BSMD1206-050-30V',lcsc='C883126',rv=(0,-3.6),vv=(0,3.6))
    s.wire(s.p('F1',2),(142.24,38.1)); s.flag((106.68,38.1)); s.pwr('+5V',(121.92,38.1))
    s.sym('Regulator_Linear:ME6211C33M5','U2','ME6211C33M5G-N',149.86,40.64,fp='Package_TO_SOT_SMD:SOT-23-5',mpn='ME6211C33M5G-N',lcsc='C82942',rv=(0,-8.6),vv=(0,-6.3))
    s.wire((137.16,38.1),(137.16,40.64),s.p('U2',3)); s.nc('U2',4)
    C(s,'C2','4u7 ',129.54,45.72); s.wire((129.54,38.1),s.p('C2',1)); s.wire(s.p('C2',2),(129.54,54.61),(180.34,54.61)); s.wire(s.p('U2',2),(149.86,54.61)); s.pwr('GND',(149.86,54.61))
    s.wire(s.p('U2',5),(180.34,38.1)); C(s,'C3','10u',180.34,45.72); s.wire((180.34,38.1),s.p('C3',1)); s.wire(s.p('C3',2),(180.34,54.61)); s.pwr('+3V3',(170.18,38.1))
    # ---- MCU ----
    X,Y=210.82,139.7
    s.sym('MCU_RaspberryPi:RP2354A','U1','RP2354A',X,Y,mpn='RP2354A',lcsc='C41378174',fp='Package_DFN_QFN:QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm',rv=(17,47.6),vv=(17,50.2))
    P=lambda n:s.p('U1',n); b=88.9
    s.wire(P(53),(P(53)[0],b),(P(49)[0],b),P(49)); s.wire(P(44),(P(44)[0],b)); s.wire(P(54),(P(54)[0],b)); s.wire(P(1),(P(1)[0],b)); s.pwr('+3V3',(P(54)[0],b))
    # AVDD filter
    s.wire(P(46),(P(46)[0],b),(175.26,b)); s.lab('VREG_AVDD',(190.5,b),'l'); s.flag((191.77,b))
    R(s,'R4','33',175.26,81.28); s.wire(s.p('R4',2),(175.26,b)); s.pwr('+3V3',s.p('R4',1)); C(s,'C6','4u7',175.26,96.52); s.wire((175.26,b),s.p('C6',1)); s.pwr('GND',s.p('C6',2))
    # core supply
    r=83.82
    s.wire(P(50),(P(50)[0],r),(271.78,r)); s.wire(P(6),(P(6)[0],r)); s.wire(P(48),(P(48)[0],73.66),(231.14,73.66))
    s.sym('Device:L','L1','3.3uH (orientation matters)',234.95,73.66,270,fp='Inductor_SMD:L_Abracon_AOTA-B201610S',mpn='AOTA-B201610S3R3-101-T',lcsc='C42411119',rv=(0,-5.2),vv=(0,-2.9))
    s.lab('VREG_LX',(218.44,73.66))
    a,c=s.p('L1',1),s.p('L1',2); assert c[0]<a[0]; s.wire(a,(243.84,73.66),(243.84,r))
    C(s,'C5','4u7w',251.46,90.17); s.wire((251.46,r),s.p('C5',1)); s.pwr('GND',s.p('C5',2)); s.pwr('+1V1',(261.62,r)); s.flag((271.78,r))
    s.wire(P(61),(P(61)[0],187.96),(P(47)[0],187.96),P(47)); s.pwr('GND',(P(61)[0],187.96))
    # RUN / BOOTSEL
    for pin,rr,sw,nm,y in((26,'R6','SW2','RESET',116.84),(60,'R5','SW1','BOOTSEL',134.62)):
        R(s,rr,'1k',172.72,y,90); s.wire(P(pin),s.p(rr,2)); s.sym('Switch:SW_Push',sw,nm,154.94,y,fp='Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A',mpn='TS-1187A-B-A-B',lcsc='C318884',rv=(0,-6),vv=(0,2.6))
        s.wire(s.p(sw,2),s.p(rr,1)); s.wire(s.p(sw,1),(144.78,y)); s.pwr('GND',(144.78,y))
    s.lab('RUN',(184.15,116.84),'l'); s.lab('~{QSPI_SS}',(184.15,134.62),'l')
    s.lab('USB_DM',P(51),'l'); s.lab('USB_DP',P(52),'l'); s.nc('U1',55,56,57,58,59)
    # crystal
    s.sym('Device:Crystal_GND24','Y1','12MHz',160.02,160.02,270,fp='Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',mpn='ABM8-272-T3',lcsc='C20625731',rv=(7,-1.3),vv=(7,1.3))
    s.wire(P(21),(160.02,154.94),s.p('Y1',1)); R(s,'R7','1k',175.26,165.1,90); s.wire(P(22),s.p('R7',2)); s.wire(s.p('R7',1),(160.02,165.1),s.p('Y1',3))
    C(s,'C18','15p',149.86,154.94,90); C(s,'C19','15p',149.86,165.1,90)
    s.wire((160.02,154.94),s.p('C18',2)); s.wire((160.02,165.1),s.p('C19',2)); s.wire(s.p('C18',1),(142.24,154.94),(142.24,170.18)); s.wire(s.p('C19',1),(142.24,165.1)); s.wire(s.p('Y1',2),(142.24,160.02)); s.pwr('GND',(142.24,170.18))
    s.lab('XIN',(180.34,154.94)); s.lab('XOUT',(180.34,165.1))
    # SWD
    s.sym('Connector_Generic:Conn_01x03','J2','SWD debug',154.94,182.88,mirror='y',fp='Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',mpn='PZ254V-11-03P',lcsc='C2937625',rv=(0,-6),vv=(0,6))
    s.lab('SWCLK',P(24),'l'); s.lab('SWDIO',P(25),'l'); s.lab('SWCLK',s.p('J2',1)); s.lab('SWDIO',s.p('J2',3)); s.wire(s.p('J2',2),(177.8,182.88)); s.pwr('GND',(177.8,182.88))
    # GPIO
    for pin,net,sh in((2,'MCU_MISO','input'),(3,'MCU_LATCH','output'),(9,'MCU_SCK','output'),(10,'MCU_MOSI','output'),(12,'nMCU_OE','output'),(13,'nMCU_DRDY','input')):
        q=P(pin); s.wire(q,(q[0]+5.08,q[1])); s.glab(net,(q[0]+5.08,q[1]),'r',sh)
    s.text('SPI0 (mode 0): GPIO0 = RX, GPIO6 = SCK, GPIO7 = TX. Plain GPIO:\\nGPIO1 = latch, GPIO8 = output enable, GPIO9 = data ready.'.replace('\\n','\n'),266.7,104.14,1.6)
    s.nc('U1',4,5,7,8,14,15,16,17,18,19,27,28,29,31,32,33,34,35,36,40,41,42,43)
    q=P(37); R(s,'R8','1k',250.19,q[1],90); s.wire(q,s.p('R8',1)); s.sym('Device:LED','D1','STATUS (red)',264.16,q[1],180,fp='LED_SMD:LED_0603_1608Metric',mpn='KT-0603R',lcsc='C2286',rv=(0,-4),vv=(0,4.2))
    s.wire(s.p('R8',2),s.p('D1',2)); s.wire(s.p('D1',1),(274.32,q[1])); s.pwr('GND',(274.32,q[1]))
    # decoupling
    s.box(20,205,302,250,'Decoupling (one capacitor at each supply pin)')
    def rail(net,refs,x0):
        x=x0
        for r_,v in refs: C(s,r_,v,x,228.6); s.wire((x,220.98),s.p(r_,1)); s.wire(s.p(r_,2),(x,236.22)); x+=17.78
        s.wire((x0,220.98),(x-17.78,220.98)); s.wire((x0,236.22),(x-17.78,236.22)); s.pwr(net,(x0,220.98)); s.pwr('GND',(x0,236.22))
    rail('+3V3',[('C4','4u7w')]+[(f'C{i}','100n') for i in range(7,15)],38.1); rail('+1V1',[('C15','100n'),('C16','100n'),('C17','100n')],215.9)
    s.text('C4 belongs to VREG_VIN (pin 49), C5 and L1 to VREG_LX / VREG_FB.\nPlacement and copper follow the Raspberry Pi RP2350A minimal board.',50,243.5,1.6)
    s.text('NOTES\n- RP2354A has 2 MB flash in the package: QSPI pins stay open, only QSPI_SS is\n  brought out for BOOTSEL.\n- To load firmware: hold BOOTSEL, press RESET, release BOOTSEL; the board\n  appears as a USB drive.\n- USB shield joins GND through R1 // C1.',292,30,1.7)
    return s
def sheet_iso():
    s=Sheet('Isolation barrier','isolation.kicad_sch','Isolation barrier: optocouplers and isolated 5 V supply')
    def cell(u,name,cx,cy,fwd,r,rv,cap,inn,out):
        s.sym('Isolator:TLP2361',u,'TLP2361',cx,cy,mirror='' if fwd else 'y',mpn='TLP2361(TPL,E',lcsc='C107626',rv=(-6.6 if fwd else 6.6,-11.4),vv=(-6.6 if fwd else 6.6,-9.1))
        P=lambda n:s.p(u,n); k=1 if fwd else -1
        led,det=('+3V3','GND'),('+5V_ISO','GNDISO')
        if not fwd: led,det=det,led
        a=P(1); s.wire(a,(a[0]-k*5.08,a[1])); s.pwr(led[0],(a[0]-k*5.08,a[1]))
        c=P(3); R(s,r,rv,c[0]-k*12.7,c[1],90); near,far=(2,1) if fwd else (1,2)
        s.wire(c,s.p(r,near)); f=s.p(r,far)
        if inn: s.wire(f,(f[0]-k*2.54,f[1])); s.glab(inn,(f[0]-k*2.54,f[1]),'l' if fwd else 'r','input')
        o=P(5); s.wire(o,(o[0]+k*25.4,o[1])); s.glab(out,(o[0]+k*25.4,o[1]),'r' if fwd else 'l','output')
        v,gg=P(6),P(4); xc=cx+k*22.86
        s.wire(v,(v[0],v[1]-2.54),(xc,v[1]-2.54)); s.wire(gg,(gg[0],gg[1]+2.54),(xc,gg[1]+2.54)); C(s,cap,'100n',xc,cy+(5.08 if fwd else 5.08))
        s.wire((xc,v[1]-2.54),s.p(cap,1)); s.wire(s.p(cap,2),(xc,gg[1]+2.54)); s.pwr(det[0],(xc,v[1]-2.54)); s.pwr(det[1],(xc,gg[1]+2.54))
        s.text(name,cx-30,cy-21,1.8,True); return f
    L,RR=100.33,303.53; ys=(60.96,116.84,172.72)
    cell('U5','Serial clock',L,ys[0],True,'R9','470','C20','MCU_SCK','ISO_SCK')
    cell('U6','Command data to meter side',L,ys[1],True,'R10','470','C21','MCU_MOSI','ISO_MOSI')
    cell('U7','Latch outputs / load inputs',L,ys[2],True,'R11','470','C22','MCU_LATCH','ISO_LATCH')
    cell('U8','Output enable (off = front panel in control)',RR,ys[0],True,'R12','470','C23','nMCU_OE','nISO_OE')
    cell('U9','Reading data to MCU',RR,ys[1],False,'R13','1k ','C24','ISO_MISO','MCU_MISO')
    f=cell('U10','Data ready (PRINT level)',RR,ys[2],False,'R14','1k ','C25',None,'nMCU_DRDY')
    q=(f[0]+7.62,f[1]+5.08); s.sym('Transistor_FET:AO3400A','Q1','AO3400A',q[0]+2.54,q[1]+5.08,mirror='y',fp='Package_TO_SOT_SMD:SOT-23',mpn='AO3400A',lcsc='C20917',rv=(-8,0),vv=(-8,2.5))
    d=s.p('Q1',3); s.wire(f,(d[0],f[1]),d); s.pwr('GNDISO',s.p('Q1',2)); gt=s.p('Q1',1); s.wire(gt,(gt[0]+2.54,gt[1])); s.glab('PRINT_LEVEL',(gt[0]+2.54,gt[1]),'r','input')
    # barrier lines
    for x in(L,RR):
        for y in ys:
            for y0,y1 in((y-22,y-13),(y+13,y+21)): s.items.append(['polyline',['pts',['xy',x+(1.5),y0],['xy',x+1.5,y1]],['stroke',['width',0.4],['type','dash'],['color',200,0,0,1]],['uuid',Q(s.id('l'))]])
    # DC-DC
    y=228.6; s.box(20,199,400,250,'Isolated 5 V supply (SKB has no supply pin, so the meter side is fed from USB)')
    s.sym('solartron:IB0505LS-1WR3','U4','IB0505LS-1WR3',154.94,y,rv=(0,-9.2),vv=(0,-6.8),mpn='IB0505LS-1WR3',lcsc='C5369607')
    s.pwr('+5V',(63.5,y-2.54)); s.sym('Device:FerriteBead','FB1','600R@100MHz',81.28,y-2.54,90,fp='Inductor_SMD:L_0603_1608Metric',mpn='GZ1608D601TF',lcsc='C1002',rv=(0,-3.6),vv=(0,3.6))
    s.wire((63.5,y-2.54),s.p('FB1',1)); s.wire(s.p('FB1',2),s.p('U4',1)); s.flag((95.25,y-2.54)); C(s,'C26','4u7 ',109.22,y+5.08); s.wire((109.22,y-2.54),s.p('C26',1)); s.wire(s.p('C26',2),(109.22,y+12.7)); s.wire(s.p('U4',2),(132.08,y+2.54),(132.08,y+12.7),(109.22,y+12.7)); s.pwr('GND',(109.22,y+12.7))
    vo,g0=s.p('U4',6),s.p('U4',4); s.wire(vo,(203.2-3.81,y-2.54)); s.sym('Device:FerriteBead','FB2','600R@100MHz',203.2,y-2.54,90,fp='Inductor_SMD:L_0603_1608Metric',mpn='GZ1608D601TF',lcsc='C1002',rv=(0,-3.6),vv=(0,3.6))
    bot=y+12.7; s.wire(g0,(177.8,y+2.54),(177.8,bot),(309.88,bot)); C(s,'C27','10u',185.42,y+5.08); s.wire((185.42,y-2.54),s.p('C27',1)); s.wire(s.p('C27',2),(185.42,bot)); s.pwr('GNDISO',(203.2,bot))
    s.wire(s.p('FB2',2),(309.88,y-2.54)); s.pwr('+5V_ISO',(228.6,y-2.54)); s.flag((213.36,y-2.54))
    C(s,'C28','10u',236.22,y+5.08); s.wire((236.22,y-2.54),s.p('C28',1)); s.wire(s.p('C28',2),(236.22,bot))
    R(s,'R15','330 1/4W',264.16,y+5.08); s.wire((264.16,y-2.54),s.p('R15',1)); s.wire(s.p('R15',2),(264.16,bot))
    R(s,'R16','1k ',309.88,y+1.27); s.sym('Device:LED','D2','ISO POWER (red)',309.88,y+8.89,90,fp='LED_SMD:LED_0603_1608Metric',mpn='KT-0603R',lcsc='C2286',rv=(6,-1.3),vv=(11.5,1.3))
    s.text('R15 and D2 keep the converter above\nits 10% minimum load (20 mA).',330,y-4,1.6)
    return s
def sheet_in():
    s=Sheet('Meter outputs to shift registers','inputs.kicad_sch','36 meter outputs into five 74HCT165 shift registers')
    pos={'U13':(104.14,91.44),'U14':(236.22,91.44),'U15':(368.3,91.44),'U16':(104.14,205.74),'U17':(236.22,205.74)}
    rn=1
    for i,u in enumerate(CHAIN165):
        X,Y=pos[u]; s.sym('74xx:74HC165',u,'74HCT165D',X,Y,fp='Package_SO:SOIC-16_3.9x9.9mm_P1.27mm',mpn='74HCT165D,653',lcsc='C456131',rv=(9,-22.4),vv=(9,-20),ds='https://assets.nexperia.com/documents/data-sheet/74HC_HCT165.pdf')
        A,B,PA,PB=f'RN{4*i+1}',f'RN{4*i+2}',f'RN{4*i+3}',f'RN{4*i+4}'
        rp=dict(fp='Resistor_SMD:R_Array_Convex_4x0603')
        s.sym('Device:R_Pack04',A,'4k7',X-25.4,Y-10.16,90,rv=(0,-8.1),vv=(0,-5.8),mpn='4D03WGJ0472T5E',lcsc='C1980',**rp)
        s.sym('Device:R_Pack04',B,'4k7',X-25.4,Y+2.54,270,rv=(-4.3,8.4),vv=(-4.3,10.7),mpn='4D03WGJ0472T5E',lcsc='C1980',**rp)
        s.sym('Device:R_Pack04',PA,'100k',X-39.37,Y+20.32,180,rv=(10,-1.2),vv=(10,1.2),mpn='4D03WGJ0104T5E',lcsc='C1996',**rp)
        s.sym('Device:R_Pack04',PB,'100k',X-55.88,Y+20.32,0,rv=(-10,-1.2),vv=(-10,1.2),mpn='4D03WGJ0104T5E',lcsc='C1996',**rp)
        pin={'D0':11,'D1':12,'D2':13,'D3':14,'D4':3,'D5':4,'D6':5,'D7':6}
        for d in range(8):
            q=s.p(u,pin[f'D{d}'])
            if d<4: el=4-d; near,far,pd,pg,ser,pul=el,9-el,el,9-el,A,PA
            else: el=d-3; near,far,pd,pg,ser,pul=9-el,el,9-el,el,B,PB
            s.wire(s.p(ser,near),q); f=s.p(ser,far); xl=X-66.04; assert f[1]==q[1]
            s.wire(f,(xl,f[1])); t=s.p(pul,pd); s.wire((t[0],f[1]),t); b=s.p(pul,pg); s.wire(b,(b[0],Y+27.94))
            n=REG165[u].get(f'D{d}'); net=DSUB[n][0] if n else SPARE165[u][f'D{d}']
            if n: s.glab(net,(xl,f[1]),'l','input')
            elif net=='GNDISO': s.pwr(net,(xl,f[1]),270)
            else: s.pwr(net,(xl,f[1]),90)
        s.wire((s.p(PB,1)[0],Y+27.94),(s.p(PA,8)[0],Y+27.94)); s.pwr('GNDISO',(X-46.99,Y+27.94))
        for pn,net in((1,'ISO_LATCH'),(2,'ISO_SCK')): q=s.p(u,pn); s.glab(net,q,'l','input')
        q=s.p(u,15); s.wire(q,(q[0],Y+25.4+2.54),(X,Y+27.94)); s.wire(s.p(u,8),(X,Y+27.94)); s.pwr('GNDISO',(X,Y+27.94))
        s.glab(f'CHAIN{i}',s.p(u,10),'l','input'); q=s.p(u,9); s.glab(f'CHAIN{i+1}' if i<4 else 'ISO_MISO',q,'r','output'); s.nc(u,7)
        c=f'C{32+i}'; C(s,c,'100n',X+20.32,Y+7.62); v=s.p(u,16); s.pwr('+5V_ISO',s.p(c,1)); s.pwr('GNDISO',s.p(c,2)); s.pwr('+5V_ISO',v)
    s.text('Reading the chain (SPI mode 0, 56 clocks)\n\n1. Pulse LATCH low, then high. Low loads all meter outputs into U13-U17;\n    the rising edge moves the commands sent last time to the U11/U12 outputs.\n2. Clock 56 bits. MISO gives U17 D7 first ... U13 D0, then the 16 command\n    bits that were in U12 / U11 (read-back check).\n3. MOSI sends 40 don\'t-care bits, then the 16 command bits.\n\nU13 D7, D6, D1, D0 read 1 1 0 0: a fixed marker for the frame check.\n\nEach line: 100k pull-down (defined level with the meter off or unplugged),\nthen 4k7 in series, so a powered meter cannot feed an unpowered board.\n74HCT inputs accept the TTL levels of the meter (high >= 2.4 V).',288,165,1.7)
    return s
def sheet_cmd():
    s=Sheet('Meter connector and command drivers','commands.kicad_sch','D-sub to SKB and open-drain command drivers')
    X,Y=109.22,144.78
    s.sym('solartron:DD50P_Solartron_SKB','J3','DD50P364TXLF',X,Y,rv=(0,-37),vv=(0,-34.6),mpn='DD50P364TXLF',lcsc='C5402574')
    for n in range(1,51):
        q=s.p('J3',n); net,dr,_=DSUB[n]; d='l' if n<=25 else 'r'; k=-1 if n<=25 else 1
        if dr=='g': s.wire(q,(q[0]+45.72,q[1])); s.pwr('GNDISO',(q[0]+45.72,q[1]),90)
        else: s.glab(net,q,d,'output' if dr=='i' else 'input')
    m=s.p('J3','MP'); s.wire(m,(m[0],m[1]+5.08)); y=m[1]+5.08; s.lab('CHASSIS',(m[0],m[1]+2.54)) ; s.wire((m[0]-7.62,y),(m[0]+7.62,y))
    R(s,'R21','1M',m[0]-7.62,y+6.35); C(s,'C29','4n7',m[0]+7.62,y+6.35); s.wire((m[0]-7.62,y),s.p('R21',1)); s.wire((m[0]+7.62,y),s.p('C29',1)); yb=y+12.7
    s.wire(s.p('R21',2),(m[0]-7.62,yb),(m[0]+7.62,yb),s.p('C29',2)); s.wire((m[0],yb),(m[0],yb+1.27)); s.pwr('GNDISO',(m[0],yb+1.27))
    for u,cy,ser,out in(('U11',76.2,'ISO_MOSI','CMD_CHAIN'),('U12',152.4,'CMD_CHAIN','CHAIN0')):
        cx=271.78; s.sym('solartron:TPIC6B595',u,'TPIC6B595DWR',cx,cy,mpn='TPIC6B595DWR',lcsc='C7094',rv=(10,-16.5),vv=(10,-14.1))
        for pn,net in((3,ser),(13,'ISO_SCK'),(12,'ISO_LATCH'),(9,'nISO_OE')): s.glab(net,s.p(u,pn),'l','input')
        q=s.p(u,8); s.wire(q,(q[0]-22.86,q[1])); s.pwr('+5V_ISO',(q[0]-22.86,q[1]),90)
        s.pwr('+5V_ISO',s.p(u,2)); s.pwr('GNDISO',s.p(u,10)); s.glab(out,s.p(u,18),'r','output')
        dp={0:4,1:5,2:6,3:7,4:14,5:15,6:16,7:17}
        for d,pn in dp.items():
            n=TPIC[u].get(d)
            if n is None: s.nc(u,pn)
            else: s.glab('PULSE_DRV' if n==40 else DSUB[n][0],s.p(u,pn),'r','output')
        c={'U11':'C30','U12':'C31'}[u]; C(s,c,'100n',cx+50.8,cy); s.pwr('+5V_ISO',s.p(c,1)); s.pwr('GNDISO',s.p(c,2))
    # OE pull-up
    R(s,'R17','10k',228.6,190.5); s.pwr('+5V_ISO',s.p('R17',1)); s.wire(s.p('R17',2),(228.6,198.12),(233.68,198.12)); s.glab('nISO_OE',(233.68,198.12),'r','input')
    s.text('Keeps the drivers off while\nthe supplies come up.',223,206,1.6)
    # pulse driver
    s.box(262,180,402,250,'SAMPLE pulse driver (active high, 5 V)')
    s.sym('Transistor_FET:AO3401A','Q2','AO3401A',317.5,215.9,mirror='x',fp='Package_TO_SOT_SMD:SOT-23',mpn='AO3401A',lcsc='C15127',rv=(9,-1.3),vv=(9,1.3))
    gt,sr,dn=s.p('Q2',1),s.p('Q2',2),s.p('Q2',3); assert sr[1]<dn[1]
    s.wire(gt,(292.1,gt[1])); s.glab('PULSE_DRV',(292.1,gt[1]),'l','input'); R(s,'R18','10k',304.8,207.01); s.wire(s.p('R18',2),(304.8,gt[1])); s.wire(s.p('R18',1),(304.8,200.66),(sr[0],200.66),sr); s.pwr('+5V_ISO',(sr[0],200.66))
    s.wire(dn,(dn[0],226.06),(341.63,226.06)); R(s,'R19','100',345.44,226.06,90); s.glab('SAMPLE_PULSE',s.p('R19',2),'r','output')
    R(s,'R20','10k',332.74,233.68); s.wire((332.74,226.06),s.p('R20',1)); s.pwr('GNDISO',s.p('R20',2))
    s.text('COMMAND BITS\nA 1 in the register pulls its line low; 0 releases it and\nthe 4k7 pull-up inside the interface unit takes it high.\nWith USB unplugged, in reset, or with OE off, every line is\nreleased and the front panel works as normal.\n\nSAMPLE_PULSE is the exception: 1 = line high (5 V), 0 = low.',318,30,1.7)
    s.text('J3 plugs into SKB on the 70754 interface unit.\nPin names follow the connection table on p. 9.9 of the manual.\nThe manual contradicts itself on pins 42/43 (p. 9.2 against p. 9.9);\nboth pins are driven separately, so firmware decides. See README.',20,30,1.7)
    return s

def root():
    s=Sheet('Root',PRJ+'.kicad_sch','Solartron 7075 isolated USB interface: overview','A4')
    ex=[]
    sh=[sheet_mcu(),sheet_iso(),sheet_in(),sheet_cmd()]
    desc=['USB-B connector, RP2354A,\n3.3 V regulator, buttons,\nSWD, status LED','6 x TLP2361 optocoupler,\nisolated 5 V converter','36 meter outputs into\n5 x 74HCT165','D-sub plug to SKB,\n2 x TPIC6B595 open-drain\ndrivers, SAMPLE pulse']
    at=[(20,50),(95,50),(170,30),(170,90)]
    for i,(q,d,(x,y)) in enumerate(zip(sh,desc,at)):
        q.path=U('sheet'+q.file); w,h=62,40
        ex.append(['sheet',['at',x,y],['size',w,h],['fields_autoplaced','yes'],['stroke',['width',0.2],['type','solid']],['fill',['color',255,255,225,1]],['uuid',Q(q.path)],
          ['property',Q('Sheetname'),Q(q.name),['at',x,y-1,0],['effects',['font',['size',1.5,1.5]],['justify','left','bottom']]],
          ['property',Q('Sheetfile'),Q(q.file),['at',x,y+h+0.6,0],['effects',['font',['size',1.1,1.1]],['justify','left','top']]],
          ['instances',['project',Q(PRJ),['path',Q(f'/{s.uuid}'),['page',Q(str(i+2))]]]]])
        s.text(d,x+4,y+10,2.0)
    def arrow(a,b): s.items.append(['polyline',['pts',['xy',*a],['xy',*b]],['stroke',['width',0.6],['type','solid'],['color',0,0,160,1]],['uuid',Q(s.id('a'))]])
    arrow((82,70),(95,70)); arrow((157,64),(170,54)); arrow((157,76),(170,106))
    s.items.append(['polyline',['pts',['xy',126,46],['xy',126,25]],['stroke',['width',0.6],['type','dash'],['color',200,0,0,1]],['uuid',Q(s.id('a'))]])
    s.items.append(['polyline',['pts',['xy',126,92],['xy',126,138]],['stroke',['width',0.6],['type','dash'],['color',200,0,0,1]],['uuid',Q(s.id('a'))]])
    s.text('USB side (GND)',84,28,2,True); s.text('Meter side (GNDISO)',129,28,2,True)
    s.text('The board plugs into SKB, the 50-way socket on the 70754 Parallel BCD Interface Unit (manual section 9).\nSignals crossing the barrier: SCK, MOSI, MISO, LATCH, /OE, /DRDY. Nets with the same global label are connected between sheets.',20,146,1.8)
    for i,q in enumerate(sh): q.write(s.uuid,i+2)
    s.write(s.uuid,1,ex)
    json.dump(PARTS,open(f'{OUT}/scripts/parts.json','w'),indent=1)
    open(f'{OUT}/sym-lib-table','w').write('(sym_lib_table\n  (version 7)\n  (lib (name "solartron")(type "KiCad")(uri "${KIPRJMOD}/lib/solartron.kicad_sym")(options "")(descr "Project symbols"))\n)\n')
    open(f'{OUT}/fp-lib-table','w').write('(fp_lib_table\n  (version 7)\n  (lib (name "solartron")(type "KiCad")(uri "${KIPRJMOD}/lib/solartron.pretty")(options "")(descr "Project footprints"))\n)\n')
if __name__=='__main__': root()
