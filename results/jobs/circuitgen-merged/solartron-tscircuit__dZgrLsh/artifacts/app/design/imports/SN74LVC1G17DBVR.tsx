import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["N_C"],
  pin2: ["A"],
  pin3: ["GND"],
  pin4: ["Y"],
  pin5: ["VCC"]
} as const

const pinAttributes = {
  pin3: {requiresGround: true, mustBeConnected: true},
  pin5: {requiresPower: true, mustBeConnected: true, shouldHaveDecouplingCapacitor: true, recommendedDecouplingCapacitorCapacitance: "100nF"},
  pin4: {isOutput: true, canUsePushPull: true},
  pin2: {isInput: true, mustBeConnected: true},
  pin1: {}
} satisfies NonNullable<ChipProps["pinAttributes"]>

export const SN74LVC1G17DBVR = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={pinAttributes}
      supplierPartNumbers={{
  "jlcpcb": [
    "C19829662"
  ]
}}
      manufacturerPartNumber="SN74LVC1G17DBVR"
      footprint={<footprint>
        <smtpad portHints={["pin5"]} pcbX="-0.94996mm" pcbY="1.2499975mm" width="0.532003mm" height="1.0450068mm" shape="rect" />
<smtpad portHints={["pin4"]} pcbX="0.94996mm" pcbY="1.2499975mm" width="0.532003mm" height="1.0450068mm" shape="rect" />
<smtpad portHints={["pin3"]} pcbX="0.94996mm" pcbY="-1.2499975mm" width="0.532003mm" height="1.0450068mm" shape="rect" />
<smtpad portHints={["pin2"]} pcbX="0mm" pcbY="-1.2499975mm" width="0.532003mm" height="1.0450068mm" shape="rect" />
<smtpad portHints={["pin1"]} pcbX="-0.94996mm" pcbY="-1.2499975mm" width="0.532003mm" height="1.0450068mm" shape="rect" />
<silkscreenpath route={[{"x":1.5512034000000767,"y":-0.901179299999967},{"x":1.5512034000000767,"y":0.9012046999999939}]} />
<silkscreenpath route={[{"x":-1.551203399999963,"y":-0.901179299999967},{"x":-1.551203399999963,"y":0.9012046999999939}]} />
<silkscreenpath route={[{"x":0.45539659999997184,"y":0.9012046999999939},{"x":-0.45539659999985815,"y":0.9012046999999939}]} />
<silkscreencircle pcbX="-1.668272mm" pcbY="-1.2999593mm" radius="0.150114mm" />
<courtyardoutline outline={[{"x":-1.7499970000000076,"y":2.022500900000068},{"x":1.7499970000001213,"y":2.022500900000068},{"x":1.7499970000001213,"y":-2.0225008999999545},{"x":-1.7499970000000076,"y":-2.0225008999999545},{"x":-1.7499970000000076,"y":2.022500900000068}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C19829662.obj?uuid=157f692775fd4064a289b73d15e9580d",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C19829662.step?uuid=157f692775fd4064a289b73d15e9580d",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: 0, y: -0.000012700000070253736, z: -0.575 },
      }}
      {...props}
    />
  )
}