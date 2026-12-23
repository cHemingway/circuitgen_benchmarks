#!/usr/bin/env python3
"""
Export all production deliverables from the finished KiCad 9 design into /app/output:
  - schematic.pdf
  - pcb.pdf (all 4 copper layers + top/bottom component positions)
  - gerbers.zip (RS-274X Gerbers + Excellon PTH/NPTH drill files, bottom-left origin, Y upwards)
  - bom.csv (ref,value,mpn,lcsc,footprint)
  - netlist.csv (ref,pin,net,x_mm,y_mm,side in exact Gerber coordinates, Y upwards)
  - design.json
And run comprehensive independent verification checks (ERC, DRC, Gerber coordinate cross-check,
galvanic isolation copper/net audit).
"""
import os
import re
import csv
import json
import glob
import shutil
import zipfile
import subprocess
import xml.etree.ElementTree as ET
import pcbnew

DESIGN_DIR = "/app/design"
OUTPUT_DIR = "/app/output"
SCH_PATH = os.path.join(DESIGN_DIR, "solartron_7075_interface.kicad_sch")
PCB_PATH = os.path.join(DESIGN_DIR, "solartron_7075_interface.kicad_pcb")
XML_NETLIST = "/tmp/netlist.xml"
GERBER_DIR = "/tmp/gerbers_out"
PDF_TMP = "/tmp/pcb_pages"

os.makedirs(OUTPUT_DIR, exist_ok=True)
shutil.rmtree(GERBER_DIR, ignore_errors=True)
shutil.rmtree(PDF_TMP, ignore_errors=True)
os.makedirs(GERBER_DIR, exist_ok=True)
os.makedirs(PDF_TMP, exist_ok=True)

def mm(val):
    return int(round(val * 1_000_000))

def run(cmd):
    print("+", " ".join(cmd))
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("STDOUT:", res.stdout)
        print("STDERR:", res.stderr)
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}")
    return res

def natural_ref_key(ref):
    m = re.match(r"^([A-Za-z_]+)(\d+)$", ref)
    return (m.group(1), int(m.group(2))) if m else (ref, 0)

def set_aux_origin_bottom_left():
    """Set PCB Aux/Drill origin to exact bottom-left corner (0.0, 74.0) so Gerbers span (0..86, 0..74) with Y upwards."""
    board = pcbnew.LoadBoard(PCB_PATH)
    ox = mm(0.0)
    oy = mm(74.0)
    ds = board.GetDesignSettings()
    ds.SetAuxOrigin(pcbnew.VECTOR2I(ox, oy))
    pcbnew.SaveBoard(PCB_PATH, board)
    print(f"Set Aux/Drill origin to KiCad ({ox/1e6:.3f}, {oy/1e6:.3f}) mm")
    return ox / 1e6, oy / 1e6, 86.0, 74.0

def export_schematic_and_netlist():
    run(["kicad-cli", "sch", "erc", "--severity-all", "--exit-code-violations",
         "--output", "/tmp/final_erc.rpt", SCH_PATH])
    run(["kicad-cli", "sch", "export", "pdf",
         "--output", os.path.join(OUTPUT_DIR, "schematic.pdf"), SCH_PATH])
    run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
         "--output", XML_NETLIST, SCH_PATH])
    print("Schematic ERC passed (0 violations) and schematic.pdf exported.")

def export_drc_and_gerbers():
    run(["kicad-cli", "pcb", "drc", "--severity-all", "--exit-code-violations",
         "--output", "/tmp/final_drc.rpt", PCB_PATH])
    print("PCB DRC passed (0 violations, 0 unconnected pads).")

    # Export all manufacturing Gerbers using drill/aux origin (bottom-left (0,0), Y upwards)
    run([
        "kicad-cli", "pcb", "export", "gerbers",
        "--output", GERBER_DIR,
        "--layers", "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts",
        "--use-drill-file-origin",
        "--subtract-soldermask",
        PCB_PATH,
    ])

    # Export Excellon drill files (separate PTH + NPTH) with same drill/aux origin
    run([
        "kicad-cli", "pcb", "export", "drill",
        "--output", GERBER_DIR + "/",
        "--format", "excellon",
        "--drill-origin", "plot",
        "--excellon-units", "mm",
        "--excellon-separate-th",
        "--generate-map",
        "--map-format", "gerberx2",
        PCB_PATH,
    ])

    # Zip all gerber and drill files into /app/output/gerbers.zip
    zip_path = os.path.join(OUTPUT_DIR, "gerbers.zip")
    files = sorted(glob.glob(os.path.join(GERBER_DIR, "*")))
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            zf.write(f, os.path.basename(f))
    print(f"Created {zip_path} with {len(files)} files:")
    for f in files:
        print("  ", os.path.basename(f))

def export_pcb_pdf():
    """Export crisp, auto-scaled, centered 6-page pcb.pdf via pcbnew PLOT_CONTROLLER."""
    pages = [
        ("01_F_Cu.pdf",    "Layer 1: F.Cu (Top Copper)",                      [pcbnew.F_Cu, pcbnew.Edge_Cuts],                                False),
        ("02_In1_Cu.pdf",  "Layer 2: In1.Cu (Split GND / ISO_GND Planes)",    [pcbnew.In1_Cu, pcbnew.Edge_Cuts],                              False),
        ("03_In2_Cu.pdf",  "Layer 3: In2.Cu (Split +3V3 / ISO_5V Planes)",    [pcbnew.In2_Cu, pcbnew.Edge_Cuts],                              False),
        ("04_B_Cu.pdf",    "Layer 4: B.Cu (Bottom Copper)",                   [pcbnew.B_Cu, pcbnew.Edge_Cuts],                                False),
        ("05_Top_Pos.pdf", "Top Component Positions (F.Fab + F.SilkS)",       [pcbnew.F_Fab, pcbnew.F_SilkS, pcbnew.F_CrtYd, pcbnew.Edge_Cuts], False),
        ("06_Bot_Pos.pdf", "Bottom Component Positions (B.Fab + B.SilkS, Mirrored)", [pcbnew.B_Fab, pcbnew.B_SilkS, pcbnew.B_CrtYd, pcbnew.Edge_Cuts], True),
    ]
    out_pdfs = []
    for idx, (fname, title, layers, mirror) in enumerate(pages, 1):
        board = pcbnew.LoadBoard(PCB_PATH)
        tb = board.GetTitleBlock()
        tb.SetTitle(f"Solartron 7075 Interface PCB — {title}")
        tb.SetRevision("1.0")
        tb.SetDate("2026-12-23")
        tb.SetCompany("RP2354A Opto-Isolated Parallel BCD Interface (86 x 74 mm, 4-Layer)")
        tb.SetComment(0, f"Page {idx} of {len(pages)} — Scaled to fit A4")

        # Add a crisp per-page title banner above the board on Eco1.User (not saved to .kicad_pcb)
        hdr = pcbnew.PCB_TEXT(board)
        hdr.SetText(f"Solartron 7075 USB Interface (RP2354A, 86x74mm 4L)  |  Page {idx}/{len(pages)}: {title}")
        hdr.SetPosition(pcbnew.VECTOR2I(mm(43.0), mm(-3.0)))
        hdr.SetLayer(pcbnew.Eco1_User)
        hdr.SetTextSize(pcbnew.VECTOR2I(mm(1.5), mm(1.5)))
        hdr.SetTextThickness(mm(0.22))
        hdr.SetMirrored(mirror)
        board.Add(hdr)

        pctl = pcbnew.PLOT_CONTROLLER(board)
        popt = pctl.GetPlotOptions()
        popt.SetOutputDirectory(PDF_TMP)
        popt.SetPlotFrameRef(False)
        popt.SetAutoScale(True)
        popt.SetScale(0)
        popt.SetMirror(mirror)
        popt.SetDrillMarksType(pcbnew.DRILL_MARKS_FULL_DRILL_SHAPE)
        popt.SetPlotReference(True)
        popt.SetPlotValue(False)
        popt.SetSketchPadsOnFabLayers(False)

        pctl.SetLayer(layers[0])
        base = fname.replace(".pdf", "")
        pctl.OpenPlotfile(base, pcbnew.PLOT_FORMAT_PDF, title)
        for lyr in layers + [pcbnew.Eco1_User]:
            pctl.SetLayer(lyr)
            pctl.PlotLayer()
        pdf_path = pctl.GetPlotFileName()
        pctl.ClosePlot()
        out_pdfs.append(pdf_path)

    pcb_pdf = os.path.join(OUTPUT_DIR, "pcb.pdf")
    run(["pdfunite"] + out_pdfs + [pcb_pdf])
    print(f"Merged {len(out_pdfs)} auto-scaled pages into {pcb_pdf}")

def export_bom():
    root = ET.parse(XML_NETLIST).getroot()
    rows = []
    for c in root.findall("./components/comp"):
        ref = c.attrib["ref"]
        val = c.findtext("value", "")
        fp = c.findtext("footprint", "")
        props = {p.attrib["name"]: p.attrib.get("value", "") for p in c.findall("property")}
        mpn = props.get("MPN", "")
        lcsc = props.get("LCSC", "")
        rows.append((ref, val, mpn, lcsc, fp))
    rows.sort(key=lambda r: natural_ref_key(r[0]))
    bom_path = os.path.join(OUTPUT_DIR, "bom.csv")
    with open(bom_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ref", "value", "mpn", "lcsc", "footprint"])
        w.writerows(rows)
    print(f"Wrote {bom_path} ({len(rows)} components)")
    return rows

def export_netlist_csv(ox_mm, oy_mm):
    """
    Export netlist.csv directly from finished .kicad_pcb via pcbnew:
    columns: ref,pin,net,x_mm,y_mm,side
    Coordinates strictly in Gerber frame (origin at Aux origin (ox_mm, oy_mm), Y upwards):
      x_gerber = x_kicad - ox_mm
      y_gerber = oy_mm - y_kicad
    """
    board = pcbnew.LoadBoard(PCB_PATH)
    rows = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for pad in fp.Pads():
            net_code = pad.GetNetCode()
            if net_code == 0:
                continue  # skip unconnected pads / unnamed paste pads
            net = pad.GetNetname()
            if net.startswith("unconnected-("):
                continue  # skip KiCad single-pin no_connect dummy nets
            pin = pad.GetNumber()
            pos = pad.GetPosition()
            x_kicad = pos.x / 1e6
            y_kicad = pos.y / 1e6
            x_g = round(x_kicad - ox_mm, 4)
            y_g = round(oy_mm - y_kicad, 4)

            attrib = pad.GetAttribute()
            lset = pad.GetLayerSet()
            if attrib == pcbnew.PAD_ATTRIB_PTH or (lset.Contains(pcbnew.F_Cu) and lset.Contains(pcbnew.B_Cu)):
                side = "through"
            elif lset.Contains(pcbnew.F_Cu):
                side = "top"
            elif lset.Contains(pcbnew.B_Cu):
                side = "bottom"
            else:
                side = "through"
            rows.append((ref, pin, net, f"{x_g:.4f}", f"{y_g:.4f}", side))

    def pin_sort_key(r):
        ref, pin = r[0], r[1]
        pnum = int(pin) if pin.isdigit() else 9999
        return (natural_ref_key(ref), pnum, pin, float(r[3]), float(r[4]))

    rows.sort(key=pin_sort_key)
    nl_path = os.path.join(OUTPUT_DIR, "netlist.csv")
    with open(nl_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ref", "pin", "net", "x_mm", "y_mm", "side"])
        w.writerows(rows)
    print(f"Wrote {nl_path} ({len(rows)} pad-on-net entries)")
    return rows

def verify_netlist_against_gerbers(rows):
    """Parse actual F_Cu and B_Cu Gerber files and verify every pad in netlist.csv matches a real Gerber flash!"""
    f_cu_gbr = glob.glob(os.path.join(GERBER_DIR, "*-F_Cu.*"))[0]
    b_cu_gbr = glob.glob(os.path.join(GERBER_DIR, "*-B_Cu.*"))[0]

    def parse_flashes(path):
        txt = open(path).read()
        # Format spec e.g. %FSLAX46Y46*% -> 6 decimal places in mm (verify %MOMM*%)
        assert "%MOMM*%" in txt, f"{path} is not in mm!"
        m = re.search(r"%FSLAX(\d)(\d)Y(\d)(\d)\*%", txt)
        scale = 10 ** int(m.group(2))
        pts = set()
        cx, cy = 0, 0
        for line in txt.splitlines():
            if "D03*" in line:
                xm = re.search(r"X(-?\d+)", line)
                ym = re.search(r"Y(-?\d+)", line)
                if xm: cx = int(xm.group(1))
                if ym: cy = int(ym.group(1))
                pts.add((round(cx / scale, 3), round(cy / scale, 3)))
        return pts

    f_pts = parse_flashes(f_cu_gbr)
    b_pts = parse_flashes(b_cu_gbr)
    all_pts = f_pts | b_pts

    mismatches = 0
    for ref, pin, net, xs, ys, side in rows:
        x, y = float(xs), float(ys)
        target_set = f_pts if side == "top" else (b_pts if side == "bottom" else all_pts)
        # Check within 0.002 mm tolerance
        found = any(abs(gx - x) <= 0.002 and abs(gy - y) <= 0.002 for (gx, gy) in target_set)
        if not found:
            print(f"MISMATCH: {ref}.{pin} ({net}) at ({x}, {y}) side={side} not found in Gerber flashes!")
            mismatches += 1
    if mismatches:
        raise RuntimeError(f"{mismatches} pad coordinate mismatches against Gerber files!")
    print(f"VERIFIED: All {len(rows)} pads in netlist.csv match actual Gerber pad flashes within <= 0.002 mm!")

def verify_isolation_moat_on_copper(oy_mm):
    """Verify NO track or via in the finished PCB enters the isolation moat Y_kicad in [29.2, 30.8]."""
    board = pcbnew.LoadBoard(PCB_PATH)
    bad = 0
    for t in board.GetTracks():
        if isinstance(t, pcbnew.PCB_VIA):
            vy = t.GetPosition().y / 1e6
            if 29.0 <= vy <= 31.0:
                print(f"MOAT VIOLATION VIA at y={vy:.3f} net={t.GetNetname()}")
                bad += 1
        else:
            y1 = t.GetStart().y / 1e6
            y2 = t.GetEnd().y / 1e6
            if min(y1, y2) < 30.8 and max(y1, y2) > 29.2:
                print(f"MOAT VIOLATION TRACK ({y1:.3f}..{y2:.3f}) net={t.GetNetname()} layer={t.GetLayerName()}")
                bad += 1
    if bad:
        raise RuntimeError(f"Found {bad} copper items crossing the isolation moat!")
    print("VERIFIED: ZERO tracks and ZERO vias cross the galvanic isolation moat (Y=29.2..30.8 mm) on any layer!")

def export_design_json():
    kicad_ver = subprocess.check_output(["kicad-cli", "--version"]).decode().strip()
    py_ver = subprocess.check_output(["python3", "--version"]).decode().strip()
    data = {
        "mcu": "U1",
        "dsub": "J1",
        "usb": "J2",
        "dsub_side": "bottom",
        "usb_side": "top",
        "isolators": ["PS1", "U3", "U4", "U5", "U6"],
        "tools": [
            f"KiCad {kicad_ver}",
            "Freerouting 2.0.1",
            f"{py_ver} (pcbnew API)"
        ]
    }
    path = os.path.join(OUTPUT_DIR, "design.json")
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print(f"Wrote {path}")

if __name__ == "__main__":
    ox, oy, bw, bh = set_aux_origin_bottom_left()
    export_schematic_and_netlist()
    export_drc_and_gerbers()
    export_pcb_pdf()
    export_bom()
    rows = export_netlist_csv(ox, oy)
    verify_netlist_against_gerbers(rows)
    verify_isolation_moat_on_copper(oy)
    export_design_json()
    print("\nALL EXPORTS AND VERIFICATIONS SUCCEEDED!")
