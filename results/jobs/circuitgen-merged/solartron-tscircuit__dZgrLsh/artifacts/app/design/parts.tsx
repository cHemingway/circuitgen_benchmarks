/** Small helpers so that every passive carries an LCSC number. */
type P = { name: string; x: number; y: number; rot?: number; sx: number; sy: number; srot?: number; a: string; b: string; sheet: string }
const CAPS = {
  "100nF": { footprint: "0402", lcsc: "C1525", mpn: "CL05B104KO5NNNC", v: "16V" },
  "4.7uF": { footprint: "0402", lcsc: "C23733", mpn: "CL05A475MP5NRNC", v: "10V" },
  "10uF": { footprint: "0603", lcsc: "C96446", mpn: "CL10A106MA8NRNC", v: "25V" },
  "15pF": { footprint: "0402", lcsc: "C86285", mpn: "CL05C150JB5NNNC", v: "50V" },
} as const
const RES = {
  "27": ["C25100", "0402WGF270JTCE"], "33": ["C25105", "0402WGF330JTCE"],
  "150": ["C25082", "0402WGF1500TCE"], "330": ["C25104", "0402WGF3300TCE"],
  "1k": ["C11702", "0402WGF1001TCE"], "10k": ["C25744", "0402WGF1002TCE"],
} as const

export const C = ({ v, ...p }: P & { v: keyof typeof CAPS }) => (
  <capacitor name={p.name} capacitance={v} maxVoltageRating={CAPS[v].v} footprint={CAPS[v].footprint}
    manufacturerPartNumber={CAPS[v].mpn} supplierPartNumbers={{ jlcpcb: [CAPS[v].lcsc] }}
    pcbX={p.x} pcbY={p.y} pcbRotation={p.rot ?? 0} pcbStyle={{ silkscreenTextVisibility: "hidden" }} schX={p.sx} schY={p.sy} schRotation={p.srot ?? 0} schSheetName={p.sheet}
    connections={{ pin1: `net.${p.a}`, pin2: `net.${p.b}` }} />
)
export const R = ({ v, ...p }: P & { v: keyof typeof RES }) => (
  <resistor name={p.name} resistance={v} footprint="0402"
    manufacturerPartNumber={RES[v][1]} supplierPartNumbers={{ jlcpcb: [RES[v][0]] }}
    pcbX={p.x} pcbY={p.y} pcbRotation={p.rot ?? 0} pcbStyle={{ silkscreenTextVisibility: "hidden" }} schX={p.sx} schY={p.sy} schRotation={p.srot ?? 0} schSheetName={p.sheet}
    connections={{ pin1: `net.${p.a}`, pin2: `net.${p.b}` }} />
)
export const Led = (p: P) => (
  <led name={p.name} color="red" footprint="0603" manufacturerPartNumber="KT-0603R"
    supplierPartNumbers={{ jlcpcb: ["C2286"] }}
    pcbX={p.x} pcbY={p.y} pcbRotation={p.rot ?? 0} pcbStyle={{ silkscreenTextVisibility: "hidden" }} schX={p.sx} schY={p.sy} schRotation={p.srot ?? 0} schSheetName={p.sheet}
    connections={{ anode: `net.${p.a}`, cathode: `net.${p.b}` }} />
)
