"""Step 4: writes everything in /app/output from the finished board and schematic."""
import os,sys,csv,json,shutil,subprocess,zipfile,tempfile,glob
import pcbnew as pn
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.dirname(HERE); OUT=os.path.join(os.path.dirname(D),'output'); N='solartron_7075_interface'
B=f'{D}/{N}.kicad_pcb'; run=lambda *a:subprocess.run(a,check=True,stdout=subprocess.DEVNULL)
os.makedirs(OUT,exist_ok=True); tmp=tempfile.mkdtemp()
run('kicad-cli','sch','export','pdf','-o',f'{OUT}/schematic.pdf',f'{D}/{N}.kicad_sch')
# ---- gerbers + drill, all with the board's lower left corner as origin
run('kicad-cli','pcb','export','gerbers','--use-drill-file-origin','--subtract-soldermask','-l','F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.SilkS,B.SilkS,Edge.Cuts','-o',tmp+'/',B)
run('kicad-cli','pcb','export','drill','--drill-origin','plot','--excellon-units','mm','--excellon-separate-th','--generate-map','--map-format','gerberx2','-o',tmp+'/',B)
with zipfile.ZipFile(f'{OUT}/gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob(tmp+'/*')): z.write(f,os.path.basename(f))
# ---- prints
pages=[('1  Top copper','F.Cu',0),('2  Inner layer 1: ground planes (GNDISO above the barrier, GND below)','In1.Cu',0),('3  Inner layer 2: supply planes (+5V_ISO above, +3V3 below)','In2.Cu',0),('4  Bottom copper, seen through the board from the top','B.Cu',0),
 ('5  Component positions, top side','F.Mask,F.SilkS,F.Courtyard',0),('6  Component positions, bottom side, seen from the meter (mirrored)','B.Mask,B.SilkS,B.Fab',1),('7  Component bodies, top side','F.Fab',0)]
from reportlab.pdfgen import canvas; from pypdf import PdfReader,PdfWriter
wr=PdfWriter()
for i,(t,l,m) in enumerate(pages):
    f=f'{tmp}/p{i}.pdf'; run('kicad-cli','pcb','export','pdf','--mode-single','--exclude-value','--scale','2.5',*(['--mirror'] if m else []),*(['--black-and-white'] if i>3 else []),'-l',l+',Edge.Cuts','-o',f,B)
    pg=PdfReader(f).pages[0]; w,h=float(pg.mediabox.width),float(pg.mediabox.height); c=canvas.Canvas(f'{tmp}/c.pdf',pagesize=(w,h)); c.setFont('Helvetica-Bold',13); c.drawString(28,h-26,t)
    c.setFont('Helvetica',9); c.drawRightString(w-28,h-26,'Solartron 7075 isolated USB interface  rev A   98 x 67 mm, drawn 2.5 : 1'); c.save(); wr.add_page(pg).merge_page(PdfReader(f'{tmp}/c.pdf').pages[0])
wr.write(f'{OUT}/pcb.pdf')
os.makedirs(D+'/assembly',exist_ok=True)
run('kicad-cli','pcb','export','pos','--format','csv','--units','mm','--use-drill-file-origin','-o',D+'/assembly/positions.csv',B)
# ---- tables
b=pn.LoadBoard(B); o=b.GetDesignSettings().GetAuxOrigin(); mm=pn.ToMM; key=lambda r:(r.rstrip('0123456789'),int(''.join(c for c in r if c.isdigit()) or 0))
parts=json.load(open(HERE+'/parts.json')); fps={f.GetReference():f for f in b.GetFootprints()}
P=parts if isinstance(parts,dict) else {p['ref']:p for p in parts}
assert set(P)==set(fps),set(P)^set(fps)
with open(f'{OUT}/bom.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow('ref,value,mpn,lcsc,footprint'.split(','))
    for r in sorted(P,key=key): w.writerow([r,P[r]['value'],P[r]['mpn'],P[r]['lcsc'],fps[r].GetFPIDAsString()])
n=0
with open(f'{OUT}/netlist.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow('ref,pin,net,x_mm,y_mm,side'.split(','))
    for r in sorted(fps,key=key):
        for p in fps[r].Pads():
            if not p.GetNumber() or not p.GetNetname() or p.GetNetname().startswith('unconnected-'): continue   # unused pins are on no net
            q=p.GetPosition(); side='through' if p.GetAttribute()==pn.PAD_ATTRIB_PTH else ('top' if p.IsOnLayer(pn.F_Cu) else 'bottom')
            w.writerow([r,p.GetNumber(),p.GetNetname(),'%.4f'%mm(q.x-o.x),'%.4f'%mm(o.y-q.y),side]); n+=1
sd=lambda r:'bottom' if fps[r].IsFlipped() else 'top'
json.dump({'mcu':'U1','dsub':'J3','usb':'J1','dsub_side':sd('J3'),'usb_side':sd('J1'),'isolators':['U4','U5','U6','U7','U8','U9','U10'],
 'tools':['KiCad '+pn.Version(),'Python '+sys.version.split()[0]+' (schematic and layout scripts)','numba/numpy grid router (scripts/router.py)']},open(f'{OUT}/design.json','w'),indent=2)
print('pads',n,'parts',len(P)); shutil.rmtree(tmp)
