"""Solartron 7075 / 70754 connector SKB pin map (manual section 9, connection table p. 9.9).
pin: (net, dir, schematic pin name)   dir i = meter output (into this board), o = command, g = 0 V"""
DSUB={}
n=1
for e in range(6,-1,-1):
    for w in ([1] if e==6 else [8,4,2,1]):
        DSUB[n]=(f'BCD_{w}E{e}','i',f'{w}x10^{e}'); n+=1
DSUB.update({
26:('POL_POS','i','POLARITY +'),27:('POL_NEG','i','POLARITY -'),
28:('FUNC_OUT_A','i','FUNCTION OUT A'),29:('FUNC_OUT_B','i','FUNCTION OUT B'),
30:('RANGE_OUT_4','i','RANGE OUT 4'),31:('RANGE_OUT_2','i','RANGE OUT 2'),32:('RANGE_OUT_1','i','RANGE OUT 1'),
33:('PRINT_PULSE','i','PRINT PULSE'),34:('PRINT_LEVEL','i','PRINT LEVEL'),35:('DATA_CAN_CHANGE','i','DATA CAN CHANGE'),36:('OVERLOAD','i','OVERLOAD'),
37:('GNDISO','g','EARTH / LOGIC 0'),
38:('nLOCKOUT','o','~{FRONT PANEL LOCKOUT}'),39:('nSAMPLE','o','~{SAMPLE CONTACT}'),40:('SAMPLE_PULSE','o','SAMPLE PULSE'),
41:('nRATIO','o','~{RATIO CMD}'),42:('FUNC_CMD_A','o','FUNCTION CMD A'),43:('FUNC_CMD_B','o','FUNCTION CMD B'),
44:('INT_CMD_4','o','INTEGRATION CMD 4'),45:('INT_CMD_2','o','INTEGRATION CMD 2'),46:('INT_CMD_1','o','INTEGRATION CMD 1'),
47:('RANGE_HOLD','o','AUTORANGE CMD (0=AUTO)'),48:('RANGE_CMD_1','o','RANGE CMD 1'),49:('RANGE_CMD_2','o','RANGE CMD 2'),50:('RANGE_CMD_4','o','RANGE CMD 4')})

# 74HCT165 inputs. Chain order U13 (first after the TPIC loop-back) ... U17 (drives MISO).
# Assignment follows the physical left-to-right order of the D-sub pins, so tracks do not cross.
# U17 is the right-most chip (next to D-sub pin 1).  Order in each list: D4,D3,D5,D2,D6,D1,D7,D0
_desc=[34,1,18,35,2,19,36,3, 20,4,21,5,22,6,23,7, 24,8,25,9,26,10,27,11, 28,12,29,13,30,14,31,15, 32,16,33,17]
_ord=['D4','D3','D5','D2','D6','D1','D7','D0']
REG165={}
for i,u in enumerate(['U17','U16','U15','U14','U13']):
    g=_desc[8*i:8*i+8]
    REG165[u]={_ord[k]:g[k] for k in range(len(g))}
SPARE165={'U13':{'D6':'+5V_ISO','D1':'GNDISO','D7':'+5V_ISO','D0':'GNDISO'}}   # fixed marker bits
CHAIN165=['U13','U14','U15','U16','U17']
# TPIC6B595 drains -> D-sub pin
TPIC={'U11':{0:38,1:39,2:40,3:41,7:42,6:43,5:44,4:45},'U12':{0:46,1:47,2:48,3:49,7:50}}

def readback():
    """Order in which the 56 bits appear on MISO (first bit first)."""
    out=[]
    for u in reversed(CHAIN165):
        for d in range(7,-1,-1):
            n=REG165[u].get(f'D{d}')
            out.append((u,f'D{d}',n,DSUB[n][0] if n else SPARE165[u][f'D{d}']))
    for u in('U12','U11'):
        for d in range(7,-1,-1):
            n=TPIC[u].get(d); out.append((u,f'DRAIN{d}',n,DSUB[n][0] if n else 'spare'))
    return out
if __name__=='__main__':
    for i,r in enumerate(readback()): print(i,*r)
