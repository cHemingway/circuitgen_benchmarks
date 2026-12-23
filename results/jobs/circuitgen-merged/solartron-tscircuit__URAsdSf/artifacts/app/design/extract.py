import json,math,collections
parts={p['name']:p for p in json.load(open('parts.json'))}
src=json.load(open('source.json'))
byid={i[i['type']+'_id']:i for i in src if i['type']+'_id' in i}
netmap={i['subcircuit_connectivity_map_key']:i['name'] for i in src if i['type']=='source_net'}
pads=[]
for p in src:
 if p['type'] not in ('pcb_smtpad','pcb_plated_hole'):continue
 port=byid[byid[p['pcb_port_id']]['source_port_id']]
 ref=byid[port['source_component_id']]['name'];pin=port['pin_number'];net=netmap.get(port.get('subcircuit_connectivity_map_key'),'')
 assert (parts[ref]['nets'][pin-1] or '')==net,(ref,pin,net)
 d=p.get('hole_diameter',0);w=p['outer_diameter'] if d else p['width'];h=w if d else p['height']
 pads.append(dict(ref=ref,pin=pin,net=net,x=round(p['x']+59,5),y=round(p['y']+26,5),w=w,h=h,d=d))
holes=[(7.45,28,3.4),(68.55,28,3.4)]
# fixed USB route with short clamp branches
fixed={
'USB_DP': [[(101.4,26.44),(101.4,27.25),(99.9,28.75),(99.9,29.09)]],
'USB_DM': [[(101.8,26.44),(101.8,27.55),(100.9,28.45),(100.9,29.09)]],
'DP':[[(99.9,30.11),(99.9,30.55),(100.15,30.8),(100.15,32.9),(101.45,34.2),(101.45,38.3),(100,39.75),(100,42.06),(98.81,43.25)],[(100.15,32),(99,32)]],
'DM':[[(100.9,30.11),(100.9,30.55),(100.65,30.8),(100.65,32.7),(101.95,34),(101.95,38.5),(100.8,39.65),(100.8,42.04),(102.01,43.25)],[(100.65,32),(101.8,32)]]}
if __name__=='__main__':
 f=open('layout.txt','w')
 for p in pads:
  if p['ref'] in ['J2','D1','R1','U1','J1','U4','C1'] and (p['pin']<7 or p['ref']=='U1' and p['pin']>44):print(p)
  print(p['net'] or '_',p['x'],p['y'],p['w'],p['h'],int(bool(p['d'])),file=f)
 for x,y,d in holes:print('_',x,y,6.6,6.6,1,file=f)
 for n,lines in fixed.items():
  for l in lines:
   for (x,y),(u,v) in zip(l,l[1:]):
    t=int(math.hypot(x-u,y-v)*25)+1
    for j in range(t+1):print('_',x+(u-x)*j/t,y+(v-y)*j/t,.24,.24,0,file=f)
 print(len(pads),[n for n,c in collections.Counter(p['net'] for p in pads).items() if c==1])
