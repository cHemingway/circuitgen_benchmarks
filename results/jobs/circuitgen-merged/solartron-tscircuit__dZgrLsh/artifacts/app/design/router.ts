/**
 * Routing hook for <board autorouter={{ algorithmFn: boardRouter }}>.
 *
 * The tracks are found by tscircuit's own capacity autorouter. This wrapper only prepares its input so
 * that a 4-layer board keeps two unbroken planes:
 *   1. every ground / 3.3 V / isolated 5 V surface pad gets a short stub and a via to its inner plane;
 *   2. the MCU's supply pins are routed to their own decoupling capacitor, which then has the via;
 *   3. everything else goes to the autorouter with only the top and bottom layers on offer;
 *   4. spare space is stitched with ground vias.
 */
import type { SimpleRouteJson } from "tscircuit"
import { AutoroutingPipelineSolver } from "@tscircuit/capacity-autorouter"
import { createHash } from "node:crypto"
import { existsSync, readFileSync, writeFileSync } from "node:fs"
import { join } from "node:path"

const VIA = 0.5, HOLE = 0.3, CLR = 0.15, HOLE_GAP = 0.25
const WIDTH: Record<string, number> = { VBUS: 0.5, VUSB: 0.5, V12_ISO: 0.5, V1V1: 0.3 }
const DEFAULT_WIDTH = 0.2

type Rect = { x0: number; y0: number; x1: number; y1: number; net: string; layers: string[]; port?: string; comp?: string; hole?: number }
type Pt = { x: number; y: number }
/** net name -> polylines on the top layer that complete the net */
export type FixedTracks = Record<string, [number, number][][]>
const rectDist = (p: Pt, r: Rect) => Math.hypot(Math.max(r.x0 - p.x, 0, p.x - r.x1), Math.max(r.y0 - p.y, 0, p.y - r.y1))
/** distance from segment a-b to a rectangle, sampled finely enough for 0.01 mm accuracy on these short stubs */
const segDist = (a: Pt, b: Pt, r: Rect) => {
  const n = Math.max(2, Math.ceil(Math.hypot(b.x - a.x, b.y - a.y) / 0.02)); let d = Infinity
  for (let i = 0; i <= n; i++) d = Math.min(d, rectDist({ x: a.x + ((b.x - a.x) * i) / n, y: a.y + ((b.y - a.y) * i) / n }, r))
  return d
}
const ptSeg = (p: Pt, a: Pt, b: Pt) => {
  const L = (b.x - a.x) ** 2 + (b.y - a.y) ** 2
  const t = L ? Math.max(0, Math.min(1, ((p.x - a.x) * (b.x - a.x) + (p.y - a.y) * (b.y - a.y)) / L)) : 0
  return Math.hypot(p.x - a.x - t * (b.x - a.x), p.y - a.y - t * (b.y - a.y))
}

/** via: pad size the autorouter plans with (vias are made at VIA, the difference is extra clearance); effort: search effort */
export type Tuning = { via: number; effort: number; margin: number }
export const TUNING: Tuning = { via: 0.54, effort: 1, margin: CLR }

export function route(srj: any, netNames: Record<string, string>, fixed: FixedTracks = {}, tune: Tuning = TUNING) {
  const conns = srj.connections as any[]
  const nameOf = (c: any) => netNames[c.name] ?? c.name
  const portNet: Record<string, string> = {}
  for (const c of conns) for (const p of c.pointsToConnect) portNet[p.pcb_port_id] = c.name
  const rects: Rect[] = srj.obstacles.map((o: any) => {
    const swap = [90, 270].includes(o.ccwRotationDegrees); const w = swap ? o.height : o.width, h = swap ? o.width : o.height
    const port = o.circuitJsonMetadata?.pcb_port_id
    return { x0: o.center.x - w / 2, x1: o.center.x + w / 2, y0: o.center.y - h / 2, y1: o.center.y + h / 2, layers: o.layers, port, comp: o.componentId, net: portNet[port] ?? o.connectedTo?.find((n: string) => conns.some((c) => c.name === n)) ?? "" }
  })
  // polygon pads arrive as many thin slices: use the largest one as the place to leave the pad from
  const byPort: Record<string, Rect> = {}
  const area = (r: Rect) => (r.x1 - r.x0) * (r.y1 - r.y0)
  for (const r of rects) if (r.port && (!byPort[r.port] || Math.min(r.x1 - r.x0, r.y1 - r.y0) > Math.min(byPort[r.port].x1 - byPort[r.port].x0, byPort[r.port].y1 - byPort[r.port].y0) || area(r) > 4 * area(byPort[r.port]))) byPort[r.port] = r
  // tscircuit identifies copper through a source trace, so remember one for every net
  const srcTrace: Record<string, string> = {}, netPort: Record<string, string> = {}
  for (const c of conns) {
    netPort[c.name] = c.pointsToConnect[0].pcb_port_id
    for (const p of c.pointsToConnect) srcTrace[c.name] ??= srj.obstacles.find((o: any) => o.circuitJsonMetadata?.pcb_port_id === p.pcb_port_id)?.connectedTo.find((n: string) => n.startsWith("source_trace_"))
  }
  const planes = conns.filter((c) => ["GND", "GND_ISO", "V3V3", "V5_ISO"].includes(nameOf(c)))
  // the MCU is the component with the most pads after the D-sub (all pads on the top layer only)
  const count: Record<string, number> = {}
  for (const r of rects) if (r.layers.length === 1 && r.comp) count[r.comp] = (count[r.comp] ?? 0) + 1
  const mcu = Object.entries(count).sort((a, b) => b[1] - a[1])[0][0]

  const vias: (Pt & { net: string })[] = [], stubs: { a: Pt; b: Pt; w: number; net: string }[] = [], traces: any[] = [], extra: any[] = []
  const band = srj.obstacles.filter((o: any) => o.width > 50)
  let id = 0
  const emit = (net: string, pts: Pt[], w: number, via: boolean, layer = "top") => traces.push({
    type: "pcb_trace", pcb_trace_id: `plane_${id++}`, connection_name: net, source_trace_id: srcTrace[net], connectsTo: [netPort[net]],
    route: [...pts.map((p) => ({ route_type: "wire", x: p.x, y: p.y, width: w, layer })),
      ...(via ? [{ route_type: "via", x: pts.at(-1)!.x, y: pts.at(-1)!.y, from_layer: "top", to_layer: "bottom", via_diameter: VIA, via_hole_diameter: HOLE }] : [])],
  })
  const viaFree = (p: Pt, net: string, own?: Rect) => {
    if (p.x < srj.bounds.minX + 0.9 || p.x > srj.bounds.maxX - 0.9 || p.y < srj.bounds.minY + 0.9 || p.y > srj.bounds.maxY - 0.9) return false
    for (const r of rects) if (rectDist(p, r) < VIA / 2 + (r === own || (own && r.port === own.port) || r.net === net ? 0.1 : CLR + 0.02)) return false
    for (const v of vias) if (Math.hypot(v.x - p.x, v.y - p.y) < (v.net === net ? HOLE + HOLE_GAP : VIA + CLR)) return false
    for (const s of stubs) if (s.net !== net && ptSeg(p, s.a, s.b) < VIA / 2 + CLR + s.w / 2) return false
    return true
  }
  const done = new Set<string>()
  for (const [name, lines] of Object.entries(fixed)) {
    const net = conns.find((c) => nameOf(c) === name)!.name
    done.add(net)
    for (const line of lines) {
      const pts = line.map(([x, y]) => ({ x, y }))
      emit(net, pts, 0.15, false)
      pts.slice(1).forEach((b, i) => stubs.push({ a: pts[i], b, w: 0.15, net }))
    }
  }
  const failed: string[] = []
  for (const c of planes) {
    const pts = c.pointsToConnect.filter((p: any) => byPort[p.pcb_port_id]?.layers.length === 1)
    for (const p of pts) {
      const pad = byPort[p.pcb_port_id], w = pad.x1 - pad.x0, h = pad.y1 - pad.y0, ctr = { x: (pad.x0 + pad.x1) / 2, y: (pad.y0 + pad.y1) / 2 }
      if (pad.comp === mcu) {
        if (w > 2) { // exposed pad: 3 x 3 vias
          for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) {
            const v = { x: ctr.x + i * 1.1, y: ctr.y + j * 1.1 }; vias.push({ ...v, net: c.name }); emit(c.name, [ctr, v], 0.3, true)
          }
        } else { // supply pin: to the nearest capacitor pad of the same net, but the regulator pin pair keep to their own capacitor
          const t = pts.filter((q: any) => byPort[q.pcb_port_id].comp !== mcu).sort((a: any, b: any) => Math.hypot(a.x - p.x, a.y - p.y) - Math.hypot(b.x - p.x, b.y - p.y))[0]
          extra.push({ ...c, name: `${c.name}_mcu${extra.length}`, parent: c.name, nominalTraceWidth: 0.2, width: 0.15, pointsToConnect: [p, t] })
        }
        continue
      }
      let best: any = null
      const sw = Math.max(0.2, Math.min(0.3, w, h))
      for (let a = 0; a < 32; a++) {
        const dx = Math.cos((a * Math.PI) / 16), dy = Math.sin((a * Math.PI) / 16)
        const edge = Math.min(w / 2 / Math.max(1e-9, Math.abs(dx)), h / 2 / Math.max(1e-9, Math.abs(dy)))
        for (let d = 0.36; d < 3; d += 0.06) {
          const v = { x: ctr.x + dx * (edge + d), y: ctr.y + dy * (edge + d) }
          let score = d + (a % 8 ? 0.15 : 0)
          if (best && score >= best.score) break
          if (!viaFree(v, c.name, pad)) continue
          if (rects.some((r) => r.port !== pad.port && r.net !== c.name && r.layers.includes("top") && segDist(ctr, v, r) < sw / 2 + CLR)) continue
          if (stubs.some((s) => s.net !== c.name && [0, 0.25, 0.5, 0.75, 1].some((t) => ptSeg({ x: ctr.x + (v.x - ctr.x) * t, y: ctr.y + (v.y - ctr.y) * t }, s.a, s.b) < sw / 2 + CLR + s.w / 2))) continue
          if (vias.some((o) => o.net !== c.name && ptSeg(o, ctr, v) < VIA / 2 + CLR + sw / 2)) continue
          // leave room to escape from neighbouring signal pads
          for (const r of rects) if (r.net !== c.name && r.net && rectDist(v, r) < 0.55) score += 0.35
          if (!best || score < best.score) best = { score, v }
        }
      }
      if (!best) { failed.push(p.pcb_port_id); continue }
      vias.push({ ...best.v, net: c.name }); stubs.push({ a: ctr, b: best.v, w: sw, net: c.name }); emit(c.name, [ctr, best.v], sw, true)
    }
  }
  if (failed.length) console.log("no plane via found for", failed)

  const names = (net: string) => [net, ...extra.filter((e) => e.parent === net).map((e) => e.name)]
  const flat = (o: any) => ({ ...o, layers: o.layers.filter((l: string) => l === "top" || l === "bottom"), connectedTo: [...(o.connectedTo ?? []), ...extra.filter((e) => o.connectedTo?.includes(e.parent)).map((e) => e.name)] })
  const input = {
    ...srj, layerCount: 2, allowViaInPad: false, minTraceToPadEdgeClearance: 0.13, minViaEdgeToPadEdgeClearance: 0.13, defaultObstacleMargin: tune.margin, minViaPadDiameter: tune.via, minViaDiameter: tune.via, min_via_pad_diameter: tune.via, nominalTraceWidth: DEFAULT_WIDTH,
    minViaHoleEdgeToViaHoleEdgeClearance: VIA - HOLE + CLR, traces: undefined,
    bounds: { minX: srj.bounds.minX + 0.4, maxX: srj.bounds.maxX - 0.4, minY: srj.bounds.minY + 0.4, maxY: srj.bounds.maxY - 0.4 },
    obstacles: [
      ...srj.obstacles.map(flat).filter((o: any) => o.layers.length),
      ...vias.map((v) => ({ type: "oval", layers: ["top", "bottom"], center: { x: v.x, y: v.y }, width: VIA, height: VIA, connectedTo: names(v.net) })),
      ...stubs.map((s) => { // stubs as a chain of small squares, good for any angle
        const n = Math.ceil(Math.hypot(s.b.x - s.a.x, s.b.y - s.a.y) / 0.2)
        return Array.from({ length: n }, (_, i) => ({ type: "rect", layers: ["top"], center: { x: s.a.x + ((s.b.x - s.a.x) * (i + 0.5)) / n, y: s.a.y + ((s.b.y - s.a.y) * (i + 0.5)) / n }, width: s.w, height: s.w, connectedTo: names(s.net) }))
      }).flat(),
    ],
    connections: [
      ...extra.map(({ parent, ...e }) => e),
      ...conns.filter((c) => !planes.includes(c) && !done.has(c.name)).map((c) => ({ ...c, nominalTraceWidth: WIDTH[nameOf(c)] ?? DEFAULT_WIDTH, width: 0.15 })),
    ],
  }
  const solver = new AutoroutingPipelineSolver(input as any, { effort: tune.effort } as any)
  const t0 = Date.now()
  solver.solve()
  console.log(`autorouter: solved=${solver.solved} failed=${solver.failed} ${solver.error ?? ""} ${((Date.now() - t0) / 1000).toFixed(1)}s`)
  const parentOf = Object.fromEntries(extra.map((e) => [e.name, e.parent]))
  const solved = (solver.solved ? solver.getOutputSimplifiedPcbTraces() : []).map((t: any) => {
    const k = Object.keys(parentOf).find((n) => t.connection_name === n || t.connection_name?.startsWith(n + "_") || t.source_trace_id === n)
    const net = k ? parentOf[k] : conns.find((c) => t.connection_name === c.name || t.connection_name?.startsWith(c.name + "_"))?.name
    const route = t.route.map((p: any) => (p.route_type === "via" ? { ...p, via_diameter: VIA, via_hole_diameter: HOLE } : p))
    return { ...t, route, connection_name: net, source_trace_id: srcTrace[net] }
  })

  // ground stitching where nothing else is
  const segs = [...traces, ...solved].flatMap((t: any) => t.route.slice(1).map((b: any, i: number) => ({ a: t.route[i], b, w: b.width ?? t.route[i].width ?? VIA })))
  const drilled = solved.flatMap((t: any) => t.route.filter((r: any) => r.route_type === "via"))
  const isoY = band[0].center.y
  const gnd = Object.fromEntries(planes.map((c) => [nameOf(c), c.name]))
  for (let x = srj.bounds.minX + 1.5; x < srj.bounds.maxX - 1; x += 3.5) for (let y = srj.bounds.minY + 1.5; y < srj.bounds.maxY - 1; y += 3.5) {
    const net = y > isoY ? gnd.GND_ISO : gnd.GND, p = { x, y }
    if (!viaFree(p, net)) continue
    if (rects.some((r) => rectDist(p, r) < 0.6)) continue
    if (segs.some((s) => ptSeg(p, s.a, s.b) < VIA / 2 + 0.3 + s.w / 2) || drilled.some((v: any) => Math.hypot(v.x - x, v.y - y) < 1)) continue
    vias.push({ ...p, net }); emit(net, [{ x: x - 0.05, y }, p], 0.3, true)
  }
  return [...traces, ...solved]
}

export const boardRouter = (netNames: Record<string, string>, fixed: FixedTracks = {}, cacheFile = join(import.meta.dir, "routes.json")) => async (srj: SimpleRouteJson) => {
  const listeners: Record<string, (e: any) => void> = {}
  const run = () => {
    if (process.env.SRJ_DUMP) { writeFileSync(process.env.SRJ_DUMP, JSON.stringify(srj)); return [] } // placement only, used by scripts/tune.ts
    const key = createHash("sha256").update(JSON.stringify([srj.obstacles, srj.connections, srj.bounds, WIDTH, fixed, readFileSync(join(import.meta.dir, "router.ts"), "utf8")])).digest("hex")
    if (existsSync(cacheFile)) { const c = JSON.parse(readFileSync(cacheFile, "utf8")); if (c.key === key) return c.traces }
    const traces = route(srj, netNames, fixed)
    writeFileSync(cacheFile, JSON.stringify({ key, traces }))
    return traces
  }
  return {
    isRouting: false, on: (e: string, cb: any) => { listeners[e] = cb }, stop() {}, solveSync: run,
    start() { setTimeout(() => { try { listeners.complete?.({ type: "complete", traces: run() }) } catch (error) { console.error(error); listeners.error?.({ type: "error", error }) } }, 0) },
  } as any
}
