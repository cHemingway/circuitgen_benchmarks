import React from "react"

/**
 * RP2354A / RP2350A QFN-60-EP (7.0 x 7.0 mm, 0.40 mm pitch, 3.40 x 3.40 mm exposed pad)
 * Exact match to Raspberry Pi RP2350 Datasheet Section 14.1 and LCSC C41378174.
 */
export const RP2354AFootprint = () => {
  const pads: React.ReactNode[] = []
  const pitch = 0.4
  const dist = 3.575
  const padLong = 0.88
  const padShort = 0.2

  for (let i = 0; i < 15; i++) {
    const pin = i + 1
    const y = Number(((7 - i) * pitch).toFixed(3))
    pads.push(
      <smtpad
        key={pin}
        shape="rect"
        pcbX={-dist}
        pcbY={y}
        width={padLong}
        height={padShort}
        portHints={[`pin${pin}`, `${pin}`]}
      />,
    )
  }
  for (let i = 0; i < 15; i++) {
    const pin = 16 + i
    const x = Number(((i - 7) * pitch).toFixed(3))
    pads.push(
      <smtpad
        key={pin}
        shape="rect"
        pcbX={x}
        pcbY={-dist}
        width={padShort}
        height={padLong}
        portHints={[`pin${pin}`, `${pin}`]}
      />,
    )
  }
  for (let i = 0; i < 15; i++) {
    const pin = 31 + i
    const y = Number(((i - 7) * pitch).toFixed(3))
    pads.push(
      <smtpad
        key={pin}
        shape="rect"
        pcbX={dist}
        pcbY={y}
        width={padLong}
        height={padShort}
        portHints={[`pin${pin}`, `${pin}`]}
      />,
    )
  }
  for (let i = 0; i < 15; i++) {
    const pin = 46 + i
    const x = Number(((7 - i) * pitch).toFixed(3))
    pads.push(
      <smtpad
        key={pin}
        shape="rect"
        pcbX={x}
        pcbY={dist}
        width={padShort}
        height={padLong}
        portHints={[`pin${pin}`, `${pin}`]}
      />,
    )
  }

  return (
    <footprint>
      {pads}
      <smtpad
        shape="rect"
        pcbX={0}
        pcbY={0}
        width={3.4}
        height={3.4}
        portHints={["pin61", "61", "GND", "EP"]}
      />
      <courtyardrect pcbX={0} pcbY={0} width={8.6} height={8.6} />
      <silkscreencircle pcbX={-4.15} pcbY={3.35} radius={0.25} />
      <silkscreenpath
        route={[
          { x: -3.5, y: 3.5 },
          { x: 3.5, y: 3.5 },
          { x: 3.5, y: -3.5 },
          { x: -3.5, y: -3.5 },
          { x: -3.5, y: 3.5 },
        ]}
      />
    </footprint>
  )
}

/**
 * Amphenol DD50P364TXLF (LCSC C5402574) — 50-Way Male Vertical PCB-Mount D-Sub (DD-50P)
 * Standard MIL-DTL-24308 17-16-17 layout: 2.76 mm pitch, 2.84 mm row spacing, 61.11 mm jackscrew centers.
 * Mounted on layer="bottom" so tscircuit mirrors X: mating face (bottom view) has Pin 1 top-left, Pin 17 top-right.
 */
export const DD50PFootprint = () => {
  const holes: React.ReactNode[] = []
  const pitch = 2.76
  const rowY = 2.84

  for (let i = 0; i < 17; i++) {
    const pin = i + 1
    const x = Number(((i - 8) * pitch).toFixed(3))
    holes.push(
      <platedhole
        key={pin}
        shape="circle"
        pcbX={x}
        pcbY={rowY}
        holeDiameter="1.05mm"
        outerDiameter="1.80mm"
        portHints={[`pin${pin}`, `${pin}`]}
      />,
    )
  }
  for (let i = 0; i < 16; i++) {
    const pin = 18 + i
    const x = Number(((i - 7.5) * pitch).toFixed(3))
    holes.push(
      <platedhole
        key={pin}
        shape="circle"
        pcbX={x}
        pcbY={0}
        holeDiameter="1.05mm"
        outerDiameter="1.80mm"
        portHints={[`pin${pin}`, `${pin}`]}
      />,
    )
  }
  for (let i = 0; i < 17; i++) {
    const pin = 34 + i
    const x = Number(((i - 8) * pitch).toFixed(3))
    holes.push(
      <platedhole
        key={pin}
        shape="circle"
        pcbX={x}
        pcbY={-rowY}
        holeDiameter="1.05mm"
        outerDiameter="1.80mm"
        portHints={[`pin${pin}`, `${pin}`]}
      />,
    )
  }

  return (
    <footprint insertionDirection="from_above">
      {holes}
      <hole pcbX={-30.555} pcbY={0} diameter="3.10mm" />
      <hole pcbX={30.555} pcbY={0} diameter="3.10mm" />
      <courtyardrect pcbX={0} pcbY={0} width={67.5} height={15.8} />
      <silkscreenpath
        route={[
          { x: -33.465, y: 7.685 },
          { x: 33.465, y: 7.685 },
          { x: 33.465, y: -7.685 },
          { x: -33.465, y: -7.685 },
          { x: -33.465, y: 7.685 },
        ]}
      />
      <silkscreenpath
        route={[
          { x: -26.5, y: 5.5 },
          { x: 26.5, y: 5.5 },
          { x: 25.0, y: -5.5 },
          { x: -25.0, y: -5.5 },
          { x: -26.5, y: 5.5 },
        ]}
      />
      <silkscreencircle pcbX={-24.2} pcbY={2.84} radius={0.4} />
    </footprint>
  )
}

/**
 * TE Connectivity 5787834-1 (LCSC C592900) — Vertical Through-Hole USB Type-B Receptacle
 * Exact TE Connectivity drawing C-5787834 / LCSC C592900 coordinates (top view, beveled side at +Y):
 *   Row 1 (+Y, +2.705 mm from shield line): Pin 1 (VBUS) (+1.250, +1.605), Pin 2 (D-) (-1.250, +1.605)
 *   Row 2 (-Y, -0.505 mm from shield line): Pin 3 (D+)   (-1.250, -1.605), Pin 4 (GND) (+1.250, -1.605)
 *   Row-to-row pitch = 3.210 mm, horizontal pin pitch = 2.500 mm, drill = 1.00 mm (1.60 mm pad)
 *   Shield legs: Pin 5 (+6.020, -1.100), Pin 6 (-6.020, -1.100), drill = 2.30 mm (3.10 mm pad)
 */
export const USBBVerticalFootprint = () => (
  <footprint insertionDirection="from_above">
    <platedhole
      shape="circle"
      pcbX={1.25}
      pcbY={1.605}
      holeDiameter="1.00mm"
      outerDiameter="1.60mm"
      portHints={["pin1", "1", "VBUS"]}
    />
    <platedhole
      shape="circle"
      pcbX={-1.25}
      pcbY={1.605}
      holeDiameter="1.00mm"
      outerDiameter="1.60mm"
      portHints={["pin2", "2", "DM"]}
    />
    <platedhole
      shape="circle"
      pcbX={-1.25}
      pcbY={-1.605}
      holeDiameter="1.00mm"
      outerDiameter="1.60mm"
      portHints={["pin3", "3", "DP"]}
    />
    <platedhole
      shape="circle"
      pcbX={1.25}
      pcbY={-1.605}
      holeDiameter="1.00mm"
      outerDiameter="1.60mm"
      portHints={["pin4", "4", "GND"]}
    />
    <platedhole
      shape="circle"
      pcbX={6.02}
      pcbY={-1.1}
      holeDiameter="2.30mm"
      outerDiameter="3.10mm"
      portHints={["pin5", "5", "SH1"]}
    />
    <platedhole
      shape="circle"
      pcbX={-6.02}
      pcbY={-1.1}
      holeDiameter="2.30mm"
      outerDiameter="3.10mm"
      portHints={["pin6", "6", "SH2"]}
    />
    <courtyardrect pcbX={0} pcbY={0} width={15.6} height={12.4} />
    <silkscreenpath
      route={[
        { x: -4.5, y: 5.73 },
        { x: 4.5, y: 5.73 },
        { x: 6.02, y: 4.2 },
        { x: 6.02, y: -5.73 },
        { x: -6.02, y: -5.73 },
        { x: -6.02, y: 4.2 },
        { x: -4.5, y: 5.73 },
      ]}
    />
    <silkscreencircle pcbX={2.6} pcbY={2.8} radius={0.35} />
  </footprint>
)

/**
 * Toshiba TLP2361(TPL,E (LCSC C107626) — 5-Lead SO6 (11-4L1S) High-Speed Logic Optocoupler
 * 5.00 mm copper-to-copper creepage between input (x=-3.3) and output (x=+3.3).
 */
export const TLP2361Footprint = () => (
  <footprint>
    <smtpad shape="rect" pcbX={-3.3} pcbY={1.27} width={1.6} height={0.65} portHints={["pin1", "1", "A"]} />
    <smtpad shape="rect" pcbX={-3.3} pcbY={-1.27} width={1.6} height={0.65} portHints={["pin3", "3", "K"]} />
    <smtpad shape="rect" pcbX={3.3} pcbY={-1.27} width={1.6} height={0.65} portHints={["pin4", "4", "GND"]} />
    <smtpad shape="rect" pcbX={3.3} pcbY={0} width={1.6} height={0.65} portHints={["pin5", "5", "VO"]} />
    <smtpad shape="rect" pcbX={3.3} pcbY={1.27} width={1.6} height={0.65} portHints={["pin6", "6", "VCC"]} />
    <courtyardrect pcbX={0} pcbY={0} width={8.6} height={4.2} />
    <silkscreenpath
      route={[
        { x: -2.25, y: 1.9 },
        { x: 2.25, y: 1.9 },
        { x: 2.25, y: -1.9 },
        { x: -2.25, y: -1.9 },
        { x: -2.25, y: 1.9 },
      ]}
    />
    <silkscreencircle pcbX={-1.7} pcbY={1.27} radius={0.25} />
  </footprint>
)

/**
 * Mornsun IF0505S-1WR3 (LCSC C7465211) — SIP-7 (4-Lead) 1W Regulated 5V->5V Isolated DC-DC
 * Exact 2.54 mm grid: Pin 1 (-5.08), Pin 2 (-2.54), Pin 4 (+2.54), Pin 6 (+7.62).
 */
export const IF0505S1WR3Footprint = () => (
  <footprint>
    <platedhole shape="circle" pcbX={-5.08} pcbY={0} holeDiameter="1.00mm" outerDiameter="1.65mm" portHints={["pin1", "1", "VIN"]} />
    <platedhole shape="circle" pcbX={-2.54} pcbY={0} holeDiameter="1.00mm" outerDiameter="1.65mm" portHints={["pin2", "2", "GND"]} />
    <platedhole shape="circle" pcbX={2.54} pcbY={0} holeDiameter="1.00mm" outerDiameter="1.65mm" portHints={["pin4", "4", "GND_ISO"]} />
    <platedhole shape="circle" pcbX={7.62} pcbY={0} holeDiameter="1.00mm" outerDiameter="1.65mm" portHints={["pin6", "6", "VOUT_ISO"]} />
    <courtyardrect pcbX={2.54} pcbY={0} width={20.2} height={6.5} />
    <silkscreenpath
      route={[
        { x: -7.285, y: 3.0 },
        { x: 12.365, y: 3.0 },
        { x: 12.365, y: -3.0 },
        { x: -7.285, y: -3.0 },
        { x: -7.285, y: 3.0 },
      ]}
    />
    <silkscreencircle pcbX={-6.4} pcbY={2.0} radius={0.35} />
  </footprint>
)

/**
 * IPC-7351B Narrow SOIC-16 (3.9 mm body, 6.0 mm lead span, 1.27 mm pitch)
 */
export const SOIC16NarrowFootprint = () => {
  const pads: React.ReactNode[] = []
  const pitch = 1.27
  for (let i = 0; i < 8; i++) {
    const y = Number(((3.5 - i) * pitch).toFixed(3))
    pads.push(
      <smtpad
        key={i + 1}
        shape="rect"
        pcbX={-2.7}
        pcbY={y}
        width={1.55}
        height={0.6}
        portHints={[`pin${i + 1}`, `${i + 1}`]}
      />,
    )
  }
  for (let i = 0; i < 8; i++) {
    const pin = 9 + i
    const y = Number(((i - 3.5) * pitch).toFixed(3))
    pads.push(
      <smtpad
        key={pin}
        shape="rect"
        pcbX={2.7}
        pcbY={y}
        width={1.55}
        height={0.6}
        portHints={[`pin${pin}`, `${pin}`]}
      />,
    )
  }
  return (
    <footprint>
      {pads}
      <courtyardrect pcbX={0} pcbY={0} width={7.4} height={10.4} />
      <silkscreenpath
        route={[
          { x: -1.75, y: 5.0 },
          { x: 1.75, y: 5.0 },
          { x: 1.75, y: -5.0 },
          { x: -1.75, y: -5.0 },
          { x: -1.75, y: 5.0 },
        ]}
      />
      <silkscreencircle pcbX={-1.2} pcbY={4.3} radius={0.3} />
    </footprint>
  )
}

/**
 * YXC X322512MSB4SI (LCSC C9002) — SMD3225-4P 12 MHz Crystal
 */
export const Crystal3225Footprint = () => (
  <footprint>
    <smtpad shape="rect" pcbX={-1.1} pcbY={-0.85} width={1.4} height={1.2} portHints={["pin1", "1"]} />
    <smtpad shape="rect" pcbX={1.1} pcbY={-0.85} width={1.4} height={1.2} portHints={["pin2", "2"]} />
    <smtpad shape="rect" pcbX={1.1} pcbY={0.85} width={1.4} height={1.2} portHints={["pin3", "3"]} />
    <smtpad shape="rect" pcbX={-1.1} pcbY={0.85} width={1.4} height={1.2} portHints={["pin4", "4"]} />
    <courtyardrect pcbX={0} pcbY={0} width={4.0} height={3.3} />
    <silkscreenpath
      route={[
        { x: -1.8, y: 1.45 },
        { x: 1.8, y: 1.45 },
        { x: 1.8, y: -1.45 },
        { x: -1.8, y: -1.45 },
        { x: -1.8, y: 1.45 },
      ]}
    />
    <silkscreencircle pcbX={-1.95} pcbY={-1.25} radius={0.2} />
  </footprint>
)

/**
 * Sunlord SWPA3015S3R3MT (LCSC C48020) — 3.0 x 3.0 mm Shielded 3.3 uH Power Inductor
 */
export const Inductor3015Footprint = () => (
  <footprint>
    <smtpad shape="rect" pcbX={-1.35} pcbY={0} width={1.3} height={2.72} portHints={["pin1", "1"]} />
    <smtpad shape="rect" pcbX={1.35} pcbY={0} width={1.3} height={2.72} portHints={["pin2", "2"]} />
    <courtyardrect pcbX={0} pcbY={0} width={4.4} height={3.5} />
    <silkscreenpath
      route={[
        { x: -1.75, y: 1.6 },
        { x: 1.75, y: 1.6 },
        { x: 1.75, y: -1.6 },
        { x: -1.75, y: -1.6 },
        { x: -1.75, y: 1.6 },
      ]}
    />
    <silkscreencircle pcbX={-2.1} pcbY={1.3} radius={0.25} />
  </footprint>
)

/**
 * SHOU HAN TS-1187A-B-A-B (LCSC C318884) — 5.1 x 5.1 mm SMD-4P Tactile Switch
 */
export const TactSwitch5151Footprint = () => (
  <footprint>
    <smtpad shape="rect" pcbX={-3.0} pcbY={1.85} width={1.0} height={0.75} portHints={["pin1", "1"]} />
    <smtpad shape="rect" pcbX={3.0} pcbY={1.85} width={1.0} height={0.75} portHints={["pin2", "2"]} />
    <smtpad shape="rect" pcbX={-3.0} pcbY={-1.85} width={1.0} height={0.75} portHints={["pin3", "3"]} />
    <smtpad shape="rect" pcbX={3.0} pcbY={-1.85} width={1.0} height={0.75} portHints={["pin4", "4"]} />
    <courtyardrect pcbX={0} pcbY={0} width={7.4} height={5.6} />
    <silkscreenpath
      route={[
        { x: -2.55, y: 2.55 },
        { x: 2.55, y: 2.55 },
        { x: 2.55, y: -2.55 },
        { x: -2.55, y: -2.55 },
        { x: -2.55, y: 2.55 },
      ]}
    />
  </footprint>
)
