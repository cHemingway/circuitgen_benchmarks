from fab import *
rows=[]
for ref,v in parts.items():
 if ref[0]=='J' or ref=='PS1':continue
 a,c,u,d=boxes[ref]
 p=next(p for p in pads if p['ref']==ref and p['pin']==1)
 rot=v['rot']
 if ref.startswith('OK') and int(ref[2:])>2:rot=180
 if ref=='D1':rot=180
 rows.append((ref,round((a+u)/2,5),round((c+d)/2,5),rot%360,'top',p['x'],p['y']))
csvout('smt-placement.csv','ref x_mm y_mm ccw_deg side pin1_x_mm pin1_y_mm',rows)
