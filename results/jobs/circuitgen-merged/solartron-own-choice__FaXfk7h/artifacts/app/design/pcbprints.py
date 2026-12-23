from prints import *
import prints as art,pcbnew as k,fitz
b=k.LoadBoard('SKB.kicad_pcb')
start('/tmp/frames.pdf')
F={f.GetReference():f for f in b.GetFootprints()}
unit=72/25.4
def mapview(x0,y0,scale,back=False,full=False):
 s=unit*scale
 def x(i):return x0+s*(134-i if back else i)
 def y(i):return y0+s*i
 def region(u,v,w,h,fg=white,st=ink):
  box(x(u)-s*w/2,y(v)-s*h/2,w*s,h*s,fg,st,.55)
 region(67,24,134,48,'#F7FAFB')
 for ref,f in F.items():
  d=parts[ref];u=d['x'];v=d['y'];a=f.GetOrientationDegrees()
  if ref=='J1':
   if back or full:region(37,24,66.93,15.37,'#E3F2F0',teal)
  elif ref=='J2':
   if not back or full:region(u-1.25,v+2.75,14,13,white,teal)
  elif ref=='PS1':
   if not back or full:region(78.73,43.39,17,7.62,white,teal)
  elif ref[0]=='U' and not back:
   j=int(ref[1:]);w,h=(7,7) if j==1 else (1.6,2.9) if j in [2,3] else (1.25,2) if j==4 else (4.4,5) if j<=12 else (4.4,3.6)
   region(u,v,w,h,white,teal)
  elif ref[0]=='Y' and not back:region(u,v,3.2,2.5,white,teal)
  elif ref[0]=='D' and not back:region(u,v,2.9,1.6,white,teal)
  elif ref[0] in 'RC' and not back:region(u,v,*((1.07,2.15) if abs(a)==90 else (2.15,1.07)),pale,gray)
  for p in f.Pads():
   if not p.GetNumber() and not p.GetDrillSize().x:continue
   pc=p.GetPosition();xx=pc.x/1e6;yy=pc.y/1e6
   drill=p.GetDrillSize().x/1e6;bb=p.GetBoundingBox();w,h=bb.GetWidth()/1e6,bb.GetHeight()/1e6
   if drill:
    circ(x(xx),y(yy),s*w/2,'#C7D7DE',gray);circ(x(xx),y(yy),s*drill/2)
    if back and not full and ref=='J1' and p.GetNumber():txt(x(xx),y(yy),p.GetNumber(),5.4,ink,1,'m')
   elif not back:
    if ref.startswith('TP'):circ(x(xx),y(yy),s*.75,white,teal)
    else:region(xx,yy,w,h,'#CDDCE1' if p.GetNumber()!='1' or ref[0] in 'RC' else gold,white)
  if full:continue
  if not back and ref!='J1':
   if ref.startswith('TP'):txt(x(u),y(v+1.65),ref,7,ink,1,'m')
   elif ref[0] in 'RC':txt(x(u),y(v),ref,6.35,ink,1,'m',90 if abs(a)==90 else 0)
   elif ref=='J2':txt(x(109.35),y(13.5),'J2    USB B',10,teal,1,'m')
   elif ref=='PS1':txt(x(78.7),y(41.5),'PS1    /    TMR 1-0511',9,teal,1,'m')
   else:txt(x(u),y(v),ref,7.6 if ref in ['U2','U3','U4','D1'] else 10,ink,1,'m',90 if ref in ['U2','U3','U4'] else 0)
 if full:
  txt(x(37),y(12),'J1',7,ink,1,'m');txt(x(109.3),y(18.3),'J2',7,ink,1,'m')
 else:
  for i,j,n in [(59.08,18.7,'1'),(14.92,18.7,'17'),(59.08,29.4,'34'),(14.92,29.4,'50')]:txt(x(i),y(j),n,9,teal,1,'m')
  txt(x(37),y(13.9),'J1    /    SKB    '+('MATING FACE' if back else 'SOLDER SIDE'),10,teal,1,'m')
  if back:
   txt(x(104),y(24),'INSTRUMENT SIDE',14,gray,1,'m')
   txt(x(104),y(27),'Only J1 mounts on this face.',10,gray,0,'m')
   for i in [6.445,67.555]:ln(x(i),y(26.7),x(i),y(37),gray)
   ln(x(6.445),y(36.5),x(67.555),y(36.5));txt(x(37),y(38.4),'61.11    /    2 x 3.10 NPTH',11,ink,1,'m')
for i,(title,sub) in enumerate([('Top assembly','USB side    /    2.90 x    /    Pin 1 on active SMD parts is copper brown.'),('Bottom assembly','Instrument side    /    mirrored    /    2.90 x    /    J1 viewed from its mating face.'),('L1     Top copper','F.Cu    /    signal, USB and local power'),('L2     Return planes','In1.Cu    /    ISO_GND and GND'),('L3     Supply planes','In2.Cu    /    ISO_5V and 3V3'),('L4     Bottom copper','B.Cu    /    signals and power')]):
 head(i+1,title,sub,6,'LAYOUT')
 if i<2:
  mapview((W-134*2.9*unit)/2,108,2.9,i==1)
  bar(32,547,539,'FIT TEMPLATE     /     1:1 at actual size on A3')
  mapview(65,600,1,i==1,True)
  ln(65,763,65+100*unit,763)
  for j in range(11):ln(65+j*10*unit,758,65+j*10*unit,768)
  txt(65+50*unit,782,'100 mm',9,ink,1,'m')
  bar(596,547,562,'ASSEMBLY NOTES' if i==0 else 'MECHANICAL CHECK')
  notes=['Fit surface-mount components first. The two connectors mount on opposite faces.','Install J2 and PS1 on top. Face the pin 1 mark on PS1 toward the USB domain.','Solder J1 last. Retain access to both screw holes from the top.','TP1 to TP8 run left to right. BOOT, GND, RUN, GND, SWCLK, SWDIO, GND, 3V3.','The unlabeled circles at J1 ends are clearance holes for the mounting screws.'] if not i else ['J1 is a standard-density DD-50 male with straight PCB tails and open ears.','Keep the wide edge and the pin 1 corner aligned with SKB. Check keying before soldering.','The plug centre is 37 mm from the short edge and midway between long edges.','Verify clearance for the USB end, rear controls, feet and screw heads on the actual unit.','Use insulated clearance around the protruding USB and converter tails.']
  for j,v in enumerate(notes):note(604,592+34*j,v)
 else:
  bar(32,118,1126,'TOP VIEW     /     ALL COPPER LAYERS IN REGISTRATION     /     2.90 x')
  txt(40,668,'METER      /      SKB',11,teal,1)
  txt(694,668,'ISOLATION',10,teal,1,'m');txt(1148,668,'HOST      /      USB',11,teal,1,'r')
  note(40,736,'Drill centres and board outline shown for reference. The Gerber and Excellon files define the manufacturing geometry.')
 art.c.showPage()
art.c.save()
doc=fitz.open('/tmp/frames.pdf')
for i,n in enumerate(['F.Cu','In1.Cu','In2.Cu','B.Cu']):
 src=fitz.open('/tmp/'+n+'.pdf')
 w=134*unit*2.9;h=48*unit*2.9
 doc[2+i].show_pdf_page(fitz.Rect((W-w)/2,202,(W+w)/2,202+h),src,0,clip=fitz.Rect(0,0,134*unit,48*unit))
doc.save('../output/pcb.pdf',garbage=4,deflate=True)
