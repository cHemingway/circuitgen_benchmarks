/**
 * Bare-board electrical test on the finished files, independent of tscircuit:
 *   bun scripts/check_output.ts [output directory]
 * Draws the four copper Gerbers at 40 px/mm with gerber-to-svg, finds connected copper, joins the layers at the plated holes of the
 * drill file, then checks opens and shorts against netlist.csv, the isolation band, and the BOM and design.json against the netlist.
 */
import { execFileSync } from "node:child_process"
import { mkdtempSync, readFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { Resvg } from "@resvg/resvg-js"
import gerberToSvg from "gerber-to-svg"

const out = process.argv[2] ?? join(import.meta.dir, "../../output"), dir = mkdtempSync(join(tmpdir(), "check-"))
execFileSync("python3", ["-I", "-c", "import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])", join(out, "gerbers.zip"), dir])
const K = 40, W = 100 * K, H = 64 * K, N = W * H
const LAYERS = ["F_Cu", "In1_Cu", "In2_Cu", "B_Cu"]
let bad = 0
const check = (ok: boolean, what: string) => { console.log(ok ? "PASS" : "FAIL", what); if (!ok) bad++ }
const parent = new Int32Array(N * 4); parent.fill(-1)
const find = (a: number) => { while (parent[a] !== a) { parent[a] = parent[parent[a]]; a = parent[a] } return a }
const join2 = (a: number, b: number) => { a = find(a); b = find(b); if (a !== b) parent[Math.max(a, b)] = Math.min(a, b) }
for (let l = 0; l < 4; l++) {
  const g: any = await new Promise((res, rej) => { const conv = gerberToSvg(readFileSync(join(dir, `${LAYERS[l]}.gbr`), "utf8"), { id: `l${l}` }, (e: any, svg: string) => (e ? rej(e) : res({ svg, viewBox: conv.viewBox, units: conv.units }))) })
  const [vx, vy, vw, vh] = g.viewBox.map((v: number) => (v / 1000) * (g.units === "in" ? 25.4 : 1))
  const inner = g.svg.replace(/width="[^"]*" height="[^"]*"/, `x="${(vx + 50) * K}" y="${(32 - vy - vh) * K}" width="${vw * K}" height="${vh * K}"`).replaceAll("currentColor", "#000")
  const px = new Resvg(`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${W}" height="${H}">${inner}</svg>`).render().pixels
  const o = l * N
  for (let i = 0; i < N; i++) if (px[i * 4 + 3] > 127) { parent[o + i] = o + i; if (i % W && parent[o + i - 1] >= 0) join2(o + i, o + i - 1); if (i >= W && parent[o + i - W] >= 0) join2(o + i, o + i - W) }
}
const at = (x: number, y: number) => Math.floor((32 - y) * K) * W + Math.floor((x + 50) * K)
let tool = 0; const dia: Record<number, number> = {}, holes: [number, number, number][] = []
let malformed = 0
for (const line of readFileSync(join(dir, "drill-L1-L4.drl"), "utf8").split(/\r?\n/)) {
  let m
  if ((m = /^T(\d+)C([\d.]+)/.exec(line))) dia[+m[1]] = +m[2]
  else if ((m = /^T(\d+)$/.exec(line))) tool = +m[1]
  else if ((m = /^X(-?[\d.]+)Y(-?[\d.]+)$/.exec(line))) holes.push([+m[1], +m[2], dia[tool]])
  else if (/^G85|^X/.test(line)) malformed++
}
check(malformed === 0, `drill file has only round holes (${holes.length} holes; ${Object.entries(holes.reduce((a: any, h) => ((a[h[2].toFixed(2)] = (a[h[2].toFixed(2)] ?? 0) + 1), a), {})).map(([d, n]) => `${n} x ${d} mm`).join(", ")})`)
let offCopper = 0, thin = 9
for (const [x, y, d] of holes) {
  const p = at(x, y)
  for (const l of [0, 3]) { // annular ring on the outer layers
    let r = d / 2; ring: for (; r < d / 2 + 0.6; r += 0.0125) for (let a = 0; a < 32; a++) { const q = at(x + r * Math.cos((a * Math.PI) / 16), y + r * Math.sin((a * Math.PI) / 16)); if (parent[l * N + q] < 0) break ring }
    thin = Math.min(thin, r - d / 2)
  }
  const on = [0, 1, 2, 3].filter((l) => parent[l * N + p] >= 0)
  if (!on.includes(0) || !on.includes(3)) offCopper++
  on.forEach((l) => join2(on[0] * N + p, l * N + p))
}
check(offCopper === 0, "every hole has a pad on both outer layers")
check(thin >= 0.08, `smallest annular ring ${thin.toFixed(3)} mm (measured to about 0.025 mm)`)
const rows = readFileSync(join(out, "netlist.csv"), "utf8").trim().split("\n").slice(1).map((r) => r.split(","))
const byNet: Record<string, Set<number>> = {}, byCopper: Record<number, Set<string>> = {}; let noCopper = 0
for (const [ref, pin, net, x, y, side] of rows) {
  for (const l of side === "through" ? [0, 3] : side === "top" ? [0] : [3]) {
    const i = l * N + at(+x, +y); if (parent[i] < 0) { noCopper++; console.log("  no copper under", ref, pin); continue }
    const c = find(i); (byNet[net] ??= new Set()).add(c); (byCopper[c] ??= new Set()).add(net)
  }
  if (side === "through" && !holes.some((h) => Math.hypot(h[0] - +x, h[1] - +y) < 0.01)) { noCopper++; console.log("  no hole at", ref, pin) }
}
check(noCopper === 0, `all ${rows.length} pads of netlist.csv sit on copper (and on a hole if through)`)
const opens = Object.entries(byNet).filter(([, s]) => s.size > 1).map(([n]) => n), shorts = Object.values(byCopper).filter((s) => s.size > 1).map((s) => [...s].join("+"))
check(opens.length === 0, `no opens in ${Object.keys(byNet).length} nets ${opens}`); check(shorts.length === 0, `no shorts ${shorts}`)
let inBand = 0; for (let l = 0; l < 4; l++) for (let y = -11.97; y < -7.02; y += 0.025) for (let i = at(-50, y), e = i + W; i < e; i++) if (parent[l * N + i] >= 0) inBand++
check(inBand === 0 && !holes.some((h) => h[1] + h[2] / 2 > -12 && h[1] - h[2] / 2 < -7), "5 mm isolation band (y -12 to -7) free of copper and holes on all four layers")
const sideOf = (n: string) => new Set(rows.filter((r) => r[2] === n).map((r) => +r[4] > -9.5))
check(Object.keys(byNet).every((n) => sideOf(n).size === 1), "no net has pads on both sides of the barrier")
const design = JSON.parse(readFileSync(join(out, "design.json"), "utf8")), refs = [...new Set(rows.map((r) => r[0]))]
const bridging = refs.filter((r) => new Set(rows.filter((q) => q[0] === r).map((q) => +q[4] > -9.5)).size === 2).sort()
check(bridging.join() === [...design.isolators].sort().join(), `parts bridging the barrier are exactly design.isolators: ${bridging}`)
const bom = readFileSync(join(out, "bom.csv"), "utf8").trim().split("\n").slice(1), bomRefs = bom.map((l) => l.split(",")[0])
check(new Set(bomRefs).size === bomRefs.length && refs.every((r) => bomRefs.includes(r)) && bomRefs.length === refs.length, `BOM lists each of the ${refs.length} parts once`)
check(bom.every((l) => /,C\d+,[^,]*$/.test(l)), "every BOM line has an LCSC number")
const pins = rows.filter((r) => r[0] === design.dsub).map((r) => +r[1]).sort((a, b) => a - b)
check(pins.length === 50 && pins.every((p, i) => p === i + 1), "D-sub pins 1 to 50 are all on nets")
console.log(bad ? `${bad} checks FAILED` : "all checks passed"); process.exit(bad ? 1 : 0)
