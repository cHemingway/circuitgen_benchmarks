import React from 'react'
import {Circuit} from 'tscircuit'
import fs from 'node:fs'

const W=118,H=52, parts:any[]=[], el:any[]=[]
const G='GND_USB',I='GND_ISO',V='V3V3',F='V5_ISO',D='V1V1',B='VBUS'
const range=(n:number)=>Array.from({length:n},(_,i)=>i)
function add(name,value,mpn,lcsc,footprint,x,y,pads,nets,labels='',rot=0,layer='top'){
 const passive=typeof pads==='string', conn={},pinLabels={}
 const keys=passive?[1,2]:pads.map(p=>p[0])
 keys.forEach(i=>{if(nets[i-1])conn['pin'+i]='net.'+nets[i-1];pinLabels['pin'+i]=(labels.split(' ')[i-1]||'P')+'_'+i})
 const props={key:name,name,pcbX:x-W/2,pcbY:y-H/2,connections:conn,layer,manufacturerPartNumber:mpn,schX:parts.length%10*15,schY:Math.floor(parts.length/10)*16}
 parts.push({name,value,mpn,lcsc,footprint,x,y,rot,layer,labels:labels.split(' '),nets})
 if(passive){
 const p={...props,footprint:pads,pcbRotation:rot}
 el.push(name.startsWith('R')?<resistor {...p} resistance={parseFloat(value)}/>:<capacitor {...p} capacitance={value}/>)
 }else{
 const fp=<footprint>{pads.map(([i,a,b,w,h,d])=>d?
 <platedhole key={i} shape="circle" portHints={['pin'+i]} pcbX={a} pcbY={b} outerDiameter={w} holeDiameter={d}/>:
 <smtpad key={i} shape="rect" portHints={['pin'+i]} pcbX={a} pcbY={b} width={w} height={h}/>)}</footprint>
 el.push(<chip {...props} pinLabels={pinLabels} footprint={fp}/>)
 }
}
let rn=0,cn=0
const resistors={27:['0402','C25100'],1000:['0603','C21190'],10000:['0603','C25804'],470:['0603','C23179'],910:['0603','C23264'],47:['0603','C23182']}
function r(x,y,v,p,n,rot=0){
 let [s,l]=resistors[v]
 add('R'+ ++rn,''+v,'0402'===s?'0402WGF270JTCE':'0603WAF'+({1000:'1001',10000:'1002',470:'4700',910:'9100',47:'470J'}[v])+'T5E',l,s,x,y,s,[p,n],'',rot)
}
const caps={'100nF':['0402','CL05B104KO5NNNC','C1525'],'15pF':['0402','0402CG150J500NT','C1548'],'1uF':['0603','CL10A105KB8NNNC','C15849'],'4.7uF':['0603','CL10A475KO8NNNC','C19666']}
function c(x,y,p,n=G,v='100nF',rot=0){
 let [s,m,l]=caps[v]
 add('C'+ ++cn,v,m,l,s,x,y,s,[p,n],'',rot)
}
const skb=['BCD6_1',...range(6).flatMap(i=>[8,4,2,1].map(j=>'BCD'+(5-i)+'_'+j)),...('POS NEG MODE28 MODE29 RANGE4 RANGE2 RANGE1 PRINT_P PRINT_L CHANGE_N OVERLOAD '+I+' LOCK_N CONTACT_N SAMPLE RATIO_N FUNC42 FUNC43 TIME4 TIME2 TIME1 MANUAL SET1 SET2 SET4').split(' ')]
const jp=range(50).map(i=>[i+1,(i<17?8-i:i<33?24.5-i:41-i)*(-2.77),i<17?2.845:i<33?0:-2.845,1.7,0,1.05])
// Bottom connector, positions in board top view
add('J1','SKB plug','L717DD50PU','','DD50 vertical',38,28,jp,skb,'',0,'bottom')
add('J2','USB type B','5787834-1','C592900','USB-B vertical',99.3,42,
 [[1,2.71,-1.25],[2,2.71,1.25],[3,-.49,1.25],[4,-.49,-1.25],[5,0,-6.02],[6,0,6.02]].map(([i,x,y])=>[i,x,y,i<5?1.55:3.5,0,i<5?.95:2.35]),[B,'DM','DP',G,G,G],'VBUS Dminus Dplus GND SH SH')
const q=range(60).map(i=>{let a=3.4375,b=2.8-(i%15)*.4
 return [i+1,...[[-a,b],[-b,-a],[a,-b],[b,a]][Math.floor(i/15)],...(Math.floor(i/15)%2?[.2,.875]:[.875,.2])]})
q.push([61,0,0,3.4,3.4])
let m=Array(61).fill('')
for(let i of [1,11,20,30,38,44,45,46,49,53,54])m[i-1]=V
for(let i of [6,23,39])m[i-1]=D
for(let i of [47,50,61])m[i-1]=G
for(let [i,n] of Object.entries({2:'ISO_ON',3:'READ',4:'IRQ',5:'LOAD',7:'SHIFT',8:'TX',9:'LATCH',10:'DRIVE',21:'XIN',22:'XOUT',24:'SWCLK',25:'SWDIO',26:'RUN',51:'USB_DM',52:'USB_DP',60:'SS'}))m[+i-1]=n
add('U1','RP2354A','RP2354A','C41378174','QFN60 7x7 EP',101,23,q,m,'IOVDD GP0 GP1 GP2 GP3 DVDD GP4 GP5 GP6 GP7 IOVDD GP8 GP9 GP10 GP11 GP12 GP13 GP14 GP15 IOVDD XIN XOUT DVDD SWCLK SWDIO RUN GP16 GP17 GP18 IOVDD GP19 GP20 GP21 GP22 GP23 GP24 GP25 IOVDD DVDD GP26 GP27 GP28 GP29 ADC_AVDD IOVDD VREG_AVDD VREG_PGND LX VREG_VIN FB USB_DM USB_DP USB_OTP QSPI_VDD SD3 SCLK SD0 SD2 SD1 SS GND')
r(99.9,29.6,27,'USB_DP','DP',90)
r(100.9,29.6,27,'USB_DM','DM',90)
for(let i of [0,1]) add('D'+(1+i),'5V TVS','ESDBVD5V0D5','C2961211','SOD523',i?102.6:98.2,32,[[1,i?-.8:.8,0,.8,.75],[2,i?.8:-.8,0,.8,.75]],[i?'DM':'DP',G],'IO GND')
for(let [x,y,p,a] of [[95.7,26,V,180],[95.7,23.8,D,180],[95.7,21.1,V,180],[98,17.8,V,90],[101,17.8,D,90],[104,17.8,V,90],[106.3,22.8,V,0],[106.3,24.3,D,0],[106.3,25.8,V,0],[104.5,28,V,0],[98.1,28,V,180],[96.8,29.6,V,180]] as any)c(x,y,p,G,'100nF',a)
c(103,28.9,V,G,'4.7uF',90)
add('Y1','12MHz','ABM8-272-T3','C20625731','3225-4',99.5,13.4,[[1,-1.1,-.85],[2,1.1,-.85],[3,1.1,.85],[4,-1.1,.85]].map(a=>[...a,1.4,1.2]),['XIN',G,'XTAL',G],'X G X G')
r(99.6,16.15,1000,'XOUT','XTAL')
c(96.4,12.5,'XIN',G,'15pF',180);c(102.6,14.25,'XTAL',G,'15pF')
r(107,18.6,10000,'RUN',V)
r(94.4,28,1000,'BOOT','SS')
add('J3','SWD / reset','68000-106HLF','C598605','1x6 P2.54',106,5,range(6).map(i=>[i+1,(i-2.5)*2.54,0,1.8,0,1.05]),[V,'SWCLK',G,'SWDIO','RUN',G])
add('J4','BOOTSEL','68000-102HLF','C168673','1x2 P2.54',90,31,[[1,-1.27,0,1.8,0,1.05],[2,1.27,0,1.8,0,1.05]],[G,'BOOT'])
function dual(n,x,p,w,h){return range(n).map(i=>[i+1,...(i<n/2?[-x,(n/4-.5-i)*p]:[x,(i-n*.75+.5)*p]),w,h])}
for(let i of [0,1]){
 let a=i?V:B,b=i?D:V,x=111,y=i?24:35
 add('U'+(i+2),i?'1.1V LDO':'3.3V LDO',i?'LTP3311NXT5':'TLV75533PDBVR',i?'C3035443':'C404027','SOT23-5',x,y,dual(6,1.3,.95,1.1,.62).filter(a=>a[0]!=5).map(a=>[Math.min(a[0],5),...a.slice(1)]),[a,G,a,'',b],'IN GND EN NC OUT')
 c(x-(i?2.95:3.4),y+1.8,a,G,'1uF',90);c(x+3.6,y+.5,b,G,'4.7uF',-90)
}
add('U4','Load switch','TPS22919DCKR','C2149796','SC70-6',90.8,43,dual(6,.95,.65,.85,.38),[B,G,'ISO_ON','','','VIN_SW'],'IN GND ON NC QOD OUT')
r(90,40,10000,'ISO_ON',G)
c(88.1,43.6,B,G,'1uF',-90); c(89.5,47,'VIN_SW',G,'4.7uF')
add('PS1','5V to 5V','TMR 1-0511','','SIP6 isolated',79,46.1, [1,2,4,6].map(i=>[i,(3-i)*2.54,0,1.7,0,1]),[G,'VIN_SW','',F,'',I],'VIN- VIN+ NC VO+ NC VO-')
c(68,46,F,I,'4.7uF',90)
// LED drive and isolated controls
for(let i of range(7)){
 let y=36-i*5.3,ret=i<2,k=ret?1:-1
 let a=['RX_LED','IRQ_LED','PL_N','CP_FAST','DIN','RCK','OE_N'][i]
 add('OK'+(i+1),'TLP2361','TLP2361(TPL,E','C107626','SO6-5',79,y,dual(6,3.1,1.27,1.6,.65).filter(p=>p[0]!=2).map(([i,x,y,w,h])=>[i,x*k,y*k,w,h]),ret?['LED'+i,'',I,G,i?'IRQ':'READ',V]:['LED'+i,'',G,I,a,F],'A NC K GND OUT VCC')
 r(79-k*5.8,y+k*1.2,ret?910:470,ret?a:['LOAD','SHIFT','TX','LATCH','DRIVE'][i-2],'LED'+i,ret?0:180)
 c(79+k*5.15,y,ret?V:F,ret?G:I,'100nF',k*90)
}
r(70.8,20.1,47,'CP_FAST','CP')
r(70.8,4.4,10000,'OE_N',F)
r(89,5,10000,'DRIVE',G)
for(let i of range(5)){
 const x=[56,43,30,17,64][i],y=i===4?15:41
 let s=skb.slice(i*8,i*8+8);if(i==4)s=[...s.slice(0,4),I,I,I,I]
 add('U'+(5+i),'74HCT165','74HCT165PW,118','C547409','TSSOP16',x,y,dual(16,2.95,.65,1.45,.36),['PL_N','CP',s[4],s[5],s[6],s[7],'',I,i?'Q'+i:'Q0',i?'Q'+(i-1):I,...s.slice(0,4),I,F],'PL CP D4 D5 D6 D7 Q7n GND Q7 DS D0 D1 D2 D3 CE VCC')
 c(x+2.9,y+3.9,F,I)
}
for(let i of [0,1]){
 let x=i?23:41,y=14
 let s=i?[...skb.slice(45),'','','']:[skb[37],skb[38],'TRIG_N',...skb.slice(40,45)]
 add('U'+(10+i),'TPIC6C595','TPIC6C595PWR','C2877043','TSSOP16',x,y,dual(16,2.95,.65,1.45,.36),[F,i?'CASCADE':'DIN',...s.slice(0,4),F,'OE_N',i?'':'CASCADE','RCK',...s.slice(4),'CP',I],'VCC SER D0 D1 D2 D3 CLRn Gn SOUT RCK D4 D5 D6 D7 SRCK GND')
 c(x-2.9,y+3.9,F,I)
 if(!i)r(47.5,16,10000,"TRIG_N",F,90)
}
add('U12','74AHCT04','74AHCT04PW,118','','TSSOP14',54,14,dual(14,2.95,.65,1.45,.36),['TRIG_N','SAMPLE','PRINT_IN','IRQ_LED','Q4','RX_LED',I,'',I,'',I,'',I,F],'1A 1Y 2A 2Y 3A 3Y GND 4Y 4A 5Y 5A 6Y 6A VCC')
c(57,17.8,F,I)
r(51,19,10000,'PRINT_P','PRINT_IN')
const circuit=new Circuit()
circuit.add(<board width={W} height={H} layers={4} routingDisabled>{el}</board>)
circuit.render()
let soup=circuit.getCircuitJson()
fs.writeFileSync('source.json',JSON.stringify(soup))
fs.writeFileSync('parts.json',JSON.stringify(parts,null,1))
console.log(parts.length,soup.filter(i=>i.type.includes('error')).slice(0,3))
