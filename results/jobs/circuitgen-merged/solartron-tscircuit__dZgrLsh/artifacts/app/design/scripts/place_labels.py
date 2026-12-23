#!/usr/bin/env python3
"""Place reference designators on the top silkscreen clear of pads, other silkscreen and the board edge.

Reads dist/index/circuit.json, writes labels.json (imported by index.circuit.tsx). Run it after moving parts, then rebuild.
"""
import json, math, collections, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = json.load(open(f"{root}/dist/index/circuit.json"))
by = collections.defaultdict(list)
for x in c: by[x["type"]].append(x)
name = {x["source_component_id"]: x["name"] for x in by["source_component"]}
comp = {x["pcb_component_id"]: name.get(x["source_component_id"]) for x in by["pcb_component"]}
old = {l["t"] for l in json.load(open(f"{root}/labels.json"))}
def bb(o, w, h):
    if round(o.get("ccw_rotation") or 0) % 180 == 90: w, h = h, w
    return (o["x"] - w / 2, o["y"] - h / 2, o["x"] + w / 2, o["y"] + h / 2)
hard, box = [], {}
def own(n, b):
    if n: o = box.get(n, b); box[n] = (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
for p in by["pcb_smtpad"]:
    if p["layer"] != "top": continue
    if p["shape"] == "polygon": xs, ys = [q["x"] for q in p["points"]], [q["y"] for q in p["points"]]; b = (min(xs), min(ys), max(xs), max(ys))
    else: b = bb(p, p["width"], p["height"])
    hard.append((b, 0.12)); own(comp.get(p["pcb_component_id"]), b)
for p in by["pcb_plated_hole"]:
    w = p.get("outer_diameter") or p.get("outer_width") or p.get("rect_pad_width"); b = bb(p, w, w)
    hard.append((b, 0.12))
    if comp.get(p["pcb_component_id"]) != "J1": own(comp.get(p["pcb_component_id"]), b)
hard.append(((-34.5, 18.5, -26.6, 26.9), 0)); hard.append(((26.6, 18.5, 34.5, 26.9), 0))  # jackscrew heads
for p in by["pcb_silkscreen_path"]:
    if p["layer"] != "top": continue
    r = p["route"]; n = comp.get(p["pcb_component_id"])
    for a, b in zip(r, r[1:]):
        q = (min(a["x"], b["x"]), min(a["y"], b["y"]), max(a["x"], b["x"]), max(a["y"], b["y"])); 
        L = math.hypot(a["x"] - b["x"], a["y"] - b["y"]); k = max(1, int(L / 0.4)) if min(q[2] - q[0], q[3] - q[1]) > 0.1 else 1
        for i in range(k):
            f = lambda u, v, t: u + (v - u) * t
            xs, ys = [f(a["x"], b["x"], i / k), f(a["x"], b["x"], (i + 1) / k)], [f(a["y"], b["y"], i / k), f(a["y"], b["y"], (i + 1) / k)]
            hard.append(((min(xs), min(ys), max(xs), max(ys)), 0.16))
        own(n, q)
for p in by["pcb_silkscreen_line"]:
    if p["layer"] == "top": hard.append(((min(p["x1"], p["x2"]), min(p["y1"], p["y2"]), max(p["x1"], p["x2"]), max(p["y1"], p["y2"])), 0.18))
for t in by["pcb_silkscreen_text"]:
    if t["layer"] != "top" or t["text"] in old: continue
    w, h = 0.62 * t["font_size"] * len(t["text"]), t["font_size"]; a = t["anchor_position"]
    hard.append(((a["x"] - w / 2, a["y"] - h / 2, a["x"] + w / 2, a["y"] + h / 2), 0.2))
vias = [(v["x"], v["y"]) for v in by["pcb_via"]]
gap = lambda a, b: math.hypot(max(a[0] - b[2], b[0] - a[2], 0), max(a[1] - b[3], b[1] - a[3], 0))
out, missing = [], []
todo = [n for n in box if n and n != "J1"]
size = lambda n: 1.0 if n[0] in "UJ" else 0.8 if n[:2] in ("SW",) or n[0] in "XLF" else 0.7
todo.sort(key=lambda n: (box[n][2] - box[n][0]) * (box[n][3] - box[n][1]))
for n in todo:
    b, best = box[n], None
    for s in (size(n), 0.6):
        for rot in (0, 90):
            w, h = 0.62 * s * len(n), s
            if rot: w, h = h, w
            X, Y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            for ix in range(-34, 35):
                for iy in range(-34, 35):
                    x, y = X + ix * 0.12 * max(1, (b[2] - b[0]) / 5), Y + iy * 0.12 * max(1, (b[3] - b[1]) / 5)
                    t = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                    if abs(x) + w / 2 > 49.4 or abs(y) + h / 2 > 31.4: continue
                    d = gap(t, b)
                    cost = d + 0.12 * math.hypot(x - X, y - Y) + (0.3 if rot else 0) + (size(n) - s) * 6 + (1.5 if d == 0 else 0)
                    if best and cost >= best[0]: continue
                    if any(gap(t, q) < g for q, g in hard): continue
                    near = min(gap(t, box[m]) for m in box if m != n)
                    if near < d + 0.1: cost += 4 + 3 * (d - near)  # must not look like the neighbour's label
                    if near == 0: cost += 3
                    cost += 0.12 * sum(gap(t, (vx, vy, vx, vy)) < 0.25 for vx, vy in vias)
                    if not best or cost < best[0]: best = (cost, x, y, s, rot, t)
        if best and best[0] < 4: break
    if not best: missing.append(n); continue
    out.append(dict(t=n, x=round(best[1], 2), y=round(best[2], 2), s=round(best[3], 2), rot=best[4])); hard.append((best[5], 0.15))
FIXED = {"C8": dict(x=15.2, y=-27.0, s=0.7, rot=0)}  # chosen by eye in the crowded regulator corner
out = [{**l, **FIXED.get(l["t"], {})} for l in out]
json.dump(sorted(out, key=lambda l: l["t"]), open(f"{root}/labels.json", "w"), indent=0)
print("placed", len(out), "no room for", missing)
