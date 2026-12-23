/**
 * Writes everything in ../output from the finished layout (dist/index/circuit.json).
 *   bun scripts/export.ts [output directory]
 * Gerbers come from `tsci export`; the copper pages of pcb.pdf are drawn from those Gerbers by gerber-to-svg,
 * an unrelated parser, so the prints show what will be made and not what the CAD tool believes.
 */
import { execFileSync } from "node:child_process"
import { createWriteStream, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { convertCircuitJsonToSchematicSvg } from "circuit-to-svg"
import { Resvg } from "@resvg/resvg-js"
import gerberToSvg from "gerber-to-svg"
import PDFDocument from "pdfkit"
import SVGtoPDF from "svg-to-pdfkit"

const root = join(import.meta.dir, "..")
const out = process.argv[2] ?? join(root, "../output")
mkdirSync(out, { recursive: true })
const c: any[] = JSON.parse(readFileSync(join(root, "dist/index/circuit.json"), "utf8"))
const all = (t: string) => c.filter((x) => x.type === t)
const csv = (rows: any[][]) => rows.map((r) => r.map((v) => (/[",\n]/.test(String(v)) ? `"${String(v).replaceAll('"', '""')}"` : v)).join(",")).join("\n") + "\n"
const natural = (a: string, b: string) => a.localeCompare(b, "en", { numeric: true })
const f = (n: number) => (Math.abs(n) < 5e-5 ? 0 : n).toFixed(4)

/* ---------------------------------------------------------------- tables */
const src = Object.fromEntries(all("source_component").map((s) => [s.source_component_id, s]))
const pcb = Object.fromEntries(all("pcb_component").map((p) => [p.pcb_component_id, { ...p, src: src[p.source_component_id] }]))
const sp = Object.fromEntries(all("source_port").map((p) => [p.source_port_id, p]))
const pp = Object.fromEntries(all("pcb_port").map((p) => [p.pcb_port_id, p]))
const parent: Record<string, string> = {}
const find = (a: string): string => (parent[a] ??= a) === a ? a : (parent[a] = find(parent[a]))
for (const t of all("source_trace")) { const ids = [...t.connected_source_port_ids, ...t.connected_source_net_ids]; ids.slice(1).forEach((i) => (parent[find(i)] = find(ids[0]))) }
const netName: Record<string, string> = {}
for (const n of all("source_net")) netName[find(n.source_net_id)] = n.name

const PACKAGE: Record<string, [string, string]> = { // mpn -> value, footprint
  "DD50P364TXLF": ["50-way D plug, vertical", "DD-50 THT vertical"], "BF 180": ["USB-B socket, vertical", "USB-B THT vertical"],
  "TLP2362(TPL,E": ["Opto-isolator, 10 Mbit/s", "SO-6"], "TPIC6B595DWR": ["8-bit open-drain shift register", "SOIC-20W"],
  "74HCT165D,653": ["8-bit parallel-in shift register", "SOIC-16"], "F0512S-1WR3": ["Isolated DC-DC 5 V to 12 V, 1 W, 3 kV", "SIP-7"],
  "78L05": ["5 V 100 mA regulator", "SOT-89-3"], "USBLC6-2SC6": ["USB ESD protection", "SOT-23-6"], "RP2354A": ["RP2354A", "QFN-60 7x7 mm"],
  "AOTA-B201610S3R3-101-T": ["3.3uH", "2.0x1.6 mm"], "ABM8-272-T3": ["12MHz 10pF", "3.2x2.5 mm"],
  "4D03WGJ0472T5E": ["4x 4.7k", "0603x4"], "4D03WGJ0104T5E": ["4x 100k", "0603x4"], "TS-1187A-B-A-B": ["Push button", "5.1x5.1 mm SMD"],
  "JK-nSMD050-30": ["0.5 A resettable fuse", "1206"], "PZ254V-11-03P": ["3-pin header", "2.54 mm THT 1x3"],
  "SN74LVC1G17DBVR": ["Schmitt buffer", "SOT-23-5"], "ME6211C33M5G-N": ["3.3 V 500 mA regulator", "SOT-23-5"], "KT-0603R": ["Red LED", "0603"],
}
const eng = (v: number, u: string) => { const [m, p] = v >= 1e3 ? [1e3, "k"] : v >= 1 ? [1, ""] : v >= 1e-6 ? [1e-6, "u"] : v >= 1e-9 ? [1e-9, "n"] : [1e-12, "p"]; return `${+(v / m).toPrecision(4)}${p}${u}` }
const bom = Object.values(pcb).map(({ src: s }: any) => {
  const mpn = s.manufacturer_part_number, lcsc = s.supplier_part_numbers?.jlcpcb?.[0]
  const known = PACKAGE[mpn]
  const value = s.ftype === "simple_resistor" ? eng(s.resistance, "") : s.ftype === "simple_capacitor" ? eng(s.capacitance, "F") : known?.[0]
  const footprint = known?.[1] ?? (s.capacitance > 9e-6 ? "0603" : "0402")
  if (!mpn || !lcsc || !value) throw new Error(`incomplete BOM entry ${s.name} ${mpn} ${lcsc} ${value}`)
  return [s.name, value, mpn, lcsc, footprint]
}).sort((a, b) => natural(a[0], b[0]))
writeFileSync(join(out, "bom.csv"), csv([["ref", "value", "mpn", "lcsc", "footprint"], ...bom]))

const pads = [...all("pcb_smtpad"), ...all("pcb_plated_hole")].map((p) => {
  const port = pp[p.pcb_port_id], s = sp[port.source_port_id], comp = pcb[p.pcb_component_id]
  let { x, y } = p
  if (p.shape === "polygon") { const xs = p.points.map((q: any) => q.x), ys = p.points.map((q: any) => q.y); x = (Math.min(...xs) + Math.max(...xs)) / 2; y = (Math.min(...ys) + Math.max(...ys)) / 2 }
  return { ref: comp.src.name as string, pin: s.pin_number as number, net: netName[find(s.source_port_id)] as string | undefined, x, y, side: p.type === "pcb_plated_hole" ? "through" : p.layer, p }
})
const rows = pads.filter((p) => p.net).sort((a, b) => natural(a.ref, b.ref) || a.pin - b.pin)
writeFileSync(join(out, "netlist.csv"), csv([["ref", "pin", "net", "x_mm", "y_mm", "side"], ...rows.map((p) => [p.ref, p.pin, p.net, f(p.x), f(p.y), p.side])]))

// isolators: every part with pads on both sides of the copper-free band
const band = all("pcb_keepout").find((k) => k.width === 100).center.y
const bridging = Object.values(pcb).map((p: any) => p.src.name).filter((r) => { const y = pads.filter((p) => p.ref === r).map((p) => p.y); return Math.min(...y) < band && Math.max(...y) > band }).sort(natural)
const byMpn = (m: string) => Object.values(pcb).find((p: any) => p.src.manufacturer_part_number === m) as any
const version = (pkg: string) => `${pkg} ${JSON.parse(readFileSync(join(root, "node_modules", pkg, "package.json"), "utf8")).version}`
const dsub = byMpn("DD50P364TXLF"), usb = byMpn("BF 180")
writeFileSync(join(out, "design.json"), JSON.stringify({
  mcu: byMpn("RP2354A").src.name, dsub: dsub.src.name, usb: usb.src.name, dsub_side: dsub.layer, usb_side: usb.layer, isolators: bridging,
  tools: [version("tscircuit"), version("@tscircuit/capacity-autorouter"), version("circuit-to-svg"), version("gerber-to-svg"), version("pdfkit"), `bun ${Bun.version}`],
}, null, 2) + "\n")

/* --------------------------------------------------------------- Gerbers */
const tmp = mkdtempSync(join(tmpdir(), "gerbers-"))
execFileSync("npx", ["tsci", "export", "dist/index/circuit.json", "-f", "gerbers", "-o", join(tmp, "all.zip"), "--disable-parts-engine"], { cwd: root, stdio: "ignore" })
execFileSync("python3", ["-c", `
import sys, zipfile
src, out = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2], "w", zipfile.ZIP_DEFLATED)
for n in sorted(src.namelist()):
    if n.endswith((".gbr", ".drl")): out.writestr(n, src.read(n))
open(sys.argv[3], "wb").write(src.read("pick_and_place.csv")); src.extractall(sys.argv[4]); out.close()`, join(tmp, "all.zip"), join(out, "gerbers.zip"), join(out, "pick_and_place.csv"), tmp])

/* ------------------------------------------------------------------ PDFs */
const A4: [number, number] = [841.89, 595.28]
/** svg: with width and height in px */
const drawSvg = (d: any, svg: string, x: number, y: number, k: number) => { d.save().translate(x, y).scale(k); SVGtoPDF(d, svg, 0, 0, { assumePt: true }); d.restore() }
const newPdf = (file: string, title: string) => { const d = new PDFDocument({ size: A4, margin: 0, autoFirstPage: false, info: { Title: title } }); const w = createWriteStream(join(out, file)); d.pipe(w); return { d, done: () => new Promise((r) => { w.on("finish", r); d.end() }) } }
{
  const { d, done } = newPdf("schematic.pdf", "Solartron 7075 USB interface: schematic")
  for (const s of all("schematic_sheet").sort((a, b) => a.sheet_index - b.sheet_index)) {
    const svg = convertCircuitJsonToSchematicSvg(c, { width: 1684, height: 1190, schematicSheetId: s.schematic_sheet_id } as any)
      .replace(/ stroke="[^"]*" stroke-width="[^"]*" paint-order="stroke"/g, "") // text halo, which PDF would paint over the text
    d.addPage(); drawSvg(d, new Resvg(svg, { font: { loadSystemFonts: true, defaultFontFamily: "DejaVu Sans Mono" } }).toString().replaceAll("#f5f1ed", "#ffffff"), 0, 0, 0.5)
  }
  await done()
}
const mm = 72 / 25.4, W = 100, H = 64
const gerber = (name: string, colour: string) => new Promise<{ svg: string }>((res, rej) => {
  const conv = gerberToSvg(readFileSync(join(tmp, name), "utf8"), { id: name.replace(/\W/g, ""), attributes: { color: colour } }, (e: any, svg: string) => (e ? rej(e) : res({ svg, ...conv })))
}) as Promise<any>
const drills = pads.filter((p) => p.side === "through").map((p) => ({ x: p.x, y: p.y, d: p.p.hole_diameter })).concat(all("pcb_via").map((v) => ({ x: v.x, y: v.y, d: v.hole_diameter })))
{
  const { d, done } = newPdf("pcb.pdf", "Solartron 7075 USB interface: PCB")
  const heading = (t: string, sub: string) => { d.font("Helvetica-Bold").fontSize(14).fillColor("#000").text(t, 30, 18, { lineBreak: false }); d.font("Helvetica").fontSize(9).text(sub, 30, 36, { lineBreak: false }) }
  /** maps board mm (y up) to the page; `flip` mirrors for a view from below */
  const frame = (x0 = -W / 2, x1 = W / 2, flip = false, y0 = -H / 2, y1 = H / 2) => {
    const k = Math.min((A4[0] - 60) / (x1 - x0), (A4[1] - 90) / (y1 - y0)), ox = (A4[0] - k * (x1 - x0)) / 2, oy = 56
    return { k, X: (x: number) => ox + k * (flip ? x1 - x : x - x0), Y: (y: number) => oy + k * (y1 - y) }
  }
  const outline = (m: any) => d.rect(Math.min(m.X(-W / 2), m.X(W / 2)), m.Y(H / 2), W * m.k, H * m.k).lineWidth(0.8).strokeColor("#000").stroke()
  for (const [file, title, colour] of [["F_Cu.gbr", "Layer 1: top copper", "#b01010"], ["In1_Cu.gbr", "Layer 2: ground planes (GND, GND_ISO)", "#806000"], ["In2_Cu.gbr", "Layer 3: supply planes (V3V3, V5_ISO)", "#107040"], ["B_Cu.gbr", "Layer 4: bottom copper", "#1040b0"]]) {
    const g = await gerber(file, colour), m = frame()
    d.addPage(); heading(title, `Drawn from ${file}. Seen from the top of the board. Scale ${(m.k / mm).toFixed(2)}:1. Origin at the board centre.`)
    const [vx, vy, vw, vh] = g.viewBox.map((v: number) => v / 1000) // mm, y up
    const u = g.units === "in" ? 25.4 : 1
    drawSvg(d, g.svg.replaceAll("currentColor", colour).replace(/width="[^"]*" height="[^"]*"/, `width="${vw}" height="${vh}"`), m.X(vx * u), m.Y((vy + vh) * u), u * m.k)
    for (const h of drills) d.circle(m.X(h.x), m.Y(h.y), (h.d / 2) * m.k).fill("#fff")
    outline(m)
  }
  const parts = (layer: string, title: string, sub: string, range: number[] = [], flip = false) => {
    const m = frame(range[0], range[1], flip, range[2], range[3]); d.addPage(); heading(title, `${sub} Scale ${(m.k / mm).toFixed(2)}:1.`)
    d.save().rect(20, 50, A4[0] - 40, A4[1] - 60).clip(); outline(m)
    const box: Record<string, number[]> = {}
    const grow = (r: string, x: number, y: number) => { const b = (box[r] ??= [x, y, x, y]); b[0] = Math.min(b[0], x); b[1] = Math.min(b[1], y); b[2] = Math.max(b[2], x); b[3] = Math.max(b[3], y) }
    for (const { ref, p, side } of pads) {
      if (side !== "through" && side !== layer) continue
      const own = pcb[p.pcb_component_id].layer === layer
      if (p.shape === "polygon") { p.points.forEach((q: any, i: number) => (i ? d.lineTo(m.X(q.x), m.Y(q.y)) : d.moveTo(m.X(q.x), m.Y(q.y)))); d.closePath().fill("#c8c8c8"); if (own) p.points.forEach((q: any) => grow(ref, q.x, q.y)); continue }
      let w = p.width ?? p.outer_diameter ?? p.rect_pad_width, h = p.height ?? p.outer_diameter ?? p.rect_pad_height
      if (Math.round(p.ccw_rotation ?? 0) % 180 === 90) [w, h] = [h, w]
      const r = p.shape === "circle" || /pill/.test(p.shape) ? Math.min(w, h) / 2 : 0
      d.roundedRect(m.X(p.x) - (w / 2) * m.k, m.Y(p.y) - (h / 2) * m.k, w * m.k, h * m.k, r * m.k).fill(own ? "#c8c8c8" : "#e8e8e8")
      if (side === "through") d.circle(m.X(p.x), m.Y(p.y), (p.hole_diameter / 2) * m.k).fill("#fff")
      if (own) { grow(ref, p.x - w / 2, p.y - h / 2); grow(ref, p.x + w / 2, p.y + h / 2) }
    }
    for (const s of all("pcb_silkscreen_path").filter((s) => s.layer === layer)) {
      s.route.forEach((q: any, i: number) => (i ? d.lineTo(m.X(q.x), m.Y(q.y)) : d.moveTo(m.X(q.x), m.Y(q.y)))); d.lineWidth(0.5).strokeColor("#777").stroke()
      const n = pcb[s.pcb_component_id]?.src.name; if (n) s.route.forEach((q: any) => grow(n, q.x, q.y))
    }
    if (layer === "top") for (const y of [-7, -12]) d.moveTo(m.X(-49), m.Y(y)).lineTo(m.X(49), m.Y(y)).lineWidth(0.6).dash(4, { space: 3 }).strokeColor("#c00000").stroke().undash()
    for (const { src: s } of Object.values(pcb).filter((p: any) => p.layer === layer) as any[]) {
      const [a, b, e, g] = box[s.name], cx = (a + e) / 2, cy = (b + g) / 2, tall = g - b > (e - a) * 1.3
      d.rect(Math.min(m.X(a), m.X(e)), m.Y(g), (e - a) * m.k, (g - b) * m.k).lineWidth(0.4).strokeColor("#1040b0").stroke()
      d.font("Helvetica-Bold"); const long = (tall ? g - b : e - a) * m.k, short = (tall ? e - a : g - b) * m.k
      const size = Math.min(13, short * 0.95, (0.94 * long) / (d.fontSize(1).widthOfString(s.name))); d.fontSize(size)
      const w = d.widthOfString(s.name), X = m.X(cx), Y = m.Y(cy)
      d.save(); if (tall) d.rotate(-90, { origin: [X, Y] }); d.fillColor("#000").text(s.name, X - w / 2, Y - size * 0.36, { lineBreak: false, baseline: "top" }); d.restore()
    }
    const num = (ref: string, pins: number[]) => { for (const p of pads.filter((p) => p.ref === ref && pins.includes(p.pin))) { d.font("Helvetica").fontSize(Math.max(5, 0.5 * m.k)).fillColor("#c00000"); const t = String(p.pin); d.text(t, m.X(p.x) - d.widthOfString(t) / 2, m.Y(p.y) - 1.5 * m.k, { lineBreak: false }) } }
    if (layer === "bottom") num("J1", [1, 17, 18, 33, 34, 50])
    d.restore()
  }
  parts("top", "Component positions, top side", "Seen from the top. Red dashed lines: 5 mm isolation barrier.")
  for (const [name, x0, y0] of [["upper left", -50, 0], ["upper right", 0, 0], ["lower left", -50, -32], ["lower right", 0, -32]] as const)
    parts("top", `Component positions, top side, ${name} quarter enlarged`, "Seen from the top.", [Math.max(-50, x0 - 1), Math.min(50, x0 + 51), Math.max(-32, y0 - 1), Math.min(32, y0 + 33)])
  parts("bottom", "Component positions, bottom side", "Seen from below, as when fitting J1. Red: J1 pin numbers.", [], true)
  await done()
}
rmSync(tmp, { recursive: true })
console.log("wrote", readdirSync(out).sort().join(", "), "| isolators", bridging.join(" "), "| pads on nets", rows.length, "| parts", bom.length)
