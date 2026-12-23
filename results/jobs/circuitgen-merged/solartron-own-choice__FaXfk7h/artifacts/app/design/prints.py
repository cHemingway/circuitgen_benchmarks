from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as col
from reportlab.lib.pagesizes import A3,landscape
import json,math,collections
W,H=landscape(A3);parts=json.load(open('parts.json'));ink='#102B42';teal='#007670';gold='#994616';pale='#EDF5F5';gray='#50657A';edge='#A7BBC6';white='#FFFFFF'
def start(fn):
 global c
 c=Canvas(fn,pagesize=(W,H));c.setTitle('7075   /   '+fn.split('/')[-1].split('.')[0]);c.setAuthor('SKB   /   R1')
def txt(x,y,s,size=10,color=ink,b=False,align='l',rot=0):
 c.saveState();c.translate(x,H-y);c.rotate(rot);c.setFillColor(col(color));c.setFont('Helvetica-Bold' if b else 'Helvetica',size);{'l':c.drawString,'m':c.drawCentredString,'r':c.drawRightString}[align](0,-size*.34,str(s));c.restoreState()
def ln(x,y,u,v,clr=ink,w=.85):
 c.setStrokeColor(col(clr));c.setLineWidth(w);c.line(x,H-y,u,H-v)
def box(x,y,w,h,fill=white,border=ink,sw=.8):
 c.setFillColor(col(fill));c.setStrokeColor(col(border));c.setLineWidth(sw);c.rect(x,H-y-h,w,h,fill=1,stroke=int(bool(sw)))
def circ(x,y,r,fill=white,border=ink):
 c.setFillColor(col(fill));c.setStrokeColor(col(border));c.setLineWidth(.75);c.circle(x,H-y,r,fill=1,stroke=1)
def head(i,title,sub,total=3,cat='SCHEMATIC'):
 txt(32,30,'7075    /    PARALLEL BCD',11,teal,1);txt(32,56,title,22,ink,1)
 txt(W-32,31,'SKB     /     R1       +       '+cat+'     %02d   /   %02d'%(i,total),11,teal,1,'r');txt(W-32,57,sub,10,gray,0,'r')
 ln(32,78,W-32,78,ink,1.4);ln(32,802,W-32,802,edge)
 txt(32,819,'SOLARTRON   70754      /      RP2354A     +     USB FS',9,gray,1)
 txt(W-32,819,'A3     /     '+('Matching net names connect across all sheets.     X   =   no external connection.     _N   =   active low.' if cat=='SCHEMATIC' else 'Board outline    134 x 48 mm      /      Dimensions in mm'),9,gray,0,'r')
def bar(x,y,w,v):
 box(x,y-10,w,20,pale,pale,0);txt(x+7,y,v,10,teal,1)
def color(n):return gray if n in ['GND','ISO_GND'] else gold if n in ['VBUS','SW_5V','ISO_5V','1V1','3V3'] else teal
def label(x,y,n,align='l',size=9.3):
 if n:txt(x,y,n,size,color(n),1,align)
 else:
  for a in [1,-1]:ln(x-2.7,y-2.7*a,x+2.7,y+2.7*a,gray)
done=set()
def chip(r,cx,y,w,names,split=None,dy=15,idx=None):
 d=parts[r];names=names.split();nums=list(map(str,idx or range(1,len(names)+1)))
 assert set(nums)==set(d['pins']),r
 done.add(r)
 cut=split or (len(nums)+1)//2;h=max(cut,len(nums)-cut)*dy+26
 box(cx-w/2,y,w,h,'#F7FAFB');box(cx-w/2,y,w,21,ink)
 txt(cx,y+10.5,r+'   '+d['value'],9.5,white,1,'m')
 for i,(p,nm) in enumerate(zip(nums,names)):
  a=-1 if i<cut else 1;yy=y+30+dy*(i if a==-1 else len(nums)-i-1)
  x=cx+a*w/2
  txt(x-6*a,yy,nm,9,ink,0,'l' if a<0 else 'r')
  ln(x,yy,x+23*a,yy);txt(x+10*a,yy-5,p,7,gray,0,'m')
  n=d['pins'][p];label(x+(28 if n else 24)*a,yy,n,'r' if a<0 else 'l')
def passive(r,x,y):
 d=parts[r];done.add(r);n,m=d['pins'].values()
 label(x-41,y,n,'r');label(x+41,y,m)
 cap=r[0]=='C';s=2 if cap else 13
 ln(x-36,y,x-s,y);ln(x+s,y,x+36,y)
 if cap:
  for a in [1,-1]:ln(x+a*s,y-6,x+a*s,y+6,ink,1.6)
 else:box(x-13,y-3.5,26,7)
 txt(x,y-11,r+'  '+d['value'],8.7,ink,1,'m')
def note(x,y,v):txt(x,y,v,10,gray)
def schematic():
 start('../output/schematic.pdf')
 head(1,'USB controller and local supplies','All returns on this sheet connect to USB ground. The meter supply starts under firmware control.')
 bar(32,100,356,'01    /    Processor and stacked flash')
 m='IOVDD GPIO0 GPIO1 GPIO2 GPIO3 DVDD GPIO4 GPIO5 GPIO6 GPIO7 IOVDD GPIO8 GPIO9 GPIO10 GPIO11 GPIO12 GPIO13 GPIO14 GPIO15 IOVDD XIN XOUT DVDD SWCLK SWDIO RUN GPIO16 GPIO17 GPIO18 IOVDD GPIO19 GPIO20 GPIO21 GPIO22 GPIO23 GPIO24 GPIO25 IOVDD DVDD GPIO26 GPIO27 GPIO28 GPIO29 ADC_AVDD IOVDD VREG_AVDD VREG_PGND VREG_LX VREG_VIN VREG_FB USB_DM USB_DP USB_OTP_VDD QSPI_IOVDD SD3 SCLK SD0 SD2 SD1 QSPI_SS EP /GND'.replace('EP /GND','EP_GND')
 chip('U1',209,128,176,m,31,16.2)
 note(36,678,'U1 uses the 1.1 V external core supply option in Fig. 24.')
 note(36,696,'Ground FB and PGND. Leave LX open. Flash is internal.')
 bar(32,732,356,'02    /    Service pads')
 for i in range(8):
  r='TP'+str(i+1);done.add(r);x=48+46*i;y=766;circ(x,y,3);ln(x,y+3,x,y+10);txt(x,y-11,r,8,ink,1,'m');label(x,y+18,parts[r]['value'],'m',8)
 bar(408,100,750,'03    /    USB Type B, transient suppression and 27 ohm source resistors')
 chip('J2',522,126,111,'VBUS D- D+ GND SHELL',3,17)
 chip('D1',780,126,121,'IO1 GND IO2 IO2 VBUS IO1',3,17)
 for i in [5,6]:passive('R'+str(i),1034,149+35*(i-5))
 bar(408,232,750,'04    /    Power tree')
 for x,r,n in [(521,'U2','IN GND EN NC OUT'),(780,'U3','IN GND EN NC OUT'),(1033,'U4','VIN GND ON NC QOD OUT')]:chip(r,x,257,112,n,3,17)
 for x,rs in [(520,['C1','C2']),(780,['C3','C4']),(1033,['C36','R8'])]:
  for i,r in enumerate(rs):passive(r,x,362+i*32)
 bar(408,430,750,'05    /    12 MHz reference, reset and boot selection')
 chip('Y1',520,460,111,'X1 CASE X2 CASE',2,18)
 for x,rs in [(779,['R7','C34','C35']),(1033,['R10','R11','R9'])]:
  for i,r in enumerate(rs):passive(r,x,469+i*30)
 note(414,559,'Strap TP1 to TP2 and pulse RUN low to enter the ROM USB loader. TP8 is a 3.3 V sense pad.')
 bar(408,598,750,'06    /    U1 bypass network')
 for i in range(12):passive('C'+str(i+22),520+252*(i//4),637+37*(i%4))
 note(414,782,'C23, C26 and C29 bypass DVDD. C33 supplies local bulk capacitance for VREG. Units are F and ohms.')
 c.showPage()
 head(2,'Optical isolation and switched power','Only U13 through U19 and PS1 span the copper gap. No ground, shield or bypass connection crosses it.')
 bar(32,101,433,'07    /    USB domain      +      GPIO drive and return')
 bar(472,101,246,'08    /    TLP2361 optical channels')
 bar(725,101,433,'09    /    Meter domain      +      TTL logic')
 for i,name in enumerate(['Serial readback','Parallel capture','Shift clock','Serial command','Output latch','Output enable','PRINT interrupt']):
  k=i+13;r='U'+str(k);d=parts[r]['pins'];done.add(r);rev=i in [0,6];sg=-1 if rev else 1
  y=154+78*i;cx=595;box(cx-86,y-31,172,62,'#F7FAFB')
  txt(cx,y-21,r+'    /    TLP2361',9,ink,1,'m')
  txt(37,y-9,name,11,ink,1);txt(37,y+10,'TO HOST' if rev else 'TO METER',8.5,teal,1)
  for p,off,a,nm in [('1',-9,-sg,'A'),('3',17,-sg,'K'),('6',-9,sg,'VCC'),('5',5,sg,'OUT'),('4',19,sg,'GND')]:
   x=cx+86*a;yy=y+off
   txt(x-a*7,yy,nm,9,ink,0,'r' if a>0 else 'l')
   ln(x,yy,x+a*25,yy);txt(x+a*12,yy-5,p,7,gray,0,'m');label(x+a*30,yy,d[p],'l' if a>0 else 'r')
  # optical transfer arrow
  ln(cx,y-12,cx,y+24,edge,1.4)
  for yy in [y+1,y+12]:
   ln(cx-sg*20,yy,cx+sg*20,yy,teal,1.3)
   for dy in [-3,3]:ln(cx+sg*20,yy,cx+sg*14,yy+dy,teal,1.3)
  passive(('C' if rev else 'R')+str(k),304,y+5)
  passive(('R' if rev else 'C')+str(k),944,y+5)
  ln(32,y+39,1158,y+39,edge,.45)
 bar(32,691,1126,'10    /    Regulated 5 V to 5 V converter')
 chip('PS1',595,717,162,'-VIN +VIN +VOUT -VOUT',2,16,[1,2,4,6])
 passive('C21',302,748);passive('C20',944,748)
 txt(37,742,'Switched by U4',10,ink,1);txt(37,762,'GPIO7  /  POWER',9,gray)
 c.showPage()
 head(3,'Meter connections and shift chains','J1 numbers follow SKB. In Dn_w, n is the decade exponent and w is the binary weight.')
 bar(32,100,288,'11    /    50-way male plug')
 chip('J1',174,126,107,' '.join(['OUT']*36+['0V']+['IN']*13),25,18)
 note(34,622,'OUT and IN are relative to the 70754.')
 note(34,645,'Q7 is sampled before each rising SCLK.')
 note(34,661,'Read U5 first and U9 last, D7 through D0.')
 note(34,684,'Shift U11 first and U10 last, D7 through D0.')
 note(34,700,'Only a rising LATCH updates the drains.')
 note(34,723,'Board 2 in the meter supplies the pull-ups.')
 note(34,739,'Pin 39 sinks to pin 37 for a contact sample.')
 note(34,755,'Pin 40 receives a positive pulse via U12.')
 bar(339,100,819,'12    /    Snapshot registers, open-drain command registers and signal conditioning')
 for i in range(8):
  x=471+277*(i%3);y=127+221*(i//3);r='U'+str(i+5)
  names='PL_N CP D4 D5 D6 D7 Q7_N GND Q7 DS D0 D1 D2 D3 CE_N VCC' if i<5 else 'VCC SER_IN DR0 DR1 DR2 DR3 CLR_N G_N SER_OUT RCK DR4 DR5 DR6 DR7 SRCK GND' if i<7 else '1A 1Y 2A 2Y 3A 3Y GND 4Y 4A 5Y 5A 6Y 6A VCC'
  chip(r,x,y,111,names,dy=17)
  passive('C'+str(i+5),x,y+187)
 for i,n in enumerate([1,2,3,4,12]):passive('R'+str(n),1025,592+i*34)
 note(915,761,'R3 damps SCLK at the source.')
 note(915,778,'R4 and R12 scale PRINT for gate 2.')
 assert done==set(parts),set(parts)-done
 c.showPage();c.save()
if __name__=='__main__':schematic()
