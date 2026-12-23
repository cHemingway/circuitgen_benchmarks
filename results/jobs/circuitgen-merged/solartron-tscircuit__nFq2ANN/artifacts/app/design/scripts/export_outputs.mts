import fs from "node:fs"
import path from "node:path"
import { Resvg } from "@resvg/resvg-js"
import {
  convertCircuitJsonToAssemblySvg,
  convertCircuitJsonToPcbSvg,
} from "circuit-to-svg"
import { PDFDocument, StandardFonts, rgb } from "pdf-lib"
import { PARTS, type PartSpec } from "../src/parts"

const CIRCUIT_JSON_PATH = path.resolve("/app/design/dist/src/index/circuit.json")
const OUTPUT_DIR = path.resolve("/app/output")

fs.mkdirSync(OUTPUT_DIR, { recursive: true })

const circuitJson: any[] = JSON.parse(fs.readFileSync(CIRCUIT_JSON_PATH, "utf8"))

function naturalRefCompare(a: string, b: string): number {
  const ma = a.match(/^([A-Za-z]+)(\d+)(.*)$/)
  const mb = b.match(/^([A-Za-z]+)(\d+)(.*)$/)
  if (ma && mb) {
    if (ma[1] !== mb[1]) return ma[1].localeCompare(mb[1])
    const na = Number(ma[2])
    const nb = Number(mb[2])
    if (na !== nb) return na - nb
    return ma[3].localeCompare(mb[3])
  }
  return a.localeCompare(b)
}

function csvEscape(v: string): string {
  if (v.includes(",") || v.includes('"') || v.includes("\n")) {
    return `"${v.replace(/"/g, '""')}"`
  }
  return v
}

// Lookup PartSpec by MPN or LCSC
const partsList: PartSpec[] = Object.values(PARTS)
function findPartSpec(sc: any): PartSpec {
  const lcsc: string | undefined = sc.supplier_part_numbers?.jlcpcb?.[0]
  const mpn: string | undefined = sc.manufacturer_part_number
  const byLcsc = lcsc ? partsList.find((p) => p.lcsc === lcsc) : undefined
  if (byLcsc) return byLcsc
  const byMpn = mpn ? partsList.find((p) => p.mpn === mpn) : undefined
  if (byMpn) return byMpn
  return {
    value: sc.display_value ?? sc.name ?? "",
    mpn: mpn ?? "",
    lcsc: lcsc ?? "",
    footprint: "",
  }
}

// =========================================================================
// 1. Export bom.csv (one row per component: ref,value,mpn,lcsc,footprint)
// =========================================================================
const sourceComponents = circuitJson
  .filter((e) => e.type === "source_component" && e.name)
  .sort((a, b) => naturalRefCompare(a.name, b.name))

const bomRows = ["ref,value,mpn,lcsc,footprint"]
for (const sc of sourceComponents) {
  const spec = findPartSpec(sc)
  bomRows.push(
    [sc.name, spec.value, spec.mpn, spec.lcsc, spec.footprint].map(csvEscape).join(","),
  )
}
fs.writeFileSync(path.join(OUTPUT_DIR, "bom.csv"), `${bomRows.join("\n")}\n`, "utf8")
console.log(`Wrote bom.csv (${sourceComponents.length} components)`)

// =========================================================================
// 2. Export netlist.csv (ref,pin,net,x_mm,y_mm,side) directly from layout
// =========================================================================
const scById = new Map<string, any>(
  circuitJson
    .filter((e) => e.type === "source_component")
    .map((e) => [e.source_component_id, e]),
)
const pcById = new Map<string, any>(
  circuitJson
    .filter((e) => e.type === "pcb_component")
    .map((e) => [e.pcb_component_id, e]),
)
const spById = new Map<string, any>(
  circuitJson
    .filter((e) => e.type === "source_port")
    .map((e) => [e.source_port_id, e]),
)
const ppById = new Map<string, any>(
  circuitJson
    .filter((e) => e.type === "pcb_port")
    .map((e) => [e.pcb_port_id, e]),
)
const snById = new Map<string, any>(
  circuitJson
    .filter((e) => e.type === "source_net")
    .map((e) => [e.source_net_id, e]),
)

// Map source_port_id -> net name from source_trace
const portToNet = new Map<string, string>()
for (const st of circuitJson.filter((e) => e.type === "source_trace")) {
  const netIds: string[] = st.connected_source_net_ids ?? []
  const portIds: string[] = st.connected_source_port_ids ?? []
  let netName = ""
  for (const nid of netIds) {
    const sn = snById.get(nid)
    if (sn?.name) {
      netName = sn.name
      break
    }
  }
  if (!netName && st.display_name) netName = st.display_name
  if (!netName && st.source_trace_id) netName = st.source_trace_id
  for (const pid of portIds) {
    if (netName && !portToNet.has(pid)) {
      portToNet.set(pid, netName)
    }
  }
}

interface NetlistRow {
  ref: string
  pin: string
  net: string
  x_mm: number
  y_mm: number
  side: "top" | "bottom" | "through"
}

const netlistRows: NetlistRow[] = []

for (const el of circuitJson) {
  if (el.type !== "pcb_smtpad" && el.type !== "pcb_plated_hole") continue
  const pc = pcById.get(el.pcb_component_id)
  if (!pc) continue
  const sc = scById.get(pc.source_component_id)
  if (!sc?.name) continue

  const pp = el.pcb_port_id ? ppById.get(el.pcb_port_id) : undefined
  const sp = pp?.source_port_id ? spById.get(pp.source_port_id) : undefined
  if (!sp) continue

  const net = portToNet.get(sp.source_port_id)
  if (!net) continue // Skip unconnected/NC pads

  // Prefer numeric pin number
  let pinStr = sp.pin_number !== undefined ? String(sp.pin_number) : ""
  if (!pinStr) {
    const hints: string[] = el.port_hints ?? []
    const numericHint = hints.find((h) => /^\d+$/.test(h))
    const pinPrefixHint = hints.find((h) => /^pin(\d+)$/.test(h))
    if (numericHint) pinStr = numericHint
    else if (pinPrefixHint) pinStr = pinPrefixHint.replace(/^pin/, "")
    else pinStr = sp.name ?? ""
  }

  const side: "top" | "bottom" | "through" =
    el.type === "pcb_plated_hole"
      ? "through"
      : el.layer === "bottom"
        ? "bottom"
        : "top"

  netlistRows.push({
    ref: sc.name,
    pin: pinStr,
    net,
    x_mm: Number(el.x),
    y_mm: Number(el.y),
    side,
  })
}

netlistRows.sort((a, b) => {
  const c = naturalRefCompare(a.ref, b.ref)
  if (c !== 0) return c
  const na = Number(a.pin)
  const nb = Number(b.pin)
  if (!Number.isNaN(na) && !Number.isNaN(nb)) return na - nb
  return a.pin.localeCompare(b.pin)
})

const netCsvLines = ["ref,pin,net,x_mm,y_mm,side"]
for (const r of netlistRows) {
  netCsvLines.push(
    [r.ref, r.pin, r.net, r.x_mm.toFixed(4), r.y_mm.toFixed(4), r.side]
      .map(csvEscape)
      .join(","),
  )
}
fs.writeFileSync(
  path.join(OUTPUT_DIR, "netlist.csv"),
  `${netCsvLines.join("\n")}\n`,
  "utf8",
)
console.log(`Wrote netlist.csv (${netlistRows.length} pads on nets)`)

// =========================================================================
// 3. Export design.json
// =========================================================================
const designJson = {
  mcu: "U1",
  dsub: "J1",
  usb: "J2",
  dsub_side: "bottom",
  usb_side: "top",
  isolators: ["U10", "U11", "U12", "U13", "U14", "U15", "U16", "U17"],
  tools: [
    "tscircuit 0.0.3386",
    "@tscircuit/core 0.0.2554",
    "@tscircuit/cli 0.1.2516",
    "circuit-to-svg 0.0.481",
    "circuit-json-to-gerber 0.0.123",
  ],
}
fs.writeFileSync(
  path.join(OUTPUT_DIR, "design.json"),
  `${JSON.stringify(designJson, null, 2)}\n`,
  "utf8",
)
console.log("Wrote design.json")

// =========================================================================
// 4. Export multi-page pcb.pdf (each copper layer + component positions)
// =========================================================================
function filterCircuitJsonForCopperLayer(
  cj: any[],
  targetLayer: "top" | "inner1" | "inner2" | "bottom",
): any[] {
  const out: any[] = []
  for (const el of cj) {
    if (
      el.type === "pcb_board" ||
      el.type === "pcb_hole" ||
      el.type === "pcb_plated_hole" ||
      el.type === "pcb_via" ||
      el.type === "source_component" ||
      el.type === "pcb_component" ||
      el.type === "source_net" ||
      el.type === "source_port" ||
      el.type === "pcb_port"
    ) {
      out.push(el)
      continue
    }
    if (el.type === "pcb_smtpad") {
      if (el.layer === targetLayer) out.push(el)
      continue
    }
    if (el.type === "pcb_copper_pour") {
      if (el.layer === targetLayer) out.push(el)
      continue
    }
    if (el.type === "pcb_trace") {
      const route: any[] = el.route ?? []
      // Split trace into contiguous segments on targetLayer
      let seg: any[] = []
      let segIdx = 0
      const flush = () => {
        if (seg.length >= 2) {
          out.push({
            ...el,
            pcb_trace_id: `${el.pcb_trace_id}_seg${segIdx++}`,
            route: seg,
          })
        }
        seg = []
      }
      for (const pt of route) {
        if (pt.route_type === "wire" && pt.layer === targetLayer) {
          seg.push(pt)
        } else {
          flush()
        }
      }
      flush()
      continue
    }
    // Omit silkscreen & keepout from pure copper layer plots
  }
  return out
}

function renderSvgToPng(svg: string, widthPx = 2200): Buffer {
  const resvg = new Resvg(svg, {
    fitTo: { mode: "width", value: widthPx },
  })
  return Buffer.from(resvg.render().asPng())
}

async function buildPcbPdf() {
  const pdfDoc = await PDFDocument.create()
  const fontBold = await pdfDoc.embedFont(StandardFonts.HelveticaBold)
  const fontReg = await pdfDoc.embedFont(StandardFonts.Helvetica)

  // A4 Landscape in points (841.89 x 595.28 pt)
  const pageW = 841.89
  const pageH = 595.28

  const pages: Array<{ title: string; subtitle: string; svg: string }> = [
    {
      title: "1. Composite PCB Layout (All 4 Copper Layers + Silkscreen, Top View)",
      subtitle:
        "Board: 110.0 x 76.0 mm, 4-Layer FR-4 | Top: RP2354A, Shift Registers, Isolators, Vertical USB-B (J2) | Bottom: Vertical 50-Way D-Sub Male (J1)",
      svg: convertCircuitJsonToPcbSvg(circuitJson, {
        width: 1600,
        height: 1120,
        showCourtyards: false,
        shouldDrawErrors: false,
      }),
    },
    {
      title: "2. Component Positions & Assembly Drawing (Reference Designators & Outlines)",
      subtitle:
        "Top Assembly: U1 (RP2354A), U2-U6 (74HCT165D), U7-U8 (74HC595D), U9 (AP2112K-3.3), U10 (IF0505S-1WR3), U11-U17 (TLP2361), J2 (USB-B) | Bottom: J1 (DD50P)",
      svg: convertCircuitJsonToAssemblySvg(circuitJson, {
        width: 1600,
        height: 1120,
      }),
    },
    {
      title: "3. Copper Layer 1 — Top Copper (F.Cu)",
      subtitle:
        "Signal routing and top-side SMD component pads (USB/MCU domain y < -5.2 mm; Solartron isolated domain y > -0.8 mm; clear isolation moat at y = -3.0 mm)",
      svg: convertCircuitJsonToPcbSvg(filterCircuitJsonForCopperLayer(circuitJson, "top"), {
        width: 1600,
        height: 1120,
        layer: "top",
        shouldDrawErrors: false,
      }),
    },
    {
      title: "4. Copper Layer 2 — Inner Layer 1 (In1.Cu)",
      subtitle:
        "Split reference ground planes: GND (USB/RP2354A domain, y <= -5.2 mm) and GND_ISO (Solartron domain, y >= -0.8 mm), separated by 4.4 mm isolation moat",
      svg: convertCircuitJsonToPcbSvg(filterCircuitJsonForCopperLayer(circuitJson, "inner1"), {
        width: 1600,
        height: 1120,
        layer: "inner1",
        shouldDrawErrors: false,
      }),
    },
    {
      title: "5. Copper Layer 3 — Inner Layer 2 (In2.Cu)",
      subtitle:
        "Internal signal and power routing layer (strictly confined to respective isolation domains; zero copper across y = -3.0 mm isolation barrier)",
      svg: convertCircuitJsonToPcbSvg(filterCircuitJsonForCopperLayer(circuitJson, "inner2"), {
        width: 1600,
        height: 1120,
        layer: "inner2",
        shouldDrawErrors: false,
      }),
    },
    {
      title: "6. Copper Layer 4 — Bottom Copper (B.Cu, Viewed Through Board From Top)",
      subtitle:
        "Bottom-side routing and through-hole pads for J1 (DD50P 50-way D-Sub on bottom side), J2 (USB-B on top side), J3 (SWD), and U10 (IF0505S-1WR3)",
      svg: convertCircuitJsonToPcbSvg(filterCircuitJsonForCopperLayer(circuitJson, "bottom"), {
        width: 1600,
        height: 1120,
        layer: "bottom",
        shouldDrawErrors: false,
      }),
    },
  ]

  for (let i = 0; i < pages.length; i++) {
    const p = pages[i]
    const page = pdfDoc.addPage([pageW, pageH])
    page.drawRectangle({ x: 0, y: 0, width: pageW, height: pageH, color: rgb(1, 1, 1) })

    page.drawText(p.title, {
      x: 32,
      y: pageH - 34,
      size: 14,
      font: fontBold,
      color: rgb(0.08, 0.08, 0.1),
    })
    page.drawText(p.subtitle, {
      x: 32,
      y: pageH - 50,
      size: 8.5,
      font: fontReg,
      color: rgb(0.28, 0.28, 0.32),
    })
    page.drawLine({
      start: { x: 32, y: pageH - 58 },
      end: { x: pageW - 32, y: pageH - 58 },
      thickness: 0.75,
      color: rgb(0.75, 0.75, 0.8),
    })

    const pngBuf = renderSvgToPng(p.svg, 2200)
    const img = await pdfDoc.embedPng(pngBuf)
    const maxW = pageW - 64
    const maxH = pageH - 96
    const scale = Math.min(maxW / img.width, maxH / img.height)
    const drawW = img.width * scale
    const drawH = img.height * scale
    page.drawImage(img, {
      x: (pageW - drawW) / 2,
      y: 26 + (maxH - drawH) / 2,
      width: drawW,
      height: drawH,
    })

    page.drawText(
      `Solartron 7075 RP2354A Opto-Isolated USB Interface — Page ${i + 1} of ${pages.length} — Generated with tscircuit 0.0.3386`,
      {
        x: 32,
        y: 12,
        size: 8,
        font: fontReg,
        color: rgb(0.4, 0.4, 0.45),
      },
    )
  }

  const pdfBytes = await pdfDoc.save()
  fs.writeFileSync(path.join(OUTPUT_DIR, "pcb.pdf"), pdfBytes)
  console.log(`Wrote pcb.pdf (${pages.length} pages, ${pdfBytes.length} bytes)`)
}

buildPcbPdf().catch((err) => {
  console.error(err)
  process.exit(1)
})
