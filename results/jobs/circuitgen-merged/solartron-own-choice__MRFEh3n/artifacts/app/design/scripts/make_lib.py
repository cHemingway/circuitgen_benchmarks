"""Creates the project symbol + footprint library (parts missing from KiCad's own library).
Dimensions: DD50P364TXLF drawing C-DSUB-0065 rev H, 'BF 180' USB-B drawing, YLPTEC IB_LS-1WR3 data sheet, TI SLIS032A."""
import os
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib')
from pinmap import DSUB
def fx(h=False,j=None,s=1.27): return f'(effects (font (size {s} {s})){" (justify "+j+")" if j else ""}{" (hide yes)" if h else ""})'
def prop(k,v,x=0,y=0,h=False): return f'(property "{k}" "{v}" (at {x} {y} 0) {fx(h)})'
def pin(t,x,y,a,l,name,num,hide=False): return f'(pin {t} line (at {x} {y} {a}) (length {l}){" (hide yes)" if hide else ""} (name "{name}" {fx()}) (number "{num}" {fx()}))'
def rect(a,b,c,d): return f'(rectangle (start {a} {b}) (end {c} {d}) (stroke (width 0.254) (type default)) (fill (type background)))'
def sym(n,ref,fp,desc,ds,body,pins,ry,vy):
    return f'''(symbol "{n}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
{prop("Reference",ref,0,ry)} {prop("Value",n,0,vy)} {prop("Footprint",fp,h=True)} {prop("Datasheet",ds,h=True)} {prop("Description",desc,h=True)}
(symbol "{n}_0_1" {body}) (symbol "{n}_1_1" {chr(10).join(pins)}))'''
S=[]
P=[]
for n in range(1,51):
    t={'i':'output','o':'passive','g':'passive'}[DSUB[n][1]]
    t='passive'
    if n<=25: P.append(pin(t,-22.86,30.48-2.54*(n-1),0,5.08,DSUB[n][2],n))
    else: P.append(pin(t,22.86,30.48-2.54*(n-26),180,5.08,DSUB[n][2],n))
P.append(pin('passive',0,-38.1,90,5.08,'SHELL','MP'))
S.append(sym('DD50P_Solartron_SKB','J','solartron:DSUB-50_Pins_Vertical_DD50P364TXLF','50-way D-sub plug, vertical PCB mount, mates with SKB of the 70754 interface unit','https://datasheet.lcsc.com/datasheet/pdf/17cc60a3bdcea16f0a965cb485b475e9.pdf',rect(-17.78,33.02,17.78,-33.02),P,35.56,-35.56))
P=[pin('power_in',0,15.24,270,2.54,'VCC',2),pin('input',-12.7,10.16,0,2.54,'SER_IN',3),pin('input',-12.7,5.08,0,2.54,'SRCK',13),pin('input',-12.7,2.54,0,2.54,'~{SRCLR}',8),pin('input',-12.7,-2.54,0,2.54,'RCK',12),pin('input',-12.7,-5.08,0,2.54,'~{G}',9),
 pin('power_in',-5.08,-17.78,90,2.54,'GND',10),pin('passive',-5.08,-17.78,90,2.54,'GND',11,True),pin('passive',-5.08,-17.78,90,2.54,'GND',19,True),
 pin('no_connect',-10.16,-10.16,0,2.54,'NC',1,True),pin('no_connect',-10.16,-12.7,0,2.54,'NC',20,True),pin('output',12.7,-12.7,180,2.54,'SER_OUT',18)]
for d,n in enumerate([4,5,6,7,14,15,16,17]): P.append(pin('open_collector',12.7,10.16-2.54*d,180,2.54,f'DRAIN{d}',n))
S.append(sym('TPIC6B595','U','Package_SO:SOIC-20W_7.5x12.8mm_P1.27mm','8-bit shift register with latched open-drain DMOS outputs, SOIC-20W','https://www.ti.com/lit/ds/symlink/tpic6b595.pdf',rect(-10.16,12.7,10.16,-15.24),P,17.78,-20.32))
P=[pin('power_in',-15.24,2.54,0,5.08,'+VIN',1),pin('power_in',-15.24,-2.54,0,5.08,'-VIN',2),pin('power_out',15.24,-2.54,180,5.08,'-VO',4),pin('power_out',15.24,2.54,180,5.08,'+VO',6)]
bar='(polyline (pts (xy 0 5.08) (xy 0 -5.08)) (stroke (width 0.254) (type dash)) (fill (type none)))'
S.append(sym('IB0505LS-1WR3','U','solartron:DCDC_IB0505LS-1WR3_SIP','Isolated regulated 5V to 5V 1W DC-DC converter, SIP','https://datasheet.lcsc.com/datasheet/pdf/a8c7ce833d99de5c98384d2a009c4d93.pdf',rect(-10.16,5.08,10.16,-5.08)+bar,P,7.62,-7.62))
open(f'{B}/solartron.kicad_sym','w').write('(kicad_symbol_lib (version 20241209) (generator "make_lib")\n'+'\n'.join(S)+')\n')

def fp(name,desc,items,ry,vy,attr='through_hole'):
    t=lambda k,v,y,l:f'(property "{k}" "{v}" (at 0 {y} 0) (layer "{l}") (effects (font (size 1 1) (thickness 0.15))))'
    open(f'{B}/solartron.pretty/{name}.kicad_mod','w').write(f'(footprint "{name}" (version 20241229) (generator "make_lib") (layer "F.Cu") (descr "{desc}") {t("Reference","REF**",ry,"F.SilkS")} {t("Value",name,vy,"F.Fab")} (attr {attr})\n'+'\n'.join(items)+')\n')
def pad(n,shape,x,y,sx,sy,d): return f'(pad "{n}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {sx} {sy}) (drill {d}) (layers "*.Cu" "*.Mask"){" (roundrect_rratio 0.15)" if shape=="roundrect" else ""})'
def line(a,b,c,d,l,w=0.12): return f'(fp_line (start {a} {b}) (end {c} {d}) (stroke (width {w}) (type solid)) (layer "{l}"))'
def box(a,b,c,d,l,w=0.12): return [line(a,b,c,b,l,w),line(c,b,c,d,l,w),line(c,d,a,d,l,w),line(a,d,a,b,l,w)]
def poly(p,l,w): return [line(*p[i],*p[(i+1)%len(p)],l,w) for i in range(len(p))]
def text(s,x,y,l,sz=1): return f'(fp_text user "{s}" (at {x} {y} 0) (layer "{l}") (effects (font (size {sz} {sz}) (thickness 0.15))))'
# D-sub: seen from the component side (= mating face of the plug): pin 1 top left, 1-17 / 18-33 / 34-50
I=[]
for n in range(1,51):
    if n<=17: x,y=-22.08+2.76*(n-1),-2.84
    elif n<=33: x,y=-20.70+2.76*(n-18),0
    else: x,y=-22.08+2.76*(n-34),2.84
    I.append(pad(n,'roundrect' if n==1 else 'circle',x,y,1.7,1.7,1.0))
for s in(-1,1): I.append(pad('MP','circle',s*30.555,0,5.6,5.6,3.2))
I+=box(-33.33,-7.5,33.33,7.5,'F.Fab',0.1)+box(-33.45,-7.62,33.45,7.62,'F.SilkS')+box(-34.0,-8.1,34.0,8.1,'F.CrtYd',0.05)
I+=poly([(-26.3,-5.54),(26.3,-5.54),(24.4,5.54),(-24.4,5.54)],'F.Fab',0.1)
I+=poly([(-26.3,-5.9),(26.3,-5.9),(24.2,5.9),(-24.2,5.9)],'F.SilkS',0.12)
I+=[text('1',-24.4,-2.84,'F.SilkS'),text('${REFERENCE}',0,-4.6,'F.Fab')]
fp('DSUB-50_Pins_Vertical_DD50P364TXLF','50-pin D-sub plug, straight PCB tails, Amphenol DD50P364TXLF, drawing C-DSUB-0065; pitch 2.76x2.84mm, jackscrew holes 61.11mm apart',I,-9,9)
# USB-B vertical
I=[pad(1,'roundrect',1.25,-1.6,1.7,1.7,0.95),pad(2,'circle',-1.25,-1.6,1.7,1.7,0.95),pad(3,'circle',-1.25,1.6,1.7,1.7,0.95),pad(4,'circle',1.25,1.6,1.7,1.7,0.95),
 pad('SH','circle',-6.02,0.9,3.3,3.3,2.3),pad('SH','circle',6.02,0.9,3.3,3.3,2.3)]
# body: leg axis is 0.63 below the body centre line, body 12.0 x 11.0
yc=0.9-0.63
I+=box(-6,yc-5.5,6,yc+5.5,'F.Fab',0.1)+[line(-6.12,yc-5.62,6.12,yc-5.62,'F.SilkS'),line(-6.12,yc+5.62,6.12,yc+5.62,'F.SilkS')]
for s in(-1,1): I+=[line(s*6.12,yc-5.62,s*6.12,-1.1,'F.SilkS'),line(s*6.12,2.9,s*6.12,yc+5.62,'F.SilkS')]
I+=box(-7.95,yc-5.9,7.95,yc+5.9,'F.CrtYd',0.05)+[text('${REFERENCE}',0,4.3,'F.Fab')]
fp('USB_B_Vertical_BF180','USB 2.0 type B receptacle, vertical (180 deg), through hole, Shouhan BF 180, LCSC C6081376',I,-6.6,7.2)
# DC-DC, pin 1 at origin, pins along +x; body 19.5 x 6.0, pin row 0.7 mm inside the edge
xs={1:0,2:2.54,4:7.62,6:12.7}
I=[pad(n,'rect' if n==1 else 'oval',x,0,1.4,2.0,1.0) for n,x in xs.items()]
x0=-2.65; x1=x0+20.5   # EasyEDA land pattern for C5369607 (body 19.5 + tolerance), pin 1 is 2.65 mm from the end
I+=box(x0+0.4,-0.9,x1-0.4,5.2,'F.Fab',0.1)+box(x0,-1.3,x1,5.5,'F.SilkS')+box(x0-0.25,-1.55,x1+0.25,5.75,'F.CrtYd',0.05)
I+=[text('${REFERENCE}',6.35,3,'F.Fab')]
fp('DCDC_IB0505LS-1WR3_SIP','YLPTEC IB0505LS-1WR3 isolated DC-DC, SIP-6 (pins 1,2,4,6), 19.5x6.0x10.0mm',I,-2.4,6.8)
# 0402 capacitor with the wide pad gap used on the Raspberry Pi RP2350A minimal board (VREG_LX passes between the pads)
P=[f'(pad "{n}" smd roundrect (at {x} 0) (size 0.47 0.55) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.2))' for n,x in((1,-0.515),(2,0.515))]
fp('C_0402_WideGap','0402 capacitor, 0.56 mm gap between pads',P+box(-0.5,-0.25,0.5,0.25,'F.Fab',0.1)+box(-0.99,-0.45,0.99,0.45,'F.CrtYd',0.05),-1.2,1.2,'smd')
