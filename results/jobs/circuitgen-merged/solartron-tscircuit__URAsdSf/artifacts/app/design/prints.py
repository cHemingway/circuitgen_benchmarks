from fab import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for tag,fontname in [('S','DejaVuSans'),('B','DejaVuSans-Bold'),('M','DejaVuSansMono')]:
 pdfmetrics.registerFont(TTFont(tag,'/usr/share/fonts/truetype/dejavu/'+fontname+'.ttf'))
navy='#132E47';teal='#006E68';gold='#AA501F';grey='#4F6779';pale='#EAF2F6';white='#FFFFFF';black='#142B3B'
def col(c):return HexColor(c)
def line(x,y,u,v,c=navy,w=.8):
 b.setStrokeColor(col(c));b.setLineWidth(w);b.line(x,y,u,v)
def boxat(x,y,w,h,c=navy,fill=None,lw=.8):
 b.setLineWidth(lw);b.setStrokeColor(col(c))
 if fill:b.setFillColor(col(fill))
 b.rect(x,y,w,h,stroke=1,fill=int(bool(fill)))
def tx(x,y,t,size=10,c=navy,font='S',align='left',limit=None):
 if limit:size=min(size,limit/max(.01,pdfmetrics.stringWidth(t,font,1)))
 b.setFillColor(col(c));b.setFont(font,size)
 {'left':b.drawString,'center':b.drawCentredString,'right':b.drawRightString}[align](x,y,t)
def dot(x,y,r,c):
 b.setFillColor(col(c));b.circle(x,y,r,fill=1,stroke=0)
def start(s):
 global b
 b=Canvas(str(out/(s+'.pdf')),pagesize=landscape(A3))
 b.setTitle('70754   /   USB interface     •     '+s)
def page(title,sub,num,group='SCHEMATIC'):
 b.setLineCap(1);b.setLineJoin(1)
 tx(36,800,'SOLARTRON    /    7075                                           70754     PARALLEL BCD     •     USB INTERFACE',10,teal,'B')
 tx(1154,800,group+'      /      A1       +       '+num,10,navy,'B','right')
 tx(35,756,title,25,navy,'B')
 tx(37,732,sub,11,grey)
 line(36,715,1154,715,teal,1.7)
 line(36,49,1154,49,grey)
 tx(36,27,'70754    /    SKB      •      RP2354A       /       FUNCTIONAL ISOLATION',9,grey,'B')
 tx(1154,27,'A3      •      '+('Same labels connect across sheets.    NC = open pad.    Suffix _N = active low.' if group=='SCHEMATIC' else 'Dimensions in mm     /     Print at actual size to preserve scale.'),9,grey,'S','right')
def polyline(pp,colr,w):
 b.setLineWidth(w);b.setStrokeColor(col(colr));path=b.beginPath();path.moveTo(*pp[0])
 for p in pp[1:]:path.lineTo(*p)
 b.drawPath(path)
def pcb():
 start('pcb')
 for k,ttl in enumerate(['Assembly   /   USB face','Assembly   /   meter face','L1   /   signals and components','L2   /   ground planes','L3   /   supply planes','L4   /   signals']):
  side=k==1
  page(ttl,('Looking directly at the underside. The plug faces the reader.' if side else 'Viewed from above, USB side facing the reader.')+'     •     3:1     /     118 × 52 mm     /     1.6 mm FR-4     /     4 layers',str(k+1).zfill(2)+'   OF   07','FABRICATION')
  b.saveState();b.translate(64*mm/2,90*mm);b.scale(mm*3,mm*3)
  if side:b.translate(118,0);b.scale(-1,1)
  boxat(0,0,118,52,navy,white,.14)
  if k>1:
   z=[0,2,3,1][k-2]
   if z in (2,3):
    for n,l,a,c in planes:
     if z==l:boxat(a,.5,c-a,51,teal if a<79 else navy,teal if a<79 else navy,.001)
    for m,x,y,w,h in plated:
     if not any(l==z and m==n and a<x<c for n,l,a,c in planes):dot(x,y,w/2+.205,white)
    for x,y,d in holes:dot(x,y,3.3,white)
   for n,w,l,ll in traces:
    if l==z:polyline(ll,navy,w)
  else:
   for ref,(a,c,u,v) in boxes.items():
    if (ref=='J1')==side:boxat(a,c,u-a,v-c,teal if a<78 else navy,pale,.08)
  for p in pads:
   if p['d'] or k>2:continue
   if side:continue
   boxat(p['x']-p['w']/2,p['y']-p['h']/2,p['w'],p['h'],navy if k==2 else '#AEC7D0',navy if k==2 else '#AEC7D0',.001)
  for n,x,y,w,h in plated:
   if k<2 and h==.25:continue
   dot(x,y,w/2,navy if k>=2 else grey);dot(x,y,h/2,white)
  for x,y,d in holes:dot(x,y,d/2+.09,navy);dot(x,y,d/2,white)
  if k==0:
   for r,p in parts.items():
    a,c,u,v=boxes[r]
    if r=='J1':
     for pp in pads[:50]:tx(pp['x'],pp['y']-.205,str(pp['pin']),.56,navy,'B','center',.93)
     tx(38,34,'J1    /    SKB   •   SOLDER SIDE',1.15,teal,'B','center')
     continue
    b.saveState();b.translate((a+u)/2,(v+c)/2)
    if v-c>u-a and r[0] in 'RC':b.rotate(90);u,a=v,c
    fs=min(1.28,(u-a-.08)/pdfmetrics.stringWidth(r,'B',1))
    if r[0]=='J':b.translate(0,2.05 if r!='J2' else 3.45)
    if r=='PS1':b.translate(0,1.8)
    if r=='U1':b.translate(0,-.1)
    tx(0,-fs*.35,r,fs,navy,'B','center')
    b.restoreState()
    if r[0] not in 'RC':
     q=next(o for o in pads if o['ref']==r and o['pin']==1)
     dot(q['x'],q['y'],.21,gold)
  if side:
   b.scale(-1,1);b.translate(-118,0)
   for pp in pads[:50]:tx(118-pp['x'],pp['y']-.205,str(pp['pin']),.56,navy,'B','center',.93)
   tx(80,33.2,'J1     /     DD50 PLUG     •     WIDE EDGE',1.35,teal,'B','center')
   tx(80,15,'61.10   /   SCREW CENTRES',1.3,navy,'B','center')
   tx(80,41,'METER FACE',1.8,navy,'B','center')
  b.restoreState()
  notes=[['Fit all SMT parts on this side. Brown dots locate pin 1. J1 mounts from the opposite side.','J3 left to right     3V3   •   SWCLK   •   GND   •   SWDIO   •   RUN   •   GND','J4 shorts BOOT to ground. Leave open during normal operation.'],
  ['No SMT components on this face. Install J1 after reflow. Verify the wide edge before soldering.','Only two 3.4 mm unplated holes. Use screws through the PCB and plug flange into SKB.','Confirm thread and usable screw depth on the instrument. Keep USB tails clear of the chassis.'],
  ['Top copper   /   7075-L1.GTL','Minimum signal width 0.15. QFN pitch 0.40. Plated vias 0.50 land with 0.25 drill.','Both USB data tracks stay on L1 with a continuous L2 reference beneath the pair.'],
  ['Ground   /   7075-L2.G1','Left    GND_ISO, returned only to SKB 37.      Right    GND_USB, including both shield tabs.','The 3.2 mm plane gap runs between x = 77.4 and x = 80.6.'],
  ['Power   /   7075-L3.G2','Left    V5_ISO, regulated output of PS1.      Right    V3V3, supplied by U2.','V1V1 is routed on the outer layers. Do not bridge the isolation gap with copper.'],
  ['Bottom copper   /   7075-L4.GBL','Shown in fabrication coordinates. Compare with sheet 02 for the mirrored connector view.','Vias are tented. The two large circular keepouts are the jackscrew locations.']][k]
  for j,t in enumerate(notes):tx(91,190-j*29,t,12,navy if not j else grey,'B' if not j else 'S')
  line(91,92,91+30*mm,92,teal,2);tx(91+34*mm,88,'10 mm on board',10,teal)
  b.showPage()
 page('Fit template   /   1:1','Cut to the outer outline and check the jack hardware, cable and tail clearances. The USB face points outwards.','07   OF   07','FABRICATION')
 b.saveState();b.translate(90,425);b.scale(mm,mm)
 boxat(0,0,118,52,navy,None,.18)
 for r in ['J1','J2','PS1']:
  a,c,u,v=boxes[r];boxat(a,c,u-a,v-c,teal,None,.15);tx((a+u)/2,v-2.6,r,2,teal,'B','center')
 for p in pads:
  if p['d']:dot(p['x'],p['y'],p['d']/2,navy)
 for x,y,d in holes:dot(x,y,d/2,navy);dot(x,y,d/2-.2,white)
 b.restoreState()
 line(90,385,90+100*mm,385,teal,1.8);tx(90,360,'100 mm reference   /   Check this length after printing.',10,teal,'B')
 for i,t in enumerate(['Board size     118.00 × 52.00','DD50 centre     (38.00, 28.00)','Jack holes     (7.45, 28.00)   /   (68.55, 28.00)','USB shell anchors     (99.30, 35.98)   /   (99.30, 48.02)','Fabrication origin     lower left of USB face']):
  tx(538,550-32*i,t,13,navy,'B' if not i else 'S')
 b.showPage();b.save()
seen=set()
def tagnet(x,y,n,sign,sz=10):
 if not n:
  line(x-3,y-3,x+3,y+3,grey);line(x-3,y+3,x+3,y-3,grey);return
 dot(x,y,1.55,teal)
 tx(x+sign*5,y-3.4,n,sz,gold if n in ['V5_ISO','V3V3','V1V1','VBUS','VIN_SW'] else teal,'M','right' if sign<0 else 'left')
def ic(r,x,y,w=172,pitch=17,split=None,nums=None,title=None):
 p=parts[r];seen.add(r)
 if nums is None:nums=[o['pin'] for o in pads if o['ref']==r]
 if split==None:split=(len(nums)+1)//2
 l,rhs=nums[:split],nums[split:][::-1]
 h=pitch*max(len(l),len(rhs))+12
 boxat(x-w/2,y-h,w,h,navy,pale,1)
 tx(x,y+9,title or r+'   /   '+p['value'],12,navy,'B','center',w+95)
 for sign,nn in [(-1,l),(1,rhs)]:
  a=x+sign*w/2
  for j,num in enumerate(nn):
   t=y-6-pitch*(j+.5);n=p['nets'][num-1];s=(p['labels']+['']*62)[num-1] or ('P'+str(num))
   tx(a-sign*6,t-3.25,s,9,navy,'M','left' if sign<0 else 'right',w*.46)
   tx(a+sign*11,t+2.5,str(num),7.5,grey,'S','center')
   line(a,t,a+sign*27,t,teal)
   tagnet(a+sign*27,t,n,sign)
def passive(r,x,y):
 p=parts[r];seen.add(r)
 for i,d in enumerate([-1,1]):
  line(x+d*36,y,x+d*(14 if r[0]=='R' else 3),y,teal)
  tagnet(x+d*36,y,p['nets'][i],d)
 v=p['value']
 if r[0]=='R':
  boxat(x-14,y-4,28,8,navy,white,1.15)
  v={'10000':'10k','1000':'1k'}.get(v,v)+' Ω'
 else:
  for d in [-3,3]:line(x+d,y-8,x+d,y+8,navy,1.6)
 tx(x,y+11,r+'   '+v,9.4,navy,'B','center')
def note(x,y,title,lines):
 tx(x,y,title,11,teal,'B')
 for j,t in enumerate(lines):tx(x,y-18*(j+1),t,10,grey)
def section(x,y,s):tx(x,y,s,10,teal,'B')
def sch():
 start('schematic')
 page('USB host connection and controller','U1 contains 2 MB of flash. The USB pair is terminated in series at U1. Supply generation and bypassing are on sheet 02.','01   OF   05')
 ic('U1',253,667,194,17.4,30)
 ic('J2',633,666,140,21)
 ic('J3',992,666,126,21)
 passive('R1',634,543);passive('R2',634,499)
 ic('J4',992,532,100,18)
 passive('R4',992,451);passive('R5',992,405)
 for i in range(2):ic('D'+str(i+1),633,437-i*84,118,18)
 ic('Y1',632,250,112,21)
 passive('R3',633,143)
 passive('C14',992,227);passive('C15',992,180)
 note(855,338,'ROM USB boot',['Bridge J4 and pulse RUN low using J3 pins 5–6.','Open J4 before the next normal reset.','J3 pin 1 is the target reference voltage.'])
 note(854,133,'Clock network',['ABM8-272-T3, 10 pF load. Ground both case pads.','R3 limits the crystal drive from XOUT.'])
 tx(49,86,'NC crosses indicate unused pins, including the internal flash bus and the disabled regulator switch node.',9.5,grey)
 b.showPage()
 page('Power distribution','U4 gates the isolated load after USB configuration. PS1 transfers power across the gap. Neither ground connects to the other.','02   OF   05')
 ic('U2',215,650,136,20);ic('U3',583,650,136,20);ic('U4',969,650,136,20)
 for j,(x,rr) in enumerate([(215,[16,17]),(583,[18,19]),(969,[20,21])]):
  for i,n in enumerate(rr):passive('C'+str(n),x,533-i*41)
 passive('R6',969,445)
 note(44,441,'External core supply',['VREG_FB and VREG_PGND return to GND_USB. Leave LX open.','VREG_VIN and VREG_AVDD stay powered from 3.3 V. Set HIZ in firmware.'])
 ic('PS1',962,362,164,22,2,title='PS1   /   TMR 1-0511')
 passive('C22',962,256)
 section(44,359,'U1    /    LOCAL BYPASSING')
 for i in range(13):passive('C'+str(i+1),175+(i//7)*342,322-i%7*37)
 note(811,184,'Isolated domain',['PS1 pin 1 belongs to USB ground.','PS1 pin 6 connects to J1 pin 37.','Place the bypasses on the receiver side of each','optocoupler as shown on the following sheet.'])
 b.showPage()
 page('Optical links','Signal flow runs from left to right in each row. The first two channels return to the MCU. The other five drive meter-side logic.','03   OF   05')
 for i,t in enumerate(['Readback','PRINT pulse','Parallel load','Shift clock','Command data','Output latch','Driver enable']):
  y=645-i*85
  tx(42,y+2,t,11,navy,'B');tx(42,y-15,'TO USB' if i<2 else 'TO METER',9,grey,'B')
  passive('R'+str(7+i),291,y-4)
  ic('OK'+str(i+1),597,y+25,126,16,2)
  passive('C'+str(23+i),914,y-4)
  line(39,y-43,402,y-43,'#CFDDE3',.65)
 tx(40,67,'OK1–OK7 invert. U12 also inverts the return signals. R14 damps the clock on the meter side. Sheet 05 shows the enable pulls.',10,teal,'B')
 b.showPage()
 page('SKB and parallel capture','J1 uses the contact numbers on the male plug. Each 74HCT165 loads D0 through D7 while PL_N is low and shifts on rising CP.','04   OF   05')
 ic('J1',198,665,114,20.3,25,title='J1   /   SKB   •   DD50')
 for i in range(5):
  x=580+(i%2)*380;y=665-(i//2)*212
  ic('U'+str(i+5),x,y,117,15.5)
  passive('C'+str(30+i),x,y-164)
 note(809,231,'Serial order   /   40 bits',['Sample U9 Q7 before clocking. The first four bits','are grounded. The next 36 correspond to SKB','pins 36 down to 1, ending at the most significant digit.','','PRINT_P also reaches U12 for asynchronous capture.','Use the Nexperia 15 V tolerant input version.'])
 b.showPage()
 page('Command and trigger drivers','U10 takes DIN first. U11 receives the older byte. A stored one sinks the corresponding drain when OE_N is low.','05   OF   05')
 for i in range(2):
  x=215+i*375
  ic('U'+str(i+10),x,657,131,19)
  passive('C'+str(35+i),x,458)
 ic('U12',970,657,138,20)
 passive('C37',970,458)
 passive("R17",210,393)
 note(50,322,'Meter-side pull-ups',['Diagram 9.2 shows internal 4.7 kΩ pull-ups on the command lines.', 'D1 of U10 emulates the contact closure. The meter biases this input.', 'R17 holds the U12 pulse input high while U10 D2 is released.'])
 note(420,388,'Shift order   /   most significant bit first',['15–13    Reserved, shift zero','12–10    Range 4, 2, 1','09          Sink to select autorange','08–06    Integration 1, 2, 4','05–04    Function 43, 42','03          Ratio','02          Positive pulse','01          Contact closure','00          Lockout'])
 for i,n in enumerate([14,15,16,18]):passive('R'+str(n),970,395-i*45)
 note(810,190,'Trigger paths',['CONTACT_N closes to SKB 37 via U10 D1.','U10 D2 pulls TRIG_N low for a positive SAMPLE.','U12 buffers PRINT_P and serial Q4 for the return LEDs.','R16 is on the USB side. R15 is on the meter side.'])
 tx(38,81,'Shift U11 D7 first and U10 D0 last. Load a safe command before asserting DRIVE. Pulse only one of the two SAMPLE paths.',10,teal,'B')
 b.showPage()
 assert seen==set(parts),set(parts)-seen
 b.save()
if __name__=='__main__':pcb();sch()
