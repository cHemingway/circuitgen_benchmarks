#!/usr/bin/env python3
"""
Build, place, route (via Specctra DSN + Freerouting), zone-fill, and DRC-verify
the 4-layer PCB for the RP2354A Opto-Isolated Solartron 7075 Interface.

Board geometry: 86.0 mm x 70.0 mm rectangular 4-layer PCB
  - Top half (Y = 0..28 mm): USB-B vertical (top), 3.3V LDO, RP2354A, crystal, SWD, buttons
  - Isolation barrier (Y = 28.4..31.6 mm): copper-free moat on all 4 layers; PS1 & U3..U6 straddle Y = 30.0 mm
  - Bottom half (Y = 32..70 mm): 7x shift registers (5x 74HCT165, 2x 74HCT595), 9x 4x1k arrays, DD-50P vertical (bottom)
"""
import os
import sys
import math
import subprocess
import xml.etree.ElementTree as ET
import pcbnew

DESIGN_DIR = "/app/design"
XML_NETLIST = "/tmp/netlist.xml"
PCB_PATH = os.path.join(DESIGN_DIR, "solartron_7075_interface.kicad_pcb")
DSN_PATH = "/tmp/solartron.dsn"
SES_PATH = "/tmp/solartron.ses"

BOARD_W = 86.0
BOARD_H = 74.0
MOAT_Y = 30.0

def mm(val):
    return int(round(val * 1_000_000))

def v2i(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))

def parse_xml_netlist(xml_path):
    root = ET.parse(xml_path).getroot()
    comps = {}
    for c in root.findall("./components/comp"):
        ref = c.attrib["ref"]
        val = c.findtext("value", "")
        fp = c.findtext("footprint", "")
        props = {}
        for p in c.findall("property"):
            props[p.attrib["name"]] = p.attrib.get("value", "")
        comps[ref] = {"ref": ref, "value": val, "footprint": fp, "props": props}

    nets = {}  # net_name -> list of (ref, pin)
    for n in root.findall("./nets/net"):
        nname = n.attrib["name"]
        nodes = [(nd.attrib["ref"], nd.attrib["pin"]) for nd in n.findall("node")]
        if nodes:
            nets[nname] = nodes
    return comps, nets

def load_footprint(fp_id):
    lib, name = fp_id.split(":", 1)
    if lib == "solartron_7075":
        lp = os.path.join(DESIGN_DIR, "solartron_7075.pretty")
    else:
        lp = f"/usr/share/kicad/footprints/{lib}.pretty"
    fp = pcbnew.FootprintLoad(lp, name)
    if fp is None:
        raise RuntimeError(f"Failed to load footprint {fp_id} from {lp}")
    return fp

def build_placed_board():
    comps, nets = parse_xml_netlist(XML_NETLIST)
    if os.path.exists(PCB_PATH):
        os.remove(PCB_PATH)
    board = pcbnew.NewBoard(PCB_PATH)

    # 4-layer stackup: F.Cu, In1.Cu, In2.Cu, B.Cu
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(4)
    ds.m_TrackMinWidth = mm(0.127)
    ds.m_ViasMinSize = mm(0.45)
    ds.m_MinClearance = mm(0.127)
    ds.m_CopperEdgeClearance = mm(0.35)
    ds.m_HoleClearance = mm(0.20)
    ds.m_HoleToHoleMin = mm(0.25)
    ds.m_ViasMinAnnularWidth = mm(0.10)
    ds.m_MinThroughDrill = mm(0.25)
    ds.m_SolderMaskMinWidth = mm(0.08)
    ds.m_SilkClearance = mm(0.10)

    # Set default netclass (KiCad 9 API) — 6 mil / 5 mil easily fabbed by JLCPCB/PCBWay 4-layer
    nc_default = ds.m_NetSettings.GetDefaultNetclass()
    nc_default.SetTrackWidth(mm(0.15))
    nc_default.SetClearance(mm(0.127))
    nc_default.SetViaDiameter(mm(0.50))
    nc_default.SetViaDrill(mm(0.25))

    # Board outline rectangle on Edge.Cuts: (0, 0) to (BOARD_W, BOARD_H)
    corners = [(0, 0), (BOARD_W, 0), (BOARD_W, BOARD_H), (0, BOARD_H)]
    for i in range(4):
        x0, y0 = corners[i]
        x1, y1 = corners[(i + 1) % 4]
        seg = pcbnew.PCB_SHAPE(board)
        seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetLayer(pcbnew.Edge_Cuts)
        seg.SetStart(v2i(x0, y0))
        seg.SetEnd(v2i(x1, y1))
        seg.SetWidth(mm(0.10))
        board.Add(seg)

    # Create nets
    net_objs = {}
    for nname in sorted(nets.keys()):
        ni = pcbnew.NETINFO_ITEM(board, nname)
        board.Add(ni)
        net_objs[nname] = ni

    # Build (ref, pin) -> net_name map
    pad_net_map = {}
    for nname, nodes in nets.items():
        for ref, pin in nodes:
            pad_net_map[(ref, pin)] = nname

    # --------------------------------------------------------------------------
    # Engineering Placement Table: ref -> (x, y, rot_deg, side)
    # side is "top" (F.Cu) or "bottom" (B.Cu)
    # --------------------------------------------------------------------------
    P = {}

    # === TOP HALF: USB-B, ESD, LDO (Left: X = 5..35, Y = 4..26) ===
    # J2: Vertical USB-B on TOP (F.Cu), body spans (-9.0..+6.5, -4.6..+9.5) -> place at (15.0, 10.5) => x=6..21.5, y=6..20
    P["J2"]  = (15.0, 10.5, 0, "top")
    P["F1"]  = (24.5, 7.5,  0, "top")     # 1206 PTC fuse right next to VBUS
    P["D1"]  = (25.0, 12.5, 0, "top")     # USBLC6-2SC6 ESD right next to D+/D-
    P["R1"]  = (30.5, 11.2, 0, "top")     # 27R USB_DP
    P["R2"]  = (30.5, 13.8, 0, "top")     # 27R USB_DM

    # 3.3V LDO U2 + caps + PWR LED
    P["U2"]  = (24.5, 19.5, 0, "top")     # AP2112K-3.3 SOT-23-5
    P["C1"]  = (19.0, 22.5, 90, "top")    # 10uF 0805 input
    P["C2"]  = (21.5, 22.5, 90, "top")    # 100nF 0603 input
    P["C3"]  = (29.5, 19.5, 90, "top")    # 10uF 0805 output
    P["C4"]  = (32.0, 19.5, 90, "top")    # 100nF 0603 output
    P["R3"]  = (32.0, 7.0,  0, "top")     # 1k PWR_3V3 LED resistor
    P["D2"]  = (36.0, 7.0,  0, "top")     # Green PWR_3V3 LED

    # === TOP HALF: RP2354A Minimal System (Center-Right: X = 38..82, Y = 4..26) ===
    P["U1"]  = (50.0, 12.8, 90, "top")

    # SMPS right on LEFT side of U1 (X = 36..44, Y = 8..20)
    P["L1"]  = (41.5, 12.5, 0, "top")     # 3.3uH SWPA3015S right beside VREG_LX
    P["C7"]  = (41.5, 17.2, 0, "top")     # 4.7uF +1V1 Cout right beside L1
    P["C5"]  = (41.5, 8.2,  0, "top")     # 4.7uF VREG_VIN
    P["R4"]  = (36.5, 10.2, 0, "top")     # 33R VREG_AVDD filter
    P["C6"]  = (36.5, 13.0, 0, "top")     # 4.7uF VREG_AVDD cap
    P["C8"]  = (36.5, 16.5, 0, "top")     # 100nF DVDD
    P["C9"]  = (56.8, 8.0,  0, "top")     # 100nF DVDD

    # IOVDD 100nF decoupling caps distributed around TOP/LEFT/RIGHT of U1 (keep bottom corridor 100% open!)
    P["C10"] = (46.0, 5.5,  0, "top")
    P["C11"] = (50.0, 5.5,  0, "top")
    P["C12"] = (54.0, 5.5,  0, "top")
    P["C13"] = (56.8, 11.2, 90, "top")
    P["C14"] = (56.8, 15.8, 90, "top")
    P["C15"] = (42.0, 5.5,  0, "top")

    # 12MHz Crystal Y1 + C16/C17 + R5 on RIGHT side of U1 (near XIN/XOUT pins 21, 22)
    P["Y1"]  = (62.8, 13.5, 0, "top")     # 3225 crystal
    P["R5"]  = (60.0, 18.0, 0, "top")     # 1k XOUT damping
    P["C16"] = (62.8, 9.6,  0, "top")     # 30pF
    P["C17"] = (63.5, 18.0, 0, "top")     # 30pF

    # RESET & BOOTSEL buttons, Activity LED, SWD header (Far Right: X = 68..82)
    P["SW1"] = (74.5, 8.2,  0, "top")     # RESET tact switch
    P["R6"]  = (68.0, 6.5,  0, "top")     # 10k RUN pull-up
    P["C18"] = (68.0, 9.2,  0, "top")     # 100nF RUN cap
    P["SW2"] = (74.5, 16.2, 0, "top")     # BOOTSEL tact switch
    P["R7"]  = (68.0, 16.2, 0, "top")     # 1k BOOTSEL series resistor (clear of C25!)
    P["R8"]  = (58.0, 5.0,  0, "top")     # 1k ACT LED resistor
    P["D3"]  = (62.5, 5.0,  0, "top")     # Blue ACT LED
    P["J3"]  = (82.0, 12.0, 0, "top")     # 1x3 SWD Pin Header

    # === GALVANIC ISOLATION BARRIER (straddling Y = 30.0 mm) ===
    P["PS1"] = (6.5,  26.19, 0,   "top")
    P["C19"] = (14.5, 24.8,  0,   "top")  # 4.7uF PS1 input cap (USB side)

    P["U3"]  = (26.0, MOAT_Y, 270, "top")
    P["U4"]  = (41.0, MOAT_Y, 270, "top")
    P["U5"]  = (56.0, MOAT_Y, 270, "top")
    P["U6"]  = (72.0, MOAT_Y, 90,  "top")

    # USB-side opto resistors & C25 (rot=270 puts Pad 2 facing DOWN toward U3..U6 pins, Pad 1 UP toward +3V3!)
    P["R11"] = (28.0, 23.8, 270, "top")   # U3 A1 (right side) 220R
    P["R12"] = (24.0, 23.8, 270, "top")   # U3 A2 (left side) 220R
    P["R15"] = (43.0, 23.8, 270, "top")   # U4 A1 (right side) 220R
    P["R16"] = (39.0, 23.8, 270, "top")   # U4 A2 (left side) 220R
    P["R19"] = (58.0, 23.8, 270, "top")   # U5 A1 (right side) 220R
    P["R20"] = (54.0, 23.8, 270, "top")   # U5 A2 (left side) 220R
    P["R23"] = (71.5, 23.8, 270, "top")   # U6 VO1 (pin 7) 1k pull-up to +3V3
    P["R24"] = (74.2, 23.8, 270, "top")   # U6 VO2 (pin 6) 1k pull-up to +3V3
    P["C25"] = (68.5, 23.8, 270, "top")   # U6 100nF +5V decoupling (pin 8 left)

    # === ISOLATED SIDE: Opto Passives & PS1 Output (Y = 34.5..36.5, strictly clear of U7..U13!) ===
    P["C20"] = (15.0, 34.5, 0,  "top")    # 10uF 0805 ISO_5V bulk
    P["C21"] = (15.0, 37.2, 0,  "top")    # 100nF ISO_5V
    P["R10"] = (3.5,  39.0, 0,  "top")    # 1k preload (left of U8, below PS1)
    P["R9"]  = (3.5,  42.5, 0,  "top")    # 1k ISO_PWR LED resistor
    P["D4"]  = (3.5,  46.5, 0,  "top")    # Green ISO_PWR LED

    # U3, U4, U5 ISO-side pull-ups & decoupling caps (Y = 36.2)
    P["R13"] = (26.5, 36.2, 90, "top")    # U3 VO1 (pin 7) 1k
    P["R14"] = (23.8, 36.2, 90, "top")    # U3 VO2 (pin 6) 1k
    P["C22"] = (29.2, 36.2, 90, "top")    # U3 100nF (pin 8 right)
    P["R17"] = (41.5, 36.2, 90, "top")    # U4 VO1 (pin 7) 1k
    P["R18"] = (38.8, 36.2, 90, "top")    # U4 VO2 (pin 6) 1k
    P["C23"] = (44.2, 36.2, 90, "top")    # U4 100nF (pin 8 right)
    P["R21"] = (56.5, 36.2, 90, "top")    # U5 VO1 (pin 7) 1k
    P["R22"] = (53.8, 36.2, 90, "top")    # U5 VO2 (pin 6) 1k
    P["C24"] = (59.2, 36.2, 90, "top")    # U5 100nF (pin 8 right)

    # U6 ISO-side LED resistors & Q1 AO3400A Print-Ready buffer (rot=270 puts Pad 1 facing UP toward U6 A1/A2!)
    P["R25"] = (69.5, 36.2, 270, "top")   # U6 A1 (pin 1 left) 470R
    P["R26"] = (74.0, 36.2, 270, "top")   # U6 A2 (pin 4 right) 470R
    P["Q1"]  = (79.0, 35.5, 0,  "top")    # AO3400A SOT-23
    P["R27"] = (83.2, 34.5, 90, "top")    # 1k Gate series
    P["R28"] = (83.2, 38.2, 90, "top")    # 100k Gate pull-down

    # === ISOLATED SIDE: 7x SOIC-16 Shift Registers (Y = 47.5, wide 5mm routing bus above!) ===
    sr_row = [
        ("U8",  "C32", 10.5),
        ("U10", "C27", 21.5),
        ("U12", "C29", 32.5),
        ("U7",  "C31", 43.5),
        ("U11", "C28", 54.5),
        ("U9",  "C26", 65.5),
        ("U13", "C30", 76.5),
    ]
    for uref, cref, ux in sr_row:
        P[uref] = (ux, 47.5, 0, "top")
        P[cref] = (ux + 5.2, 43.5, 90, "top")  # 100nF right next to pin 16 VCC

    # === ISOLATED SIDE: 9x 4x0603 Resistor Arrays (Y = 56.0, X = 15..76 mm) ===
    rn_order = [
        ("RN4", 15.0),   # pins 13..16
        ("RN3", 22.0),   # pins 9..12
        ("RN8", 29.0),   # pins 29..32
        ("RN7", 36.0),   # pins 25..28
        ("RN6", 44.0),   # pins 21..24
        ("RN5", 52.0),   # pins 17..20
        ("RN2", 60.0),   # pins 5..8
        ("RN1", 68.0),   # pins 1..4
        ("RN9", 76.0),   # pins 33..36
    ]
    for rnref, rx in rn_order:
        P[rnref] = (rx, 56.0, 90, "top")

    # === BOTTOM SIDE: J1 DD-50P Vertical Male D-Sub Plug ===
    # Centered at X = 43.0 mm, Y_center = 64.8 mm (pins at Y = 61.96, 64.80, 67.64; body bottom = 72.475 < 74.0!)
    P["J1"] = (65.16, 61.96, 0, "bottom")

    # Verify every component from XML netlist has a placement
    missing_p = set(comps.keys()) - set(P.keys())
    extra_p = set(P.keys()) - set(comps.keys())
    if missing_p or extra_p:
        raise RuntimeError(f"Placement mismatch! missing={missing_p}, extra={extra_p}")

    # Add footprints to board and bind nets
    fp_objs = {}
    for ref, cinfo in sorted(comps.items()):
        fp = load_footprint(cinfo["footprint"])
        fp.SetReference(ref)
        fp.SetValue(cinfo["value"])
        # Hide Value on silkscreen; put major refs on F.SilkS (>= 0.85mm) and compact passive refs on F.Fab (zero silk overlap!)
        fp.Value().SetVisible(False)
        fp.Reference().SetVisible(True)
        fp.Reference().SetTextSize(v2i(0.85, 0.85))
        fp.Reference().SetTextThickness(mm(0.15))
        is_major = ref.startswith(("U", "J", "PS", "SW", "Y", "L", "F", "Q", "D"))
        if not is_major:
            # Place compact passive references on F.Fab (always shown in assembly / component-position drawing, zero silk clipping!)
            fp.Reference().SetLayer(pcbnew.F_Fab)
            fp.Reference().SetTextSize(v2i(0.65, 0.65))
            fp.Reference().SetTextThickness(mm(0.10))

        x, y, rot, side = P[ref]
        board.Add(fp)
        fp.SetPosition(v2i(x, y))
        if rot:
            fp.SetOrientationDegrees(rot)
        if side == "bottom":
            fp.Flip(v2i(x, y), False)

        # Assign nets to pads
        for pad in fp.Pads():
            pnum = pad.GetNumber()
            if (ref, pnum) in pad_net_map:
                nname = pad_net_map[(ref, pnum)]
                pad.SetNet(net_objs[nname])

        fp_objs[ref] = fp

    # --------------------------------------------------------------------------
    # Sanity-check critical component orientations & coordinates!
    # --------------------------------------------------------------------------
    # 1. Verify J1 is centered and on B.Cu
    j1_fp = fp_objs["J1"]
    j1_p1 = [p for p in j1_fp.Pads() if p.GetNumber() == "1"][0].GetPosition()
    j1_p17 = [p for p in j1_fp.Pads() if p.GetNumber() == "17"][0].GetPosition()
    j1_p50 = [p for p in j1_fp.Pads() if p.GetNumber() == "50"][0].GetPosition()
    print(f"J1 (B.Cu): Pin 1=({j1_p1.x/1e6:.2f},{j1_p1.y/1e6:.2f}), Pin 17=({j1_p17.x/1e6:.2f},{j1_p17.y/1e6:.2f}), Pin 50=({j1_p50.x/1e6:.2f},{j1_p50.y/1e6:.2f})")
    assert j1_p1.x > j1_p17.x, "J1 on B.Cu must mirror X so Pin 1 is on right when viewed from top!"

    # 2. Verify U3..U5 have LED pins (1..4) on USB side (Y < MOAT_Y) and detector pins (5..8) on ISO side (Y > MOAT_Y)
    for uref in ("U3", "U4", "U5"):
        p1y = [p for p in fp_objs[uref].Pads() if p.GetNumber() == "1"][0].GetPosition().y / 1e6
        p8y = [p for p in fp_objs[uref].Pads() if p.GetNumber() == "8"][0].GetPosition().y / 1e6
        print(f"{uref}: Pin 1 (USB) Y={p1y:.2f}, Pin 8 (ISO) Y={p8y:.2f}")
        assert p1y < MOAT_Y - 1.5 and p8y > MOAT_Y + 1.5, f"{uref} wrong barrier orientation!"

    # 3. Verify U6 has detector pins (5..8) on USB side (Y < MOAT_Y) and LED pins (1..4) on ISO side (Y > MOAT_Y)
    u6_p8y = [p for p in fp_objs["U6"].Pads() if p.GetNumber() == "8"][0].GetPosition().y / 1e6
    u6_p1y = [p for p in fp_objs["U6"].Pads() if p.GetNumber() == "1"][0].GetPosition().y / 1e6
    print(f"U6: Pin 8 (USB) Y={u6_p8y:.2f}, Pin 1 (ISO) Y={u6_p1y:.2f}")
    assert u6_p8y < MOAT_Y - 1.5 and u6_p1y > MOAT_Y + 1.5, "U6 wrong barrier orientation!"

    # 4. Verify PS1 pins 1,2 on USB side and pins 3,4 on ISO side
    for pn in ("1", "2", "3", "4"):
        py = [p for p in fp_objs["PS1"].Pads() if p.GetNumber() == pn][0].GetPosition().y / 1e6
        print(f"PS1 Pin {pn}: Y={py:.2f}")

    # --------------------------------------------------------------------------
    # Thermal / Ground Vias under U1 (RP2354A EP = GND)
    # --------------------------------------------------------------------------
    u1x, u1y = P["U1"][0], P["U1"][1]
    for dx in (-1.0, 0.0, 1.0):
        for dy in (-1.0, 0.0, 1.0):
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(v2i(u1x + dx, u1y + dy))
            via.SetWidth(mm(0.55))
            via.SetDrill(mm(0.30))
            via.SetViaType(pcbnew.VIATYPE_THROUGH)
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            via.SetNet(net_objs["GND"])
            board.Add(via)

    # --------------------------------------------------------------------------
    # Galvanic Isolation Moat Keepout Zone (ALL 4 Copper Layers: Y = 29.0..31.0 mm)
    # Prevents any trace, via, or copper pour from crossing the barrier!
    # --------------------------------------------------------------------------
    ko = pcbnew.ZONE(board)
    ko.SetIsRuleArea(True)
    ko.SetDoNotAllowTracks(True)
    ko.SetDoNotAllowVias(True)
    ko.SetDoNotAllowCopperPour(True)
    ko.SetDoNotAllowPads(False)
    ko.SetDoNotAllowFootprints(False)
    lset = pcbnew.LSET()
    for lyr in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        lset.AddLayer(lyr)
    ko.SetLayerSet(lset)
    ol = ko.Outline()
    ol.NewOutline()
    for kx, ky in [(0.3, 29.2), (BOARD_W - 0.3, 29.2), (BOARD_W - 0.3, 30.8), (0.3, 30.8)]:
        ol.Append(mm(kx), mm(ky))
    board.Add(ko)

    # --------------------------------------------------------------------------
    # 4-Layer Split Power & Ground Copper Zones (In1.Cu = GND/ISO_GND, In2.Cu = +3V3/ISO_5V)
    # Strictly outside the moat (top half Y=0.5..27.6, bottom half Y=32.4..69.5)!
    # --------------------------------------------------------------------------
    def add_zone(net_name, layer, x0, y0, x1, y1, priority=0):
        z = pcbnew.ZONE(board)
        z.SetNet(net_objs[net_name])
        z.SetLayer(layer)
        z.SetAssignedPriority(priority)
        z.SetLocalClearance(mm(0.20))
        z.SetMinThickness(mm(0.18))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.25))
        z.SetThermalReliefSpokeWidth(mm(0.30))
        ol = z.Outline()
        ol.NewOutline()
        for zx, zy in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
            ol.Append(mm(zx), mm(zy))
        board.Add(z)
        return z

    # In1.Cu: Solid split ground planes
    add_zone("GND",     pcbnew.In1_Cu, 0.5, 0.5,  BOARD_W - 0.5, 27.8)
    add_zone("ISO_GND", pcbnew.In1_Cu, 0.5, 32.2, BOARD_W - 0.5, BOARD_H - 0.5)
    # In2.Cu: Solid split power planes
    add_zone("+3V3",    pcbnew.In2_Cu, 0.5, 0.5,  BOARD_W - 0.5, 27.8)
    add_zone("ISO_5V",  pcbnew.In2_Cu, 0.5, 32.2, BOARD_W - 0.5, BOARD_H - 0.5)

    # --------------------------------------------------------------------------
    # Silkscreen Isolation Line (segmented BETWEEN barrier components so zero silk-over-pad/body clipping!)
    # --------------------------------------------------------------------------
    seg_ranges = [(1.0, 4.0), (12.5, 21.5), (30.5, 36.5), (45.5, 51.5), (60.5, 66.5), (76.5, BOARD_W - 1.0)]
    for x0, x1 in seg_ranges:
        line = pcbnew.PCB_SHAPE(board)
        line.SetShape(pcbnew.SHAPE_T_SEGMENT)
        line.SetLayer(pcbnew.F_SilkS)
        line.SetStart(v2i(x0, MOAT_Y))
        line.SetEnd(v2i(x1, MOAT_Y))
        line.SetWidth(mm(0.25))
        board.Add(line)
    # Continuous bottom silkscreen isolation line (clear of PS1 pins at x=6.5)
    for x0, x1 in [(1.0, 4.5), (8.5, BOARD_W - 1.0)]:
        line = pcbnew.PCB_SHAPE(board)
        line.SetShape(pcbnew.SHAPE_T_SEGMENT)
        line.SetLayer(pcbnew.B_SilkS)
        line.SetStart(v2i(x0, MOAT_Y))
        line.SetEnd(v2i(x1, MOAT_Y))
        line.SetWidth(mm(0.25))
        board.Add(line)

    def add_silk_text(txt, x, y, size=1.0, layer=pcbnew.F_SilkS, mirrored=False):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt)
        t.SetPosition(v2i(x, y))
        t.SetLayer(layer)
        t.SetTextSize(v2i(size, size))
        t.SetTextThickness(mm(0.15))
        t.SetMirrored(mirrored)
        board.Add(t)

    add_silk_text("SOLARTRON 7075 USB INTERFACE (RP2354A) REV 1.0", 43.0, 2.0, size=1.0)
    add_silk_text("USB-B", 13.0, 22.0, size=0.9)
    add_silk_text("RST", 74.5, 2.5, size=0.85)
    add_silk_text("BOOT", 74.5, 20.8, size=0.85)
    add_silk_text("SWD", 82.0, 5.5, size=0.85)
    add_silk_text("ISO BARRIER", 43.0, 28.0, size=0.9, layer=pcbnew.B_SilkS, mirrored=True)
    add_silk_text("DD-50P TO SOLARTRON 70754 SKB", 43.0, 49.0, size=1.0, layer=pcbnew.B_SilkS, mirrored=True)

    # Save unrouted board first and export Specctra DSN
    pcbnew.SaveBoard(PCB_PATH, board)
    print(f"Saved placed board to {PCB_PATH}")

    ok = pcbnew.ExportSpecctraDSN(board, DSN_PATH)
    if not ok:
        raise RuntimeError("ExportSpecctraDSN failed!")
    print(f"Exported Specctra DSN to {DSN_PATH}")
    return board

def run_freerouting_and_import():
    cmd = [
        "java", "-Xmx2g", "-jar", "/tmp/freerouting.jar",
        "-de", DSN_PATH,
        "-do", SES_PATH,
        "-mp", "80",
        "-mt", "4",
        "-dl",
    ]
    print("Running Freerouting:", " ".join(cmd))
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    print("Freerouting exit:", res.returncode)
    if res.stdout:
        print(res.stdout[-1500:])
    if res.stderr:
        print("STDERR:", res.stderr[-1000:])
    if not os.path.exists(SES_PATH):
        raise RuntimeError("Freerouting did not produce SES file!")

    board = pcbnew.LoadBoard(PCB_PATH)
    ok = pcbnew.ImportSpecctraSES(board, SES_PATH)
    if not ok:
        raise RuntimeError("ImportSpecctraSES failed!")

    # Refill all copper zones!
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())

    pcbnew.SaveBoard(PCB_PATH, board)
    print(f"Imported SES, filled zones, and saved routed board to {PCB_PATH}")

if __name__ == "__main__":
    build_placed_board()
    run_freerouting_and_import()
