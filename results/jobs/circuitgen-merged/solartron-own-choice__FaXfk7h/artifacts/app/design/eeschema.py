from ids import uid
import json,prints
p=prints.parts
N={}
def capture(r,x,y,w,names,split=None,dy=15,idx=None):
 a=names.split();N[r]=(a,split or (len(a)+1)//2,idx or list(range(1,len(a)+1)));prints.done.add(r)
prints.chip=capture;prints.start=lambda fn: setattr(prints,'c',prints.Canvas('/tmp/SKB-pins.pdf',pagesize=(prints.W,prints.H)));prints.schematic()
for i in range(13,20):N['U'+str(i)]=('A K GND OUT VCC'.split(),2,[1,3,4,5,6])
D={};T=[];placed=set()
def xy(x,y):return '%.3f %.3f'%(1.27*x,1.27*y)
def at(x,y,rot=0):return '(at %s %s)'%(xy(x,y),rot)
def fx(size=1.27,h=False,more=''):return '(effects (font (size %s %s)) %s %s)'%(size,size,'hide' if h else '',more)
def prop(i,v,x,y):
 return '(property "%s" "%s" (id %s) %s %s)'%(['Reference','Value','Footprint','Datasheet','MPN','LCSC'][i],v,i,at(x,y),fx(1.27,i>1))
def rect(x,y,u,v):return '(rectangle (start %s) (end %s) (stroke (width 0.254) (type default)) (fill (type background)))'%(xy(x,y),xy(u,v))
def seg(x,y,u,v):return '(polyline (pts (xy %s) (xy %s)) (stroke (width 0.254) (type default)) (fill (type none)))'%(xy(x,y),xy(u,v))
def device(r,x,y):
 assert r not in placed,r
 placed.add(r);d=p[r];ref=''.join(i for i in r if i.isalpha());val=d['value']
 sym=ref if ref in ('R','C','TP') else val.replace(' ','_').replace('/','_')
 lib='SKB:'+sym;nodes=[];shape='';pinstr='';links=''
 if r in N:
  names,split,idx=N[r];height=max(split,len(names)-split)*2+2;width=12 if r=='U1' else 9
  shape=rect(-width,0,width,-height)
  for i,(name,j) in enumerate(zip(names,idx)):
   side=-1 if i<split else 1
   nodes.append((j,name,(width+3)*side,2+2*(i if side==-1 else len(names)-1-i),side))
  top=-2;bot=height+2
 elif ref=='TP':
  shape='(circle (center 0 0) (radius 0.762) (stroke (width 0.254) (type default)) (fill (type none)))'
  nodes=[(1,'~',3,0,1)];top=-2;bot=2
 else:
  nodes=[(1,'~',-5,0,-1),(2,'~',5,0,1)];top=-2;bot=2
  if ref=='R':shape=rect(-2,.8,2,-.8)
  else:shape=''.join(seg(.35*a,1.4,.35*a,-1.4)+seg(.35*a,0,2*a,0) for a in (-1,1))
 for j,nm,xx,yy,side in nodes:
  pinstr+=f'(pin passive line {at(xx,-yy,0 if side==-1 else 180)} (length 3.81) (name "{nm}" {fx(1.15)}) (number "{j}" {fx(1)}))'
  links+=f'(pin "{j}" (uuid {uid(r+"-"+str(j)+"-pin")}))'
  net=d['pins'][str(j)];a=x+xx;m=y+yy
  if net:
   T.append(f'(global_label "{net}" (shape bidirectional) {at(a,m,180 if side==-1 else 0)} {fx(1.1,False,"(justify "+("right" if side==-1 else "left")+")")} (uuid {uid(r+"-label-"+str(j))}))')
  else:T.append(f'(no_connect (at {xy(a,m)}) (uuid {uid(r+"-NC-"+str(j))}))')
 hide='(pin_numbers hide) (pin_names (offset 0) hide)' if ref in ('R','C','TP') else '(pin_names (offset 1.27))'
 bom='no' if ref=='TP' else 'yes'
 D[lib]=f'(symbol "{lib}" {hide} (in_bom {bom}) (on_board yes) {prop(0,ref,0,2)} {prop(1,sym,0,-2)} (symbol "{sym}_0_1" {shape}) (symbol "{sym}_1_1" {pinstr}))'
 props=' '.join(prop(i,v,x,y+(top if not i else bot)) for i,v in enumerate([r,val,d['fp'],'',d['mpn'],d['lcsc']]))
 T.append(f'''(symbol (lib_id "{lib}") {at(x,y)} (unit 1) (in_bom {bom}) (on_board yes) (dnp no) (uuid {uid(r)})
 {props} {links} (instances (project "SKB" (path "/{uid('root')}" (reference "{r}") (unit 1)))))''')
def title(x,y,v):T.append(f'(text "{v}" {at(x,y)} {fx(2.1,False,"(justify left)")} (uuid {uid(v)}))')
title(14,16,'01   /   RP2354A      +      USB')
device('U1',48,29)
for i,r in enumerate('J2 D1 U2 U3 U4 Y1'.split()):device(r,125,29+19*i)
for i,r in enumerate(['R5','R6','R7','R8','R9','R10','R11']+['C'+str(j) for j in [1,2,3,4,36,*range(22,36)]]):device(r,34+45*(i%3),165+11*(i//3))
for i in range(8):device('TP'+str(i+1),24+32*(i%4),276+i//4*12)
title(169,16,'02   /   ISOLATION')
for i in range(7):
 n=str(13+i);y=30+i*34;device('U'+n,216,y)
 rev=i in (0,6)
 device(('C' if rev else 'R')+n,175,y+4);device(('R' if rev else 'C')+n,257,y+4)
device('PS1',216,275);device('C21',175,278);device('C20',257,278)
title(284,16,'03   /   SKB      +      SHIFT REGISTERS')
for i in range(8):
 n=str(i+5);x=312+62*(i%2);y=30+43*(i//2)
 device('U'+n,x,y);device('C'+n,x,y+28)
device('J1',432,30)
for i,n in enumerate([1,2,3,4,12]):device('R'+str(n),432,105+i*14)
title(287,220,'READ     U5 to U9     /     D7 first')
title(287,235,'WRITE     U11 then U10     /     DR7 first')
assert set(p)==placed,set(p)-placed
with open('SKB.kicad_sch','w') as f:
 print(f'''(kicad_sch (version 20230121) (generator eeschema) (uuid {uid('root')}) (paper "A2")
 (title_block (title "Solartron 7075   /   70754 BCD interface") (rev "1"))
 (lib_symbols''',*D.values(),')',*T,'(sheet_instances (path "/" (page "1"))))',sep='\n',file=f)
with open('SKB.kicad_sym','w') as f:
 print('(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)',*[d.replace('(symbol "SKB:', '(symbol "') for d in D.values()],')',sep='\n',file=f)
