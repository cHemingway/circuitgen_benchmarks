"""Reads back the exported files: every netlist pad must sit on its own net in the Gerber copper (X2 net attributes) and through pads on a drill hit."""
import csv,json,re,zipfile,os,sys,collections
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','output'); z=zipfile.ZipFile(O+'/gerbers.zip'); rd=lambda e:z.read(next(n for n in z.namelist() if n.endswith(e))).decode()
def flashes(t):
    r=[]; net=pin=None
    for l in t.splitlines():
        if l.startswith('%TO.N,'): net=l[6:-2].split(',')[0]
        elif l.startswith('%TO.P,'): pin=tuple(l[6:-2].split(',')[:2])
        elif l.startswith('%TD'): 
            if l in('%TD*%','%TD.N*%'): net=None
            if l in('%TD*%','%TD.P*%'): pin=None
        m=re.match(r'X(-?\d+)Y(-?\d+)D03\*',l)
        if m and pin: r.append((int(m[1])/1e6,int(m[2])/1e6,net,pin))
    return r
F={'top':flashes(rd('F_Cu.gtl')),'bottom':flashes(rd('B_Cu.gbl'))}
R=list(csv.DictReader(open(O+'/netlist.csv'))); bad=0; esc=lambda s:re.sub('\\\\u([0-9A-Fa-f]{4})',lambda m:chr(int(m[1],16)),s)
drl=[(float(a),float(b)) for a,b in re.findall(r'X(-?[\d.]+)Y(-?[\d.]+)',rd('-PTH.drl'))]
for r in R:
    x,y=float(r['x_mm']),float(r['y_mm'])
    for s in(('top','bottom') if r['side']=='through' else (r['side'],)):
        h=[f for f in F[s] if f[3]==(r['ref'],r['pin']) and abs(f[0]-x)<.002 and abs(f[1]-y)<.002]
        if not h or esc(h[0][2])!=r['net']: bad+=1; print('MISMATCH',r,h[:1])
    if r['side']=='through' and not any(abs(a-x)<.01 and abs(b-y)<.01 for a,b in drl): bad+=1; print('no hole',r)
d=json.load(open(O+'/design.json')); J=[r for r in R if r['ref']==d['dsub'] and r['pin'].isdigit()]
print(len(R),'pads checked, mismatches',bad,'| D-sub pins',len(J),sorted(int(r['pin']) for r in J)==list(range(1,51)))
iso={r['ref'] for r in R if r['net']in('GNDISO','+5V_ISO')}; usb={r['ref'] for r in R if r['net'] in('GND','+3V3','+5V')}
print('parts touching both supplies:',sorted(iso&usb),'listed:',sorted(d['isolators']))
B=list(csv.DictReader(open(O+'/bom.csv'))); print('bom rows',len(B),'refs equal to netlist',{b['ref'] for b in B}=={r['ref'] for r in R},'blank cells',[b['ref'] for b in B if not all(b.values())]); print('distinct LCSC parts',len({b['lcsc'] for b in B}))
