import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["Vin_POS"],
  pin2: ["Vin_NEG"],
  pin5: ["Vout_NEG"],
  pin7: ["Vout_POS"]
} as const

export const F0512S_1WR3 = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      supplierPartNumbers={{
  "jlcpcb": [
    "C5369556"
  ]
}}
      manufacturerPartNumber="F0512S-1WR3"
      footprint={<footprint>
        <platedhole  portHints={["pin7"]} pcbX="7.62mm" pcbY="0mm" outerDiameter="1.5999968mm" holeDiameter="0.999998mm" shape="circle" />
<platedhole  portHints={["pin5"]} pcbX="2.54mm" pcbY="0mm" outerDiameter="1.5999968mm" holeDiameter="0.999998mm" shape="circle" />
<platedhole  portHints={["pin2"]} pcbX="-5.08mm" pcbY="0mm" outerDiameter="1.5999968mm" holeDiameter="0.999998mm" shape="circle" />
<platedhole  portHints={["pin1"]} pcbX="-7.62mm" pcbY="0mm" outerDiameter="1.5999968mm" holeDiameter="0.999998mm" shape="circle" />
<silkscreenpath route={[{"x":-9.75009480000017,"y":0.6999478000000181},{"x":-8.500110000000177,"y":0.6999478000000181}]} />
<silkscreenpath route={[{"x":9.749866199999815,"y":0.6999478000000181},{"x":9.749866199999815,"y":-5.300040200000012}]} />
<silkscreenpath route={[{"x":-9.75009480000017,"y":-5.300040200000012},{"x":9.749866199999815,"y":-5.300040200000012}]} />
<silkscreenpath route={[{"x":-4.2001186000002235,"y":0.6999478000000181},{"x":1.699869599999829,"y":0.6999478000000181}]} />
<silkscreenpath route={[{"x":-6.8001134000001,"y":0.6999478000000181},{"x":-5.900115200000187,"y":0.6999478000000181}]} />
<silkscreenpath route={[{"x":3.399866199999906,"y":0.6999478000000181},{"x":6.799859399999946,"y":0.6999478000000181}]} />
<silkscreenpath route={[{"x":8.499855999999909,"y":0.6999478000000181},{"x":9.749866199999815,"y":0.6999478000000181}]} />
<silkscreenpath route={[{"x":-9.75009480000017,"y":0.6999478000000181},{"x":-9.75009480000017,"y":-5.300040200000012}]} />
<silkscreencircle pcbX="-8.128mm" pcbY="1.524mm" radius="0.123952mm" />
<fabricationnotepath route={[{"x":-9.652000000000044,"y":0.6349999999999909},{"x":-9.652000000000044,"y":-5.207000000000107},{"x":9.652000000000044,"y":-5.207000000000107},{"x":9.652000000000044,"y":0.6349999999999909},{"x":9.778999999999996,"y":0.7619999999999436},{"x":9.905999999999949,"y":0.6349999999999909},{"x":9.905999999999949,"y":-5.33400000000006},{"x":9.868802561210714,"y":-5.423802561210778},{"x":9.778999999999996,"y":-5.461000000000013},{"x":-9.778999999999996,"y":-5.461000000000013},{"x":-9.868802561210714,"y":-5.423802561210778},{"x":-9.906000000000063,"y":-5.33400000000006},{"x":-9.906000000000063,"y":0.6349999999999909},{"x":-9.778999999999996,"y":0.7619999999999436},{"x":-9.652000000000044,"y":0.6349999999999909}]} strokeWidth="0mm" isFilled hasStroke={false} />
<courtyardoutline outline={[{"x":-10.00509860000011,"y":1.0499984000000495},{"x":10.004869999999755,"y":1.0499984000000495},{"x":10.004869999999755,"y":-5.541048600000067},{"x":-10.00509860000011,"y":-5.541048600000067},{"x":-10.00509860000011,"y":1.0499984000000495}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C5369556.obj?uuid=471ebc725a83453bb9ca2dfe866588ee",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C5369556.step?uuid=471ebc725a83453bb9ca2dfe866588ee",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: -0.004885699999822357, y: 2.2910546000000522, z: -10.100007999999999 },
      }}
      {...props}
    />
  )
}