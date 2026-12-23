B=pn.B_SilkS
text('SOLARTRON 7075 ISOLATED USB INTERFACE  REV A',49,1.6,1.2)
text('METER SIDE (GNDISO)',3,40.0,1.0,just=-1); text('USB SIDE (GND)',3,46.6,1.0,just=-1)
text('BOOTSEL',8,54.8,1.0); text('RESET',8,64.4,1.0)
for i,s in enumerate(('CLK','GND','DIO')): text(s,24.6,50.2+2.54*i,.9)
text('PIN 1',74.5,3.4,.8)
text('METER SIDE: J3 PLUGS INTO SKB (50-WAY) ON THE 70754 UNIT',49,18,1.2,B)
text('NO COPPER, NO METALWORK ACROSS THIS LINE',49,43.3,1.0,B)
for y in(YB-GAP,YB+GAP):
    s=pn.PCB_SHAPE(b); s.SetShape(pn.SHAPE_T_SEGMENT); s.SetStart(P(.6,y)); s.SetEnd(P(86.5,y)); s.SetLayer(B); s.SetWidth(mm(.15)); b.Add(s); obs[B].append([0,y-.2,86.6,y+.2])
