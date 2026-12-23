import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["NC1"],
  pin2: ["VCC"],
  pin3: ["SER_IN"],
  pin4: ["DRAIN0"],
  pin5: ["DRAIN1"],
  pin6: ["DRAIN2"],
  pin7: ["DRAIN3"],
  pin8: ["N_SRCLR"],
  pin9: ["N_G"],
  pin10: ["GND1"],
  pin11: ["GND3"],
  pin12: ["RCK"],
  pin13: ["SRCK"],
  pin14: ["DRAIN4"],
  pin15: ["DRAIN5"],
  pin16: ["DRAIN6"],
  pin17: ["DRAIN7"],
  pin18: ["SER_OUT"],
  pin19: ["GND2"],
  pin20: ["NC2"]
} as const

const pinAttributes = {
  pin1: {doNotConnect: true},
  pin2: {requiresPower: true},
  pin10: {requiresGround: true},
  pin11: {requiresGround: true},
  pin19: {requiresGround: true},
  pin20: {doNotConnect: true}
} as const

export const TPIC6B595DWR = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={pinAttributes}
      supplierPartNumbers={{
  "jlcpcb": [
    "C7094"
  ]
}}
      manufacturerPartNumber="TPIC6B595DWR"
      footprint={<footprint>
        <smtpad portHints={["pin1"]} pcbX="-5.715mm" pcbY="-4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin2"]} pcbX="-4.445mm" pcbY="-4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin3"]} pcbX="-3.175mm" pcbY="-4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin4"]} pcbX="-1.905mm" pcbY="-4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin5"]} pcbX="-0.635mm" pcbY="-4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin6"]} pcbX="0.635mm" pcbY="-4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin7"]} pcbX="1.905mm" pcbY="-4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin8"]} pcbX="3.175mm" pcbY="-4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin9"]} pcbX="4.445mm" pcbY="-4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin10"]} pcbX="5.715mm" pcbY="-4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin20"]} pcbX="-5.715mm" pcbY="4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin19"]} pcbX="-4.445mm" pcbY="4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin18"]} pcbX="-3.175mm" pcbY="4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin17"]} pcbX="-1.905mm" pcbY="4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin16"]} pcbX="-0.635mm" pcbY="4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin15"]} pcbX="0.635mm" pcbY="4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin14"]} pcbX="1.905mm" pcbY="4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin13"]} pcbX="3.175mm" pcbY="4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin12"]} pcbX="4.445mm" pcbY="4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<smtpad portHints={["pin11"]} pcbX="5.715mm" pcbY="4.729988mm" width="0.594995mm" height="2.3599902mm" radius="0.2974975mm" shape="pill" />
<silkscreenpath route={[{"x":-6.4762126000000535,"y":-3.3214056000000483},{"x":-6.4762126000000535,"y":3.3214055999999346},{"x":6.4762126000000535,"y":3.3214055999999346},{"x":6.4762126000000535,"y":-3.3214056000000483},{"x":-6.4762126000000535,"y":-3.3214056000000483}]} />
<silkscreencircle pcbX="-5.715mm" pcbY="-2.568956mm" radius="0.150114mm" />
<silkscreencircle pcbX="-6.464808mm" pcbY="-4.729988mm" radius="0.150114mm" />
<courtyardoutline outline={[{"x":-6.649987200000169,"y":6.159983099999977},{"x":6.649987200000055,"y":6.159983099999977},{"x":6.649987200000055,"y":-6.159983099999977},{"x":-6.649987200000169,"y":-6.159983099999977},{"x":-6.649987200000169,"y":6.159983099999977}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C7094.obj?uuid=d767b157409641d0a32b7431c9b1a541",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C7094.step?uuid=d767b157409641d0a32b7431c9b1a541",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: 0, y: 0, z: -0.049425 },
      }}
      {...props}
    />
  )
}