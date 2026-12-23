import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["pin1"],
  pin2: ["pin2"],
  pin3: ["pin3"]
} as const

export const PZ254V_11_03P = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      supplierPartNumbers={{
  "jlcpcb": [
    "C2937625"
  ]
}}
      manufacturerPartNumber="PZ254V-11-03P"
      footprint={<footprint>
        <platedhole  portHints={["pin1"]} pcbX="-2.54mm" pcbY="0mm" holeDiameter="1.02mm" rectPadWidth="1.7mm" rectPadHeight="1.7mm" shape="circular_hole_with_rect_pad" />
<platedhole  portHints={["pin2"]} pcbX="0mm" pcbY="0mm" outerDiameter="1.6999966mm" holeDiameter="1.0200132mm" shape="circle" />
<platedhole  portHints={["pin3"]} pcbX="2.54mm" pcbY="0mm" outerDiameter="1.6999966mm" holeDiameter="1.0200132mm" shape="circle" />
<silkscreenpath route={[{"x":-1.2700000000000955,"y":1.2499848000001066},{"x":-1.2700000000000955,"y":-1.2500102000000197}]} />
<silkscreenpath route={[{"x":3.808984000000123,"y":1.2499848000001066},{"x":3.808984000000123,"y":-1.2500102000000197}]} />
<silkscreenpath route={[{"x":-3.8099999999999454,"y":1.2499848000001066},{"x":3.808984000000123,"y":1.2499848000001066}]} />
<silkscreenpath route={[{"x":-3.8099999999999454,"y":-1.2500102000000197},{"x":-3.8099999999999454,"y":1.2499848000001066}]} />
<silkscreenpath route={[{"x":3.810000000000059,"y":-1.2500102000000197},{"x":-3.8099999999999454,"y":-1.2500102000000197}]} />
<courtyardoutline outline={[{"x":-4.065003799999886,"y":1.5200000000000955},{"x":4.064978399999973,"y":1.5200000000000955},{"x":4.064978399999973,"y":-1.5199745999998413},{"x":-4.065003799999886,"y":-1.5199745999998413},{"x":-4.065003799999886,"y":1.5200000000000955}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2937625.obj?uuid=bd28a638fbd247be9398fd5d39c366ec",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2937625.step?uuid=bd28a638fbd247be9398fd5d39c366ec",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: -2.534987300000043, y: -0.000012700000070253736, z: -0.500006 },
      }}
      {...props}
    />
  )
}