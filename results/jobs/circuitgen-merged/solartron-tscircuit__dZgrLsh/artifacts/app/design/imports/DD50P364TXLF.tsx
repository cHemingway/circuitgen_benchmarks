import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["pin1"],
  pin2: ["pin2"],
  pin3: ["pin3"],
  pin4: ["pin4"],
  pin5: ["pin5"],
  pin6: ["pin6"],
  pin7: ["pin7"],
  pin8: ["pin8"],
  pin9: ["pin9"],
  pin10: ["pin10"],
  pin11: ["pin11"],
  pin12: ["pin12"],
  pin13: ["pin13"],
  pin14: ["pin14"],
  pin15: ["pin15"],
  pin16: ["pin16"],
  pin17: ["pin17"],
  pin18: ["pin18"],
  pin19: ["pin19"],
  pin20: ["pin20"],
  pin21: ["pin21"],
  pin22: ["pin22"],
  pin23: ["pin23"],
  pin24: ["pin24"],
  pin25: ["pin25"],
  pin26: ["pin26"],
  pin27: ["pin27"],
  pin28: ["pin28"],
  pin29: ["pin29"],
  pin30: ["pin30"],
  pin31: ["pin31"],
  pin32: ["pin32"],
  pin33: ["pin33"],
  pin34: ["pin34"],
  pin35: ["pin35"],
  pin36: ["pin36"],
  pin37: ["pin37"],
  pin38: ["pin38"],
  pin39: ["pin39"],
  pin40: ["pin40"],
  pin41: ["pin41"],
  pin42: ["pin42"],
  pin43: ["pin43"],
  pin44: ["pin44"],
  pin45: ["pin45"],
  pin46: ["pin46"],
  pin47: ["pin47"],
  pin48: ["pin48"],
  pin49: ["pin49"],
  pin50: ["pin50"],
  pin51: ["SHIELD1","S2"],
  pin52: ["SHIELD2","S1"]
} as const

export const DD50P364TXLF = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      supplierPartNumbers={{
  "jlcpcb": [
    "C5402574"
  ]
}}
      manufacturerPartNumber="DD50P364TXLF"
      footprint={<footprint>
        <platedhole  portHints={["pin51"]} pcbX="30.55493mm" pcbY="-0.299485mm" holeDiameter="3.1mm" outerDiameter="4.12mm" shape="circle" />
<platedhole  portHints={["pin52"]} pcbX="-30.55493mm" pcbY="-0.299485mm" holeDiameter="3.1mm" outerDiameter="4.12mm" shape="circle" />
<platedhole  portHints={["pin50"]} pcbX="22.079966mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin49"]} pcbX="19.320002mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin48"]} pcbX="16.560038mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin47"]} pcbX="13.800074mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin46"]} pcbX="11.039856mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin45"]} pcbX="8.279892mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin44"]} pcbX="5.519928mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin43"]} pcbX="2.759964mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin42"]} pcbX="-0mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin41"]} pcbX="-2.759964mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin40"]} pcbX="-5.519928mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin39"]} pcbX="-8.279892mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin38"]} pcbX="-11.039856mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin37"]} pcbX="-13.800074mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin36"]} pcbX="-16.560038mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin35"]} pcbX="-19.320002mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin34"]} pcbX="-22.079966mm" pcbY="-3.139459mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin33"]} pcbX="20.699984mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin32"]} pcbX="17.94002mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin31"]} pcbX="15.180056mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin30"]} pcbX="12.420092mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin29"]} pcbX="9.659874mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin28"]} pcbX="6.89991mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin27"]} pcbX="4.139946mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin26"]} pcbX="1.379982mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin25"]} pcbX="-1.379982mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin24"]} pcbX="-4.139946mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin23"]} pcbX="-6.89991mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin22"]} pcbX="-9.659874mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin21"]} pcbX="-12.420092mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin20"]} pcbX="-15.180056mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin19"]} pcbX="-17.94002mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin18"]} pcbX="-20.699984mm" pcbY="-0.299485mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin17"]} pcbX="22.079966mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin16"]} pcbX="19.320002mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin15"]} pcbX="16.560038mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin14"]} pcbX="13.800074mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin13"]} pcbX="11.039856mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin12"]} pcbX="8.279892mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin11"]} pcbX="5.519928mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin10"]} pcbX="2.759964mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin9"]} pcbX="-0mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin8"]} pcbX="-2.759964mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin7"]} pcbX="-5.519928mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin6"]} pcbX="-8.279892mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin5"]} pcbX="-11.039856mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin4"]} pcbX="-13.800074mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin3"]} pcbX="-16.560038mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin2"]} pcbX="-19.320002mm" pcbY="2.540489mm" holeDiameter="0.9mm" outerDiameter="1.5mm" shape="circle" />
<platedhole  portHints={["pin1"]} pcbX="-22.079966mm" pcbY="2.540489mm" holeDiameter="0.9mm" rectPadWidth="1.5mm" rectPadHeight="1.5mm" shape="circular_hole_with_rect_pad" />
<silkscreenpath route={[{"x":-23.367949200000112,"y":-5.76051039999993},{"x":0.12705079999977897,"y":-5.76051039999993},{"x":20.447050799999715,"y":-5.76051039999993},{"x":23.495050799999717,"y":-5.76051039999993}]} />
<silkscreenpath route={[{"x":24.25705079999966,"y":5.161489599999982},{"x":22.860050799999954,"y":5.161489599999982},{"x":0.12705079999977897,"y":5.161489599999982},{"x":-24.764949200000046,"y":5.161489599999982}]} />
<silkscreenpath route={[{"x":26.289050799999814,"y":3.637489599999981},{"x":24.89205079999988,"y":-4.490510399999948}]} />
<silkscreenpath route={[{"x":-26.288949200000047,"y":3.637489599999981},{"x":-24.637949200000094,"y":-4.617510399999901}]} />
<silkscreenpath route={[{"x":24.130050799999708,"y":5.161489599999982},{"x":24.765050799999926,"y":5.161489599999982}]} />
<silkscreenpath route={[{"x":-33.32505400000014,"y":-7.794516999999928},{"x":-33.32505400000014,"y":7.195547000000033},{"x":33.32505399999991,"y":7.195547000000033},{"x":33.32505399999991,"y":-7.794516999999928},{"x":-33.32505400000014,"y":-7.794516999999928}]} />
<silkscreenpath route={[{"x":-24.637974600000007,"y":-4.490485000000035},{"x":-24.613571906112156,"y":-4.7382497089604385},{"x":-24.54130160628938,"y":-4.9764929591035525},{"x":-24.423941007624308,"y":-5.196059195934822},{"x":-24.266000212107087,"y":-5.38851061210687},{"x":-24.07354879593504,"y":-5.546451407624318},{"x":-23.853982559103656,"y":-5.663812006289163},{"x":-23.615739308960656,"y":-5.736082306112166},{"x":-23.367974600000025,"y":-5.760485000000017}]} />
<silkscreenpath route={[{"x":24.892025399999966,"y":-4.363484999999855},{"x":24.870801830958044,"y":-4.606071504200713},{"x":24.80777599123803,"y":-4.841287140225859},{"x":24.704862889086826,"y":-5.061984999999936},{"x":24.565189487037287,"y":-5.261459290732091},{"x":24.39299969073204,"y":-5.4336490870372245},{"x":24.1935254,"y":-5.573322489086763},{"x":23.972827540226035,"y":-5.676235591237855},{"x":23.737611904200776,"y":-5.739261430957981},{"x":23.49502540000003,"y":-5.760485000000017}]} />
<silkscreenpath route={[{"x":-24.764974600000187,"y":5.161515000000122},{"x":-25.00338072472141,"y":5.142752031067062},{"x":-25.235916499427503,"y":5.086925130833947},{"x":-25.45685612160321,"y":4.9954089428631505},{"x":-25.660759324493938,"y":4.870456899427495},{"x":-25.842605334528344,"y":4.715145734528278},{"x":-25.99791649942756,"y":4.533299724493872},{"x":-26.122868542863216,"y":4.329396521603144},{"x":-26.2143847308339,"y":4.108456899427438},{"x":-26.270211631067127,"y":3.8759211247213443},{"x":-26.288974600000074,"y":3.6375150000001213}]} />
<silkscreenpath route={[{"x":24.765025400000013,"y":5.161515000000122},{"x":25.003431524721236,"y":5.142752031067062},{"x":25.23596729942733,"y":5.086925130833947},{"x":25.45690692160315,"y":4.9954089428631505},{"x":25.660810124493764,"y":4.870456899427495},{"x":25.84265613452817,"y":4.715145734528278},{"x":25.9979672994275,"y":4.533299724493872},{"x":26.122919342863042,"y":4.329396521603144},{"x":26.214435530833953,"y":4.108456899427438},{"x":26.270262431067067,"y":3.8759211247213443},{"x":26.289025400000128,"y":3.6375150000001213}]} />
<silkscreencircle pcbX="-23.749mm" pcbY="8.463515mm" radius="0.199898mm" />
<fabricationnotepath route={[{"x":-33.32505400000002,"y":-7.794516999999928},{"x":-33.32505400000002,"y":7.195547000000033},{"x":33.32505399999991,"y":7.195547000000033},{"x":33.32505399999991,"y":-7.794516999999928},{"x":-33.32505400000002,"y":-7.794516999999928}]} strokeWidth="0.254mm" />
<fabricationnotepath route={[{"x":24.765025400000013,"y":-4.363484999999969},{"x":24.740622706112163,"y":-4.611249708960372},{"x":24.668352406289387,"y":-4.849492959103486},{"x":24.550991807624314,"y":-5.069059195934869},{"x":24.39305101210698,"y":-5.2615106121069175},{"x":24.20059959593482,"y":-5.419451407624251},{"x":23.98103335910355,"y":-5.53681200628921},{"x":23.742790108960435,"y":-5.609082306111986},{"x":23.49502540000003,"y":-5.633484999999951},{"x":23.36802540000008,"y":-5.760484999999903},{"x":23.49502540000003,"y":-5.88748499999997},{"x":23.733431524721254,"y":-5.868722031067023},{"x":23.965967299427575,"y":-5.812895130833795},{"x":24.18690692160294,"y":-5.721378942862998},{"x":24.390810124493782,"y":-5.5964268994273425},{"x":24.572656134528188,"y":-5.441115734528239},{"x":24.72796729942752,"y":-5.259269724493606},{"x":24.85291934286306,"y":-5.055366521602991},{"x":24.944435530833744,"y":-4.834426899427399},{"x":25.000262431067085,"y":-4.6018911247213055},{"x":25.01902539999992,"y":-4.363484999999969},{"x":24.892025399999966,"y":-4.236484999999902},{"x":24.765025400000013,"y":-4.363484999999969}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":26.41419659999997,"y":3.615975800000001},{"x":25.017196600000034,"y":-4.512024200000042},{"x":24.766854199999898,"y":-4.468996599999855},{"x":26.16385420000006,"y":3.659003400000074},{"x":26.41419659999997,"y":3.615975800000001}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":24.765025400000013,"y":5.034515000000056},{"x":25.007611904200758,"y":5.013291430958134},{"x":25.24282754022579,"y":4.950265591238008},{"x":25.46352539999998,"y":4.847352489086802},{"x":25.662999690732022,"y":4.707679087037263},{"x":25.83518948703727,"y":4.535489290732244},{"x":25.974862889086808,"y":4.3360150000000885},{"x":26.077775991238013,"y":4.115317140226011},{"x":26.140801830958253,"y":3.880101504200752},{"x":26.162025399999948,"y":3.6375150000000076},{"x":26.2890253999999,"y":3.510515000000055},{"x":26.41602540000008,"y":3.6375150000000076},{"x":26.399220600545505,"y":3.8724767979891794},{"x":26.349148299437502,"y":4.102655451345299},{"x":26.26682782433045,"y":4.323365186466162},{"x":26.153934982704413,"y":4.530112989619283},{"x":26.01276794725868,"y":4.718690071743708},{"x":25.846200471743714,"y":4.885257547259016},{"x":25.657623389619175,"y":5.026424582704294},{"x":25.450875586466054,"y":5.139317424330329},{"x":25.23016585134519,"y":5.22163789943761},{"x":24.999987197989185,"y":5.271710200545499},{"x":24.765025400000013,"y":5.288515000000075},{"x":24.63802540000006,"y":5.1615150000000085},{"x":24.765025400000013,"y":5.034515000000056}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":24.257025399999975,"y":5.034489599999915},{"x":22.86002540000004,"y":5.034489599999915},{"x":0.12702539999986584,"y":5.034489599999915},{"x":-24.764974600000073,"y":5.034489599999915},{"x":-24.891974600000026,"y":5.161489599999982},{"x":-24.764974600000073,"y":5.288489599999934},{"x":0.12702539999986584,"y":5.288489599999934},{"x":22.86002540000004,"y":5.288489599999934},{"x":24.257025399999975,"y":5.288489599999934},{"x":24.384025399999928,"y":5.161489599999982},{"x":24.257025399999975,"y":5.034489599999915}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":-24.764974600000073,"y":5.034515000000056},{"x":-25.007561104200818,"y":5.013291430958134},{"x":-25.242776740226077,"y":4.950265591238008},{"x":-25.46347460000004,"y":4.847352489086802},{"x":-25.662948890732196,"y":4.707679087037263},{"x":-25.83513868703733,"y":4.535489290732244},{"x":-25.97481208908698,"y":4.3360150000000885},{"x":-26.07772519123796,"y":4.115317140226011},{"x":-26.140751030958313,"y":3.880101504200752},{"x":-26.161974600000008,"y":3.6375150000000076},{"x":-26.288974600000074,"y":3.510515000000055},{"x":-26.415974600000027,"y":3.6375150000000076},{"x":-26.39916980054545,"y":3.8724767979891794},{"x":-26.349097499437676,"y":4.102655451345299},{"x":-26.26677702433051,"y":4.323365186466162},{"x":-26.153884182704473,"y":4.530112989619283},{"x":-26.01271714725908,"y":4.718690071743708},{"x":-25.846149671743774,"y":4.885257547259016},{"x":-25.65757258961935,"y":5.026424582704294},{"x":-25.450824786466114,"y":5.139317424330329},{"x":-25.230115051345365,"y":5.22163789943761},{"x":-24.999936397989245,"y":5.271710200545499},{"x":-24.764974600000073,"y":5.288515000000075},{"x":-24.637974600000007,"y":5.1615150000000085},{"x":-24.764974600000073,"y":5.034515000000056}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":-26.16443840000011,"y":3.66240700000003},{"x":-24.51343840000004,"y":-4.592592999999965},{"x":-24.7625108000002,"y":-4.64242779999995},{"x":-26.413510800000154,"y":3.612572200000045},{"x":-26.16443840000011,"y":3.66240700000003}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":-23.367974600000025,"y":-5.633510400000091},{"x":0.12702539999986584,"y":-5.633510400000091},{"x":20.44702540000003,"y":-5.633510400000091},{"x":23.49502540000003,"y":-5.633510400000091},{"x":23.622025399999984,"y":-5.760510400000044},{"x":23.49502540000003,"y":-5.8875103999999965},{"x":20.44702540000003,"y":-5.8875103999999965},{"x":0.12702539999986584,"y":-5.8875103999999965},{"x":-23.367974600000025,"y":-5.8875103999999965},{"x":-23.494974599999978,"y":-5.760510400000044},{"x":-23.367974600000025,"y":-5.633510400000091}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":-24.510974600000054,"y":-4.4904849999999215},{"x":-24.489012175501102,"y":-4.713473238064466},{"x":-24.423968905660445,"y":-4.927892163193292},{"x":-24.318344366861766,"y":-5.1255017763412525},{"x":-24.17619765089637,"y":-5.298708050896153},{"x":-24.002991376341356,"y":-5.440854766861662},{"x":-23.805381763193395,"y":-5.546479305660341},{"x":-23.59096283806457,"y":-5.611522575500771},{"x":-23.367974600000025,"y":-5.633484999999951},{"x":-23.240974600000072,"y":-5.760484999999903},{"x":-23.367974600000025,"y":-5.88748499999997},{"x":-23.610561104200883,"y":-5.866261430958048},{"x":-23.845776740226142,"y":-5.803235591237922},{"x":-24.066474599999992,"y":-5.700322489086716},{"x":-24.265948890732147,"y":-5.560649087037177},{"x":-24.438138687037394,"y":-5.388459290732044},{"x":-24.577812089086933,"y":-5.188984999999889},{"x":-24.680725191238025,"y":-4.9682871402258115},{"x":-24.743751030958265,"y":-4.733071504200666},{"x":-24.764974600000073,"y":-4.4904849999999215},{"x":-24.637974600000007,"y":-4.363484999999969},{"x":-24.510974600000054,"y":-4.4904849999999215}]} strokeWidth="0mm" isFilled hasStroke={false} />
<courtyardoutline outline={[{"x":-33.64993320000008,"y":7.560507400000006},{"x":33.64993319999985,"y":7.560507400000006},{"x":33.64993319999985,"y":-8.159451999999874},{"x":-33.64993320000008,"y":-8.159451999999874},{"x":-33.64993320000008,"y":7.560507400000006}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C5402574.obj?uuid=adae05ea309a49baae4dc8d17e38538b",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C5402574.step?uuid=adae05ea309a49baae4dc8d17e38538b",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: 0, y: 0.29947229999993397, z: -5.460009 },
      }}
      {...props}
    />
  )
}