#!/usr/bin/env python3
"""
Generate the complete KiCad 9 project, custom libraries, and 3-sheet schematic
for the RP2354A Opto-Isolated Solartron 7075 Parallel BCD Interface.
"""
import os
import re
import uuid
import math
import json

DESIGN_DIR = "/app/design"
os.makedirs(DESIGN_DIR, exist_ok=True)
os.makedirs(os.path.join(DESIGN_DIR, "solartron_7075.pretty"), exist_ok=True)

def uid():
    return str(uuid.uuid4())

# ==============================================================================
# 1. Custom Footprint: DD-50P Vertical Male D-Sub (Amphenol DD50P364TXLF)
# ==============================================================================
def write_dd50p_footprint():
    """
    Standard Shell Size D (DD-50P) 50-pin 3-row vertical through-hole male plug.
    Defined on F.Cu (top view looking into mating face, wide 17-pin row 1..17 at top).
    When placed on B.Cu (flipped in KiCad), the plug faces downward from the bottom
    of the PCB and mates 1-to-1 with the Solartron 70754 SKB female socket.
    Dimensions:
      - Pitch X = 2.77 mm, Row pitch Y = 2.84 mm
      - Row 1 (pins 1..17):  x = 0..44.32, y = 0.00
      - Row 2 (pins 18..33): x = 1.385..42.935, y = 2.84
      - Row 3 (pins 34..50): x = 0..44.32, y = 5.68
      - Mounting holes (2x NPTH Ø3.2mm for #4-40 jackscrews):
        x = 22.16 +/- 30.555 -> -8.395 and +52.715, y = 2.84 (61.11 mm center-to-center)
    """
    lines = [
        '(footprint "DSUB-50_Pins_Vertical_P2.77x2.84mm_MountingHoles"',
        '\t(version 20241229)',
        '\t(generator "solartron_7075_generator")',
        '\t(layer "F.Cu")',
        '\t(descr "50-pin D-Sub connector (DD-50P), straight/vertical, THT-mount, male pins, 3-row 17-16-17, pitch 2.77x2.84mm, mounting hole pitch 61.11mm, Amphenol DD50P364TXLF")',
        '\t(tags "D-Sub DD-50P DB50 50-pin vertical male straight THT")',
        '\t(property "Reference" "J1" (at 22.16 -7.0 0) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.15))))',
        '\t(property "Value" "DD50P364TXLF" (at 22.16 12.5 0) (layer "F.Fab") (effects (font (size 1.0 1.0) (thickness 0.15))))',
        '\t(attr through_hole)',
    ]

    # Body outline on F.Fab (66.90 mm x 15.35 mm centered at (22.16, 2.84))
    cx, cy = 22.16, 2.84
    bx0, bx1 = cx - 33.45, cx + 33.45   # -11.29 to 55.61
    by0, by1 = cy - 7.675, cy + 7.675   # -4.835 to 10.515

    def fp_rect(x0, y0, x1, y1, layer, width=0.12):
        return (f'\t(fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) '
                f'(stroke (width {width}) (type solid)) (fill none) (layer "{layer}"))')

    def fp_line(x0, y0, x1, y1, layer, width=0.12):
        return (f'\t(fp_line (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) '
                f'(stroke (width {width}) (type solid)) (layer "{layer}"))')

    lines.append(fp_rect(bx0, by0, bx1, by1, "F.Fab", 0.10))
    # Trapezoid D-shell outline on F.Fab (wide on Row 1 y<cy, narrow on Row 3 y>cy)
    lines.append(fp_line(cx - 26.2, cy - 5.2, cx + 26.2, cy - 5.2, "F.Fab", 0.10))
    lines.append(fp_line(cx + 26.2, cy - 5.2, cx + 25.0, cy + 5.2, "F.Fab", 0.10))
    lines.append(fp_line(cx + 25.0, cy + 5.2, cx - 25.0, cy + 5.2, "F.Fab", 0.10))
    lines.append(fp_line(cx - 25.0, cy + 5.2, cx - 26.2, cy - 5.2, "F.Fab", 0.10))

    # Silkscreen outline (outside body by 0.15 mm)
    lines.append(fp_rect(bx0 - 0.15, by0 - 0.15, bx1 + 0.15, by1 + 0.15, "F.SilkS", 0.15))
    # Pin 1 triangle marker on silkscreen
    lines.append(fp_line(0.0, by0 - 0.6, -0.5, by0 - 1.5, "F.SilkS", 0.15))
    lines.append(fp_line(0.0, by0 - 0.6,  0.5, by0 - 1.5, "F.SilkS", 0.15))
    lines.append(fp_line(-0.5, by0 - 1.5, 0.5, by0 - 1.5, "F.SilkS", 0.15))

    # Courtyard (0.5 mm margin around body)
    lines.append(fp_rect(bx0 - 0.5, by0 - 0.5, bx1 + 0.5, by1 + 0.5, "F.CrtYd", 0.05))

    # 2x NPTH mounting holes for #4-40 jackscrews (61.11 mm pitch)
    for mx in (cx - 30.555, cx + 30.555):
        lines.append(f'\t(pad "" np_thru_hole circle (at {mx:.3f} {cy:.3f}) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask"))')

    # 50 signal pins
    # Row 1: pins 1..17 at y=0.00
    for i in range(17):
        p = i + 1
        x = i * 2.77
        shape = "rect" if p == 1 else "circle"
        lines.append(f'\t(pad "{p}" thru_hole {shape} (at {x:.3f} 0.000) (size 1.65 1.65) (drill 1.05) (layers "*.Cu" "*.Mask") (remove_unused_layers no))')
    # Row 2: pins 18..33 at y=2.84
    for i in range(16):
        p = 18 + i
        x = 1.385 + i * 2.77
        lines.append(f'\t(pad "{p}" thru_hole circle (at {x:.3f} 2.840) (size 1.65 1.65) (drill 1.05) (layers "*.Cu" "*.Mask") (remove_unused_layers no))')
    # Row 3: pins 34..50 at y=5.68
    for i in range(17):
        p = 34 + i
        x = i * 2.77
        lines.append(f'\t(pad "{p}" thru_hole circle (at {x:.3f} 5.680) (size 1.65 1.65) (drill 1.05) (layers "*.Cu" "*.Mask") (remove_unused_layers no))')

    lines.append(')')
    path = os.path.join(DESIGN_DIR, "solartron_7075.pretty", "DSUB-50_Pins_Vertical_P2.77x2.84mm_MountingHoles.kicad_mod")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("Wrote", path)


# ==============================================================================
# 2. Custom Symbol Library: DD50P_Vertical, ISO_5V, ISO_GND
# ==============================================================================
SKB_PIN_NAMES = {
    1: "BCD_1E6",
    2: "BCD_8E5",
    3: "BCD_4E5",
    4: "BCD_2E5",
    5: "BCD_1E5",
    6: "BCD_8E4",
    7: "BCD_4E4",
    8: "BCD_2E4",
    9: "BCD_1E4",
    10: "BCD_8E3",
    11: "BCD_4E3",
    12: "BCD_2E3",
    13: "BCD_1E3",
    14: "BCD_8E2",
    15: "BCD_4E2",
    16: "BCD_2E2",
    17: "BCD_1E2",
    18: "BCD_8E1",
    19: "BCD_4E1",
    20: "BCD_2E1",
    21: "BCD_1E1",
    22: "BCD_8E0",
    23: "BCD_4E0",
    24: "BCD_2E0",
    25: "BCD_1E0",
    26: "POL_POS",
    27: "POL_NEG",
    28: "FUNC_OUT_AC",
    29: "FUNC_OUT_OHM",
    30: "RANGE_OUT_4",
    31: "RANGE_OUT_2",
    32: "RANGE_OUT_1",
    33: "PRINT_PULSE",
    34: "PRINT_LEVEL",
    35: "DATA_CAN_CHG",
    36: "OVERLOAD",
    37: "EARTH_0V",
    38: "CMD_LOCKOUT",
    39: "CMD_SMP_CONT",
    40: "CMD_SMP_PLS",
    41: "CMD_RATIO",
    42: "CMD_FUNC_0",
    43: "CMD_FUNC_1",
    44: "CMD_INT_4",
    45: "CMD_INT_2",
    46: "CMD_INT_1",
    47: "CMD_AUTORANGE",
    48: "CMD_RANGE_1",
    49: "CMD_RANGE_2",
    50: "CMD_RANGE_4",
}

def make_dd50p_symbol_body():
    """
    Create DD50P_Vertical symbol:
      - Left side (x = -15.24, ang = 0): pins 1..25 (y = +30.48 down to -30.48, step 2.54)
      - Right side (x = +15.24, ang = 180): pins 26..50 (y = +30.48 down to -30.48, step 2.54)
    """
    lines = [
        '\t(symbol "DD50P_Vertical"',
        '\t\t(pin_names (offset 1.016))',
        '\t\t(exclude_from_sim no)',
        '\t\t(in_bom yes)',
        '\t\t(on_board yes)',
        '\t\t(property "Reference" "J" (at -10.16 34.29 0) (effects (font (size 1.27 1.27)) (justify left)))',
        '\t\t(property "Value" "DD50P_Vertical" (at 10.16 34.29 0) (effects (font (size 1.27 1.27)) (justify right)))',
        '\t\t(property "Footprint" "solartron_7075:DSUB-50_Pins_Vertical_P2.77x2.84mm_MountingHoles" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        '\t\t(property "Datasheet" "https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/c-dd50p364txlf.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        '\t\t(property "Description" "50-pin DD-50P vertical male D-Sub plug for Solartron 70754 Parallel BCD Interface" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        '\t\t(symbol "DD50P_Vertical_0_1"',
        '\t\t\t(rectangle (start -12.7 33.02) (end 12.7 -33.02) (stroke (width 0.254) (type default)) (fill (type background)))',
        '\t\t)',
        '\t\t(symbol "DD50P_Vertical_1_1"',
    ]
    for i in range(25):
        p = i + 1
        y = 30.48 - i * 2.54
        lines.append(f'\t\t\t(pin passive line (at -15.24 {y:.2f} 0) (length 2.54) (name "{SKB_PIN_NAMES[p]}" (effects (font (size 1.016 1.016)))) (number "{p}" (effects (font (size 1.016 1.016)))))')
    for i in range(25):
        p = 26 + i
        y = 30.48 - i * 2.54
        lines.append(f'\t\t\t(pin passive line (at 15.24 {y:.2f} 180) (length 2.54) (name "{SKB_PIN_NAMES[p]}" (effects (font (size 1.016 1.016)))) (number "{p}" (effects (font (size 1.016 1.016)))))')
    lines.append('\t\t)')
    lines.append('\t)')
    return "\n".join(lines)

def make_iso_5v_symbol_body():
    return """\t(symbol "ISO_5V"
\t\t(power)
\t\t(pin_numbers (hide yes))
\t\t(pin_names (offset 0) (hide yes))
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(property "Reference" "#PWR" (at 0 -3.81 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Value" "ISO_5V" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
\t\t(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(symbol "ISO_5V_0_1"
\t\t\t(polyline (pts (xy -0.762 1.27) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))
\t\t\t(polyline (pts (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none)))
\t\t\t(polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))
\t\t)
\t\t(symbol "ISO_5V_1_1"
\t\t\t(pin power_in line (at 0 0 90) (length 0) (hide yes) (name "ISO_5V" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
\t\t)
\t)"""

def make_iso_gnd_symbol_body():
    return """\t(symbol "ISO_GND"
\t\t(power)
\t\t(pin_numbers (hide yes))
\t\t(pin_names (offset 0) (hide yes))
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(property "Reference" "#PWR" (at 0 -6.35 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Value" "ISO_GND" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
\t\t(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(symbol "ISO_GND_0_1"
\t\t\t(polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) (stroke (width 0) (type default)) (fill (type none)))
\t\t)
\t\t(symbol "ISO_GND_1_1"
\t\t\t(pin power_in line (at 0 0 270) (length 0) (hide yes) (name "ISO_GND" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
\t\t)
\t)"""

def write_custom_sym_lib():
    content = (
        '(kicad_symbol_lib\n'
        '\t(version 20241209)\n'
        '\t(generator "solartron_7075_generator")\n'
        + make_dd50p_symbol_body() + '\n'
        + make_iso_5v_symbol_body() + '\n'
        + make_iso_gnd_symbol_body() + '\n'
        ')\n'
    )
    path = os.path.join(DESIGN_DIR, "solartron_7075.kicad_sym")
    with open(path, "w") as f:
        f.write(content)
    print("Wrote", path)

def write_lib_tables_and_project():
    with open(os.path.join(DESIGN_DIR, "sym-lib-table"), "w") as f:
        f.write('(sym_lib_table\n\t(version 7)\n\t(lib (name "solartron_7075")(type "KiCad")(uri "${KIPRJMOD}/solartron_7075.kicad_sym")(options "")(descr "Solartron 7075 interface custom symbols"))\n)\n')
    with open(os.path.join(DESIGN_DIR, "fp-lib-table"), "w") as f:
        f.write('(fp_lib_table\n\t(version 7)\n\t(lib (name "solartron_7075")(type "KiCad")(uri "${KIPRJMOD}/solartron_7075.pretty")(options "")(descr "Solartron 7075 interface custom footprints"))\n)\n')
    pro = {
        "board": {
            "design_settings": {
                "defaults": {
                    "board_outline_line_width": 0.1,
                    "copper_line_width": 0.2,
                    "copper_text_size_h": 1.0,
                    "copper_text_size_v": 1.0,
                    "copper_text_thickness": 0.15,
                    "silk_line_width": 0.12,
                    "silk_text_size_h": 0.8,
                    "silk_text_size_v": 0.8,
                    "silk_text_thickness": 0.15,
                },
                "rules": {
                    "min_clearance": 0.15,
                    "min_copper_edge_clearance": 0.3,
                    "min_hole_clearance": 0.2,
                    "min_hole_to_hole": 0.25,
                    "min_silk_clearance": 0.1,
                    "min_through_hole_diameter": 0.3,
                    "min_track_width": 0.15,
                    "min_via_annular_width": 0.125,
                    "min_via_diameter": 0.55,
                    "solder_mask_clearance": 0.05,
                    "solder_mask_min_width": 0.08,
                }
            }
        },
        "meta": {"filename": "solartron_7075_interface.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {
                    "clearance": 0.15,
                    "name": "Default",
                    "track_width": 0.2,
                    "via_diameter": 0.6,
                    "via_drill": 0.3
                },
                {
                    "clearance": 0.2,
                    "name": "Power",
                    "track_width": 0.4,
                    "via_diameter": 0.7,
                    "via_drill": 0.35
                }
            ],
            "netclass_assignments": {
                "+5V": "Power",
                "+3V3": "Power",
                "+1V1": "Power",
                "GND": "Power",
                "ISO_5V": "Power",
                "ISO_GND": "Power",
                "VBUS_RAW": "Power"
            }
        },
        "schematic": {
            "legacy_lib_dir": "",
            "legacy_lib_list": []
        },
        "sheets": []
    }
    with open(os.path.join(DESIGN_DIR, "solartron_7075_interface.kicad_pro"), "w") as f:
        json.dump(pro, f, indent=2)
    print("Wrote lib tables and project file")


# ==============================================================================
# 3. KiCad Symbol Extractor & Flattener (for embedded lib_symbols)
# ==============================================================================
def _find_balanced_sexp(text, start_idx):
    depth = 0
    in_str = False
    esc = False
    for i in range(start_idx, len(text)):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == '\\':
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    return text[start_idx:i+1]
    raise ValueError("Unbalanced S-expression")

def extract_raw_symbol(lib_path, sym_name):
    txt = open(lib_path, "r").read()
    m = re.search(rf'\t\(symbol "{re.escape(sym_name)}"\s', txt)
    if not m:
        raise KeyError(f"Symbol {sym_name} not found in {lib_path}")
    return _find_balanced_sexp(txt, m.start() + 1)

def flatten_symbol(lib_name, sym_name):
    """Extract symbol from KiCad lib (or custom lib), resolve (extends ...), and rename top symbol to lib_name:sym_name."""
    if lib_name == "solartron_7075":
        lib_path = os.path.join(DESIGN_DIR, "solartron_7075.kicad_sym")
    else:
        lib_path = f"/usr/share/kicad/symbols/{lib_name}.kicad_sym"
    raw = extract_raw_symbol(lib_path, sym_name)
    ext_m = re.search(r'\(extends "([^"]+)"\)', raw)
    if ext_m:
        parent_name = ext_m.group(1)
        parent_raw = extract_raw_symbol(lib_path, parent_name)
        # Recursively handle if parent also extends
        parent_ext = re.search(r'\(extends "([^"]+)"\)', parent_raw)
        if parent_ext:
            raise NotImplementedError("Multi-level extends")
        # Extract child properties
        child_props = {}
        for pm in re.finditer(r'\(property "([^"]+)"', raw):
            prop_sexp = _find_balanced_sexp(raw, pm.start())
            child_props[pm.group(1)] = prop_sexp
        # Replace matching properties in parent (or insert if new), rename top symbol and sub-symbols
        out = parent_raw
        for pname, psexp in child_props.items():
            pm = re.search(rf'\(property "{re.escape(pname)}"', out)
            if pm:
                old_p = _find_balanced_sexp(out, pm.start())
                out = out.replace(old_p, psexp, 1)
            else:
                # Insert before first sub-symbol
                sub_m = re.search(r'\n\t\t\(symbol "', out)
                if sub_m:
                    out = out[:sub_m.start()] + "\n\t\t" + psexp + out[sub_m.start():]
        out = out.replace(f'(symbol "{parent_name}"', f'(symbol "{lib_name}:{sym_name}"', 1)
        out = re.sub(rf'\(symbol "{re.escape(parent_name)}_(\d+_\d+)"', rf'(symbol "{sym_name}_\1"', out)
        return out
    else:
        out = raw.replace(f'(symbol "{sym_name}"', f'(symbol "{lib_name}:{sym_name}"', 1)
        return out

def get_symbol_pins(lib_name, sym_name):
    """Return dict: pin_number -> (px, py) in symbol coords (Y up)."""
    flat = flatten_symbol(lib_name, sym_name)
    pins = {}
    for pm in re.finditer(r'\(pin\s+\S+\s+\S+\s+\(at\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\).*?\(number\s+"([^"]+)"', flat, re.S):
        pins[pm.group(4)] = (float(pm.group(1)), float(pm.group(2)))
    return pins

# ==============================================================================
# 4. Schematic Builder Helper Class
# ==============================================================================
class SchematicBuilder:
    def __init__(self, filename, title, sheet_num, total_sheets, root_uuid, sheet_uuid=None, paper="A3"):
        self.filename = filename
        self.title = title
        self.sheet_num = sheet_num
        self.total_sheets = total_sheets
        self.root_uuid = root_uuid
        self.uuid = sheet_uuid or uid()
        self.paper = paper
        self.used_libs = {}  # lib_id -> flattened sexp
        self.pin_cache = {}  # lib_id -> {pin_num: (px, py)}
        self.items = []
        self.wires = []      # list of ((x1, y1), (x2, y2)) for auto-splitting at junctions/pins
        self.junctions = set()
        self.pin_pts = set()
        self.pwr_counter = 1
        self.bom_entries = []  # for auditing

    def _ensure_lib(self, lib_id):
        if lib_id not in self.used_libs:
            lib_name, sym_name = lib_id.split(":", 1)
            self.used_libs[lib_id] = flatten_symbol(lib_name, sym_name)
            self.pin_cache[lib_id] = get_symbol_pins(lib_name, sym_name)

    def _transform_pin(self, px, py, sx, sy, rot=0, mirror=None):
        """Convert symbol-space (px, py) (Y up) to schematic-space (x, y) (Y down)."""
        x, y = px, py
        if mirror == "x":
            y = -y
        elif mirror == "y":
            x = -x
        rad = math.radians(rot)
        ca = round(math.cos(rad))
        sa = round(math.sin(rad))
        rx = x * ca - y * sa
        ry = x * sa + y * ca
        return (round(sx + rx, 4), round(sy - ry, 4))

    def place(self, lib_id, ref, val, x, y, rot=0, mirror=None, footprint="", mpn="", lcsc="",
              ref_off=(0, -3.5), val_off=(0, 3.5), hide_val=False, in_bom=True):
        self._ensure_lib(lib_id)
        sym_u = uid()
        mir_str = f'\n\t\t(mirror {mirror})' if mirror else ''
        rx, ry = round(x + ref_off[0], 3), round(y + ref_off[1], 3)
        vx, vy = round(x + val_off[0], 3), round(y + val_off[1], 3)
        hv = ' (hide yes)' if hide_val else ''
        hr = ' (hide yes)' if ref.startswith("#") else ''

        # Determine path for instances block
        inst_path = f"/{self.root_uuid}" if self.uuid == self.root_uuid else f"/{self.root_uuid}/{self.uuid}"

        pin_uuids = "\n".join(f'\t\t(pin "{p}" (uuid "{uid()}"))' for p in sorted(self.pin_cache[lib_id].keys()))
        s = f"""\t(symbol
\t\t(lib_id "{lib_id}")
\t\t(at {x:.3f} {y:.3f} {rot}){mir_str}
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom {"yes" if in_bom else "no"})
\t\t(on_board {"yes" if in_bom else "no"})
\t\t(dnp no)
\t\t(uuid "{sym_u}")
\t\t(property "Reference" "{ref}" (at {rx:.3f} {ry:.3f} 0) (effects (font (size 1.27 1.27)){hr}))
\t\t(property "Value" "{val}" (at {vx:.3f} {vy:.3f} 0) (effects (font (size 1.27 1.27)){hv}))
\t\t(property "Footprint" "{footprint}" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Datasheet" "" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "MPN" "{mpn}" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "LCSC" "{lcsc}" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.27 1.27)) (hide yes)))
{pin_uuids}
\t\t(instances
\t\t\t(project "solartron_7075_interface"
\t\t\t\t(path "{inst_path}" (reference "{ref}") (unit 1))
\t\t\t)
\t\t)
\t)"""
        self.items.append(s)
        if in_bom and not ref.startswith("#"):
            self.bom_entries.append((ref, val, mpn, lcsc, footprint))
        # Return dict of schematic pin coordinates
        pin_map = {p: self._transform_pin(px, py, x, y, rot, mirror)
                   for p, (px, py) in self.pin_cache[lib_id].items()}
        for pt in pin_map.values():
            self.pin_pts.add((round(pt[0], 3), round(pt[1], 3)))
        return pin_map

    def pwr(self, net, x, y, rot=0):
        """Place a power symbol at (x, y)."""
        lib_id = f"solartron_7075:{net}" if net in ("ISO_5V", "ISO_GND") else f"power:{net}"
        ref = f"#PWR{self.sheet_num}{self.pwr_counter:03d}"
        self.pwr_counter += 1
        vo = (0, -3.5) if net in ("+5V", "+3V3", "+1V1", "ISO_5V") else (0, 3.8)
        if rot == 180:
            vo = (0, 3.8)
        return self.place(lib_id, ref, net, x, y, rot=rot, val_off=vo, in_bom=False)

    def pwr_flag(self, x, y):
        ref = f"#FLG{self.sheet_num}{self.pwr_counter:03d}"
        self.pwr_counter += 1
        return self.place("power:PWR_FLAG", ref, "PWR_FLAG", x, y, val_off=(0, -3.0), in_bom=False)

    def wire(self, x1, y1, x2, y2):
        x1, y1, x2, y2 = round(x1, 3), round(y1, 3), round(x2, 3), round(y2, 3)
        if abs(x1 - x2) < 1e-4 and abs(y1 - y2) < 1e-4:
            return
        self.wires.append(((x1, y1), (x2, y2)))

    def wire_path(self, pts):
        for i in range(len(pts) - 1):
            self.wire(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1])

    def junction(self, x, y):
        self.junctions.add((round(x, 3), round(y, 3)))

    def no_connect(self, x, y):
        self.items.append(f'\t(no_connect (at {x:.3f} {y:.3f}) (uuid "{uid()}"))')

    def label(self, name, x, y, rot=0, justify="left"):
        self.items.append(
            f'\t(label "{name}" (at {x:.3f} {y:.3f} {rot}) (fields_autoplaced yes) '
            f'(effects (font (size 1.27 1.27)) (justify {justify} bottom)) (uuid "{uid()}"))'
        )

    def glabel(self, name, x, y, shape="bidirectional", rot=0, justify="left"):
        self.items.append(
            f'\t(global_label "{name}" (shape {shape}) (at {x:.3f} {y:.3f} {rot}) (fields_autoplaced yes) '
            f'(effects (font (size 1.27 1.27)) (justify {justify})) (uuid "{uid()}") '
            f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x:.3f} {y:.3f} 0) (effects (font (size 1.27 1.27)) (hide yes))))'
        )

    def text(self, txt, x, y, size=2.0, bold=False):
        b = " (bold yes)" if bold else ""
        self.items.append(
            f'\t(text "{txt}" (exclude_from_sim no) (at {x:.3f} {y:.3f} 0) '
            f'(effects (font (size {size} {size}){b}) (justify left)))'
        )

    def box(self, x0, y0, x1, y1, color=(80, 80, 140, 0.8), style="dash"):
        r, g, b, a = color
        self.items.append(
            f'\t(rectangle (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) '
            f'(stroke (width 0.254) (type {style}) (color {r} {g} {b} {a})) '
            f'(fill (type none)) (uuid "{uid()}"))'
        )

    def dashed_line(self, x0, y0, x1, y1, color=(200, 30, 30, 1.0), width=0.5):
        r, g, b, a = color
        self.items.append(
            f'\t(polyline (pts (xy {x0:.3f} {y0:.3f}) (xy {x1:.3f} {y1:.3f})) '
            f'(stroke (width {width}) (type dash) (color {r} {g} {b} {a})) (uuid "{uid()}"))'
        )

    def sheet_box(self, name, filename, x, y, w, h, sheet_uuid):
        s = f"""\t(sheet
\t\t(at {x:.3f} {y:.3f})
\t\t(size {w:.3f} {h:.3f})
\t\t(fields_autoplaced yes)
\t\t(stroke (width 0.254) (type solid))
\t\t(fill (color 245 248 255 1.0))
\t\t(uuid "{sheet_uuid}")
\t\t(property "Sheetname" "{name}" (at {x:.3f} {y - 1.2:.3f} 0) (effects (font (size 1.5 1.5) (bold yes)) (justify left bottom)))
\t\t(property "Sheetfile" "{filename}" (at {x:.3f} {y + h + 1.5:.3f} 0) (effects (font (size 1.27 1.27)) (justify left top)))
\t\t(instances
\t\t\t(project "solartron_7075_interface"
\t\t\t\t(path "/{self.root_uuid}" (page "{self.total_sheets}"))
\t\t\t)
\t\t)
\t)"""
        self.items.append(s)

    def _emit_split_wires_and_junctions(self):
        """Split every horizontal/vertical wire at every interior pin, junction, or wire endpoint."""
        split_pts = set(self.pin_pts) | set(self.junctions)
        for p1, p2 in self.wires:
            split_pts.add(p1)
            split_pts.add(p2)

        final_segs = set()
        for (x1, y1), (x2, y2) in self.wires:
            if abs(y1 - y2) < 1e-3:  # horizontal
                y = y1
                xa, xb = min(x1, x2), max(x1, x2)
                xs = sorted({xa, xb} | {px for (px, py) in split_pts if abs(py - y) < 1e-3 and xa < px < xb})
                for i in range(len(xs) - 1):
                    final_segs.add(((xs[i], y), (xs[i+1], y)))
            elif abs(x1 - x2) < 1e-3:  # vertical
                x = x1
                ya, yb = min(y1, y2), max(y1, y2)
                ys = sorted({ya, yb} | {py for (px, py) in split_pts if abs(px - x) < 1e-3 and ya < py < yb})
                for i in range(len(ys) - 1):
                    final_segs.add(((x, ys[i]), (x, ys[i+1])))
            else:
                final_segs.add(((x1, y1), (x2, y2)))

        # Auto-detect every T/cross junction (>= 3 wire segments meeting at a point, or >=2 segs + pin where a T occurs)
        deg = {}
        for p1, p2 in final_segs:
            deg[p1] = deg.get(p1, 0) + 1
            deg[p2] = deg.get(p2, 0) + 1
        auto_juncs = set(self.junctions)
        for pt, d in deg.items():
            if d >= 3:
                auto_juncs.add(pt)

        out = []
        for (x1, y1), (x2, y2) in sorted(final_segs):
            out.append(
                f'\t(wire (pts (xy {x1:.3f} {y1:.3f}) (xy {x2:.3f} {y2:.3f})) '
                f'(stroke (width 0) (type default)) (uuid "{uid()}"))'
            )
        for (jx, jy) in sorted(auto_juncs):
            out.append(
                f'\t(junction (at {jx:.3f} {jy:.3f}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))'
            )
        return out

    def write(self):
        lib_block = "\n".join("\t\t" + v.replace("\n", "\n\t\t") for v in self.used_libs.values())
        wire_items = self._emit_split_wires_and_junctions()
        body = "\n".join(self.items + wire_items)
        out = f"""(kicad_sch
\t(version 20250114)
\t(generator "solartron_7075_generator")
\t(generator_version "9.0")
\t(uuid "{self.uuid}")
\t(paper "{self.paper}")
\t(title_block
\t\t(title "{self.title}")
\t\t(date "2026-12-23")
\t\t(rev "1.0")
\t\t(company "Solartron 7075 USB Interface")
\t\t(comment 1 "RP2354A Opto-Isolated Parallel BCD Interface (Section 9 SKB)")
\t\t(comment 2 "Sheet {self.sheet_num} of {self.total_sheets}")
\t)
\t(lib_symbols
{lib_block}
\t)
{body}
\t(sheet_instances
\t\t(path "/" (page "1"))
\t)
)
"""
        path = os.path.join(DESIGN_DIR, self.filename)
        with open(path, "w") as f:
            f.write(out)
        print(f"Wrote {path} ({len(self.bom_entries)} BOM components)")


# ==============================================================================
# 5. Build All 3 Sheets
# ==============================================================================
FP_R0603 = "Resistor_SMD:R_0603_1608Metric"
FP_C0603 = "Capacitor_SMD:C_0603_1608Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_LED0603 = "LED_SMD:LED_0603_1608Metric"
FP_SOIC8 = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
FP_SOIC16 = "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"
FP_RARR = "Resistor_SMD:R_Array_Convex_4x0603"

def build_all_schematics():
    root_u = uid()
    iso_u = uid()
    io_u = uid()

    # --------------------------------------------------------------------------
    # SHEET 1: USB-B, 3.3V LDO, RP2354A Minimal System (A3 Landscape: 420x297mm)
    # --------------------------------------------------------------------------
    s1 = SchematicBuilder(
        "solartron_7075_interface.kicad_sch",
        "Solartron 7075 Interface - USB, Power & RP2354A Controller",
        1, 3, root_u, root_u, paper="A3"
    )

    s1.text("USB-B INTERFACE & ESD PROTECTION (USB GROUND DOMAIN)", 22, 22, size=2.2, bold=True)
    s1.box(20, 26, 152, 108)

    # J2: Vertical USB-B receptacle
    j2 = s1.place("Connector:USB_B", "J2", "USB_B_Vertical", 38.1, 66.04,
                  footprint="Connector_USB:USB_B_TE_5787834_Vertical",
                  mpn="5787834-1", lcsc="",
                  ref_off=(0, -14.5), val_off=(0, 16.5))
    # Shield & GND -> GND
    s1.wire_path([j2["5"], (j2["5"][0], 83.82), (j2["4"][0], 83.82)])
    s1.wire_path([j2["4"], (j2["4"][0], 86.36)])
    s1.junction(j2["4"][0], 83.82)
    s1.pwr("GND", j2["4"][0], 86.36)

    # F1: 500mA PTC Polyfuse on VBUS (horizontal rot=90: pin1 left, pin2 right)
    f1 = s1.place("Device:Polyfuse", "F1", "500mA", 58.42, 60.96, rot=90,
                  footprint="Fuse:Fuse_1206_3216Metric",
                  mpn="1206L050YR", lcsc="C163512",
                  ref_off=(0, -3.5), val_off=(0, 3.5))
    s1.wire_path([j2["1"], f1["1"]])
    s1.wire_path([f1["2"], (71.12, 60.96), (71.12, 48.26)])
    s1.pwr("+5V", 71.12, 48.26)
    s1.pwr_flag(71.12, 53.34)
    s1.junction(71.12, 53.34)

    # D1: USBLC6-2SC6 ESD Protection
    d1 = s1.place("Power_Protection:USBLC6-2SC6", "D1", "USBLC6-2SC6", 78.74, 71.12,
                  footprint="Package_TO_SOT_SMD:SOT-23-6",
                  mpn="USBLC6-2SC6", lcsc="C7519",
                  ref_off=(0, -9.5), val_off=(0, 12.0))
    # Connect D+ (J2.3 -> D1.1) and D- (J2.2 -> D1.3)
    s1.wire_path([j2["3"], (53.34, j2["3"][1]), (53.34, d1["1"][1]), d1["1"]])
    s1.wire_path([j2["2"], (50.80, j2["2"][1]), (50.80, d1["3"][1]), d1["3"]])
    # D1 VBUS (pin 5) -> +5V, GND (pin 2) -> GND
    s1.wire_path([d1["5"], (d1["5"][0], 60.96), (71.12, 60.96)])
    s1.junction(71.12, 60.96)
    s1.wire_path([d1["2"], (d1["2"][0], 86.36)])
    s1.pwr("GND", d1["2"][0], 86.36)

    # R1, R2: 27 ohm USB series resistors
    r1 = s1.place("Device:R", "R1", "27R", 104.14, d1["6"][1], rot=90,
                  footprint=FP_R0603, mpn="0603WAF270JT5E", lcsc="C25190",
                  ref_off=(0, -3.0), val_off=(0, 3.0))
    r2 = s1.place("Device:R", "R2", "27R", 104.14, d1["4"][1] + 7.62, rot=90,
                  footprint=FP_R0603, mpn="0603WAF270JT5E", lcsc="C25190",
                  ref_off=(0, -3.0), val_off=(0, 3.0))
    s1.wire_path([d1["6"], r1["1"]])
    s1.wire_path([d1["4"], (91.44, d1["4"][1]), (91.44, r2["1"][1]), r2["1"]])
    s1.wire_path([r1["2"], (119.38, r1["2"][1])])
    s1.label("USB_DP", 119.38, r1["2"][1], justify="left")
    s1.wire_path([r2["2"], (119.38, r2["2"][1])])
    s1.label("USB_DM", 119.38, r2["2"][1], justify="left")

    # --------------------------------------------------------------------------
    # 3.3V LDO Regulator Section (bottom-left of Sheet 1)
    # --------------------------------------------------------------------------
    s1.text("3.3V LDO POWER SUPPLY", 22, 118, size=2.2, bold=True)
    s1.box(20, 122, 152, 188)

    u2 = s1.place("Regulator_Linear:AP2112K-3.3", "U2", "AP2112K-3.3", 81.28, 154.94,
                  footprint="Package_TO_SOT_SMD:SOT-23-5",
                  mpn="AP2112K-3.3TRG1", lcsc="C51118",
                  ref_off=(0, -8.5), val_off=(0, 11.5))
    s1.no_connect(*u2["4"])
    # Input +5V, EN tied to +5V, C1 10uF, C2 100nF
    s1.wire_path([(45.72, u2["1"][1]), u2["1"]])
    s1.wire_path([(68.58, u2["1"][1]), (68.58, u2["3"][1]), u2["3"]])
    s1.junction(68.58, u2["1"][1])
    s1.pwr("+5V", 45.72, u2["1"][1])
    c1 = s1.place("Device:C", "C1", "10uF", 53.34, 162.56, footprint=FP_C0805, mpn="CL21A106KAYNNNE", lcsc="C15850", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    c2 = s1.place("Device:C", "C2", "100nF", 63.50, 162.56, footprint=FP_C0603, mpn="CC0603KRX7R9BB104", lcsc="C14663", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    s1.wire_path([(53.34, u2["1"][1]), c1["1"]]); s1.junction(53.34, u2["1"][1])
    s1.wire_path([(63.50, u2["1"][1]), c2["1"]]); s1.junction(63.50, u2["1"][1])

    # Output +3V3, C3 10uF, C4 100nF, Power LED D2 + R3 1k
    s1.wire_path([u2["5"], (139.70, u2["5"][1])])
    s1.pwr("+3V3", 139.70, u2["5"][1])
    c3 = s1.place("Device:C", "C3", "10uF", 101.60, 162.56, footprint=FP_C0805, mpn="CL21A106KAYNNNE", lcsc="C15850", ref_off=(3.5, -1.5), val_off=(3.5, 1.5))
    c4 = s1.place("Device:C", "C4", "100nF", 114.30, 162.56, footprint=FP_C0603, mpn="CC0603KRX7R9BB104", lcsc="C14663", ref_off=(3.5, -1.5), val_off=(3.5, 1.5))
    s1.wire_path([(101.60, u2["5"][1]), c3["1"]]); s1.junction(101.60, u2["5"][1])
    s1.wire_path([(114.30, u2["5"][1]), c4["1"]]); s1.junction(114.30, u2["5"][1])

    # Power LED D2 (Green) + R3 (1k)
    r3 = s1.place("Device:R", "R3", "1k", 132.08, 158.75, footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190", ref_off=(3.5, -1.5), val_off=(3.5, 1.5))
    d2 = s1.place("Device:LED", "D2", "PWR_3V3", 132.08, 170.18, rot=270, footprint=FP_LED0603, mpn="19-217/GHC-YR1S2/3T", lcsc="C72043", ref_off=(4.0, -1.5), val_off=(4.0, 1.5))
    # LED rot=270: pin2(A) is UP (y-3.81), pin1(K) is DOWN (y+3.81) -> verify!
    # Wait: LED pin1(K) at (-3.81, 0), pin2(A) at (+3.81, 0).
    # rot=270: (x,y)->(y,-x) in math (Y up), then Y down:
    # pin2(A) (+3.81,0) -> (0, -3.81) in Y-up -> (0, +3.81) in Y-down (BOTTOM)!
    # So use rot=90 so pin2(A) is TOP and pin1(K) is BOTTOM!
    # Let's check: rot=90: (x,y)->(-y, x) in Y-up. pin2 (+3.81,0)->(0,+3.81) Y-up -> (0,-3.81) Y-down (TOP)!
    s1.items.pop(); s1.bom_entries.pop()
    d2 = s1.place("Device:LED", "D2", "PWR_3V3", 132.08, 170.18, rot=90, footprint=FP_LED0603, mpn="19-217/GHC-YR1S2/3T", lcsc="C72043", ref_off=(4.0, -1.5), val_off=(4.0, 1.5))
    s1.wire_path([(132.08, u2["5"][1]), r3["1"]]); s1.junction(132.08, u2["5"][1])
    s1.wire_path([r3["2"], d2["2"]])

    # Common GND rail for LDO section
    gnd_y = 177.80
    s1.wire_path([c1["2"], (c1["2"][0], gnd_y), (132.08, gnd_y)])
    s1.wire_path([c2["2"], (c2["2"][0], gnd_y)]); s1.junction(c2["2"][0], gnd_y)
    s1.wire_path([u2["2"], (u2["2"][0], gnd_y)]); s1.junction(u2["2"][0], gnd_y)
    s1.wire_path([c3["2"], (c3["2"][0], gnd_y)]); s1.junction(c3["2"][0], gnd_y)
    s1.wire_path([c4["2"], (c4["2"][0], gnd_y)]); s1.junction(c4["2"][0], gnd_y)
    s1.wire_path([d2["1"], (d2["1"][0], gnd_y)])
    s1.pwr("GND", u2["2"][0], gnd_y + 2.54)
    s1.wire(u2["2"][0], gnd_y, u2["2"][0], gnd_y + 2.54)

    # --------------------------------------------------------------------------
    # Sheet Boxes for Hierarchy (bottom-left below LDO)
    # --------------------------------------------------------------------------
    s1.text("SUB-SHEETS (HIERARCHY)", 22, 196, size=2.2, bold=True)
    s1.sheet_box("Galvanic Isolation Barrier", "isolation.kicad_sch", 24, 206, 56, 30, iso_u)
    s1.sheet_box("Shift Registers & DD-50P I/O", "solartron_io.kicad_sch", 90, 206, 56, 30, io_u)
    # Fix page numbers in sheet boxes cleanly
    s1.items[-2] = s1.items[-2].replace('(page "3")', '(page "2")')
    s1.items[-1] = s1.items[-1].replace('(page "3")', '(page "3")')

    # --------------------------------------------------------------------------
    # RP2354A Minimal System (Right half of Sheet 1)
    # --------------------------------------------------------------------------
    s1.text("RP2354A MICROCONTROLLER (2MB INTERNAL FLASH)", 164, 22, size=2.2, bold=True)
    s1.box(162, 26, 400, 272)

    # Place RP2354A centered around (284.48, 154.94)
    u1 = s1.place("MCU_RaspberryPi:RP2354A", "U1", "RP2354A", 284.48, 154.94,
                  footprint="Package_DFN_QFN:QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm",
                  mpn="RP2354A", lcsc="C41378174",
                  ref_off=(0, -52.0), val_off=(0, 52.0))

    # --- Power & Core SMPS above U1 ---
    # Top pins of U1 are at y = 154.94 - 45.72 = 109.22
    # VREG_AVDD(46) = x 266.70
    # USB_OTP_VDD(53) = x 271.78
    # ADC_AVDD(44) = x 274.32
    # QSPI_IOVDD(54) = x 279.40
    # IOVDD(1,11,20,30,38,45) = x 281.94
    # VREG_VIN(49) = x 287.02
    # VREG_LX(48) = x 289.56
    # VREG_FB(50) = x 292.10
    # DVDD(6,23,39) = x 297.18

    # 3.3V bus rail at y = 88.90
    s1.wire_path([(251.46, 88.90), (287.02, 88.90)])
    s1.pwr("+3V3", 281.94, 81.28)
    s1.wire(281.94, 81.28, 281.94, 88.90); s1.junction(281.94, 88.90)

    # Connect USB_OTP_VDD(53), ADC_AVDD(44), QSPI_IOVDD(54), IOVDD(1), VREG_VIN(49) directly to 3.3V rail
    for pnum in ("53", "44", "54", "1", "49"):
        px, py = u1[pnum]
        s1.wire(px, py, px, 88.90)
        if pnum != "49":
            s1.junction(px, 88.90)

    # VREG_AVDD(46) filtered via R4 (33R) + C6 (4.7uF)
    r4 = s1.place("Device:R", "R4", "33R", 259.08, 96.52, rot=90,
                  footprint=FP_R0603, mpn="0603WAF330JT5E", lcsc="C23140",
                  ref_off=(0, -3.0), val_off=(0, 3.0))
    s1.wire_path([(251.46, 88.90), (251.46, 96.52), r4["1"]]); s1.junction(251.46, 88.90)
    s1.wire_path([r4["2"], (u1["46"][0], 96.52), u1["46"]])
    c6 = s1.place("Device:C", "C6", "4.7uF", 243.84, 104.14, footprint=FP_C0603, mpn="CL10A475KO8NNNC", lcsc="C19666", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    s1.wire_path([(u1["46"][0], 96.52), (243.84, 96.52), c6["1"]]); s1.junction(u1["46"][0], 96.52)
    s1.pwr("GND", c6["2"][0], c6["2"][1] + 2.54)
    s1.wire(c6["2"][0], c6["2"][1], c6["2"][0], c6["2"][1] + 2.54)

    # Core SMPS: VREG_LX(48) -> L1 (3.3uH) -> +1V1 -> VREG_FB(50) & DVDD(6,23,39) & C7 (4.7uF) & C8,C9 (100nF)
    l1 = s1.place("Device:L", "L1", "3.3uH", 304.80, 96.52, rot=90,
                  footprint="Inductor_SMD:L_Sunlord_SWPA3015S",
                  mpn="SWPA3015S3R3MT", lcsc="C48020",
                  ref_off=(0, -3.5), val_off=(0, 3.5))
    s1.wire_path([u1["48"], (u1["48"][0], 96.52), l1["1"]])
    s1.wire_path([l1["2"], (320.04, 96.52), (320.04, 104.14), (u1["50"][0], 104.14), u1["50"]])
    s1.wire_path([u1["6"], (u1["6"][0], 104.14)]); s1.junction(u1["6"][0], 104.14)
    s1.pwr("+1V1", 320.04, 88.90)
    s1.wire(320.04, 88.90, 320.04, 96.52); s1.junction(320.04, 96.52)
    s1.pwr_flag(327.66, 96.52)
    s1.wire(320.04, 96.52, 327.66, 96.52)

    # DVDD & VREG_VIN decoupling bank on upper right (C5=4.7uF on VREG_VIN, C7=4.7uF, C8/C9=100nF on +1V1)
    c5 = s1.place("Device:C", "C5", "4.7uF", 241.30, 76.20, footprint=FP_C0603, mpn="CL10A475KO8NNNC", lcsc="C19666", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    s1.wire_path([c5["1"], (241.30, 68.58), (241.30, 68.58)])
    s1.pwr("+3V3", 241.30, 68.58)
    s1.pwr("GND", c5["2"][0], c5["2"][1] + 2.54); s1.wire(c5["2"][0], c5["2"][1], c5["2"][0], c5["2"][1] + 2.54)

    # IOVDD decoupling array (C10..C15: 6x 100nF) cleanly placed in top-left of RP2354A box
    dec_x0 = 172.72
    s1.text("RP2354A +3V3 DECOUPLING (PLACE NEAR PINS)", 170, 36, size=1.4, bold=True)
    for idx in range(6):
        cx = dec_x0 + idx * 12.70
        c = s1.place("Device:C", f"C{10+idx}", "100nF", cx, 53.34,
                     footprint=FP_C0603, mpn="CC0603KRX7R9BB104", lcsc="C14663",
                     ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
        s1.wire(cx, 45.72, c["1"][0], c["1"][1])
        s1.wire(cx, 60.96, c["2"][0], c["2"][1])
        if idx > 0:
            s1.wire(cx - 12.70, 45.72, cx, 45.72)
            s1.wire(cx - 12.70, 60.96, cx, 60.96)
            if idx < 5:
                s1.junction(cx, 45.72)
                s1.junction(cx, 60.96)
    s1.pwr("+3V3", dec_x0, 43.18); s1.wire(dec_x0, 43.18, dec_x0, 45.72); s1.junction(dec_x0, 45.72)
    s1.pwr("GND", dec_x0, 63.50); s1.wire(dec_x0, 60.96, dec_x0, 63.50); s1.junction(dec_x0, 60.96)

    # +1V1 decoupling array (C7=4.7uF, C8=100nF, C9=100nF) in top-right of RP2354A box
    s1.text("CORE +1V1 (DVDD) DECOUPLING", 336, 36, size=1.4, bold=True)
    dvdd_caps = [("C7", "4.7uF", FP_C0603, "CL10A475KO8NNNC", "C19666"),
                 ("C8", "100nF", FP_C0603, "CC0603KRX7R9BB104", "C14663"),
                 ("C9", "100nF", FP_C0603, "CC0603KRX7R9BB104", "C14663")]
    for idx, (cref, cval, cfp, cmpn, clcsc) in enumerate(dvdd_caps):
        cx = 342.90 + idx * 15.24
        c = s1.place("Device:C", cref, cval, cx, 53.34, footprint=cfp, mpn=cmpn, lcsc=clcsc,
                     ref_off=(3.5, -1.5), val_off=(3.5, 1.5))
        s1.wire(cx, 45.72, c["1"][0], c["1"][1])
        s1.wire(cx, 60.96, c["2"][0], c["2"][1])
        if idx > 0:
            s1.wire(cx - 15.24, 45.72, cx, 45.72)
            s1.wire(cx - 15.24, 60.96, cx, 60.96)
            if idx < 2:
                s1.junction(cx, 45.72)
                s1.junction(cx, 60.96)
    s1.pwr("+1V1", 342.90, 43.18); s1.wire(342.90, 43.18, 342.90, 45.72); s1.junction(342.90, 45.72)
    s1.pwr("GND", 342.90, 63.50); s1.wire(342.90, 60.96, 342.90, 63.50); s1.junction(342.90, 60.96)

    # GND & VREG_PGND at bottom of U1
    s1.wire_path([u1["47"], (u1["47"][0], 208.28), (u1["61"][0], 208.28)])
    s1.wire_path([u1["61"], (u1["61"][0], 210.82)])
    s1.junction(u1["61"][0], 208.28)
    s1.pwr("GND", u1["61"][0], 210.82)

    # --- Left side of U1: RUN (RESET), USB, BOOTSEL, 12MHz Crystal, SWD ---
    # RUN (pin 26): 10k pull-up R6 + SW1 RESET + C18 100nF
    r6 = s1.place("Device:R", "R6", "10k", 238.76, 121.92, footprint=FP_R0603, mpn="0603WAF1002T5E", lcsc="C25804", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    s1.pwr("+3V3", r6["1"][0], r6["1"][1] - 2.54); s1.wire(r6["1"][0], r6["1"][1] - 2.54, r6["1"][0], r6["1"][1])
    s1.wire_path([u1["26"], (218.44, u1["26"][1])])
    s1.wire_path([r6["2"], (r6["2"][0], u1["26"][1])]); s1.junction(r6["2"][0], u1["26"][1])
    sw1 = s1.place("Switch:SW_Push", "SW1", "RESET", 205.74, u1["26"][1],
                   footprint="Button_Switch_SMD:SW_SPST_TL3342", mpn="TS-1187A-B-A-B", lcsc="C318884",
                   ref_off=(0, -3.5), val_off=(0, 3.5))
    s1.wire_path([(218.44, u1["26"][1]), sw1["2"]])
    s1.wire_path([sw1["1"], (195.58, sw1["1"][1]), (195.58, sw1["1"][1] + 5.08)])
    s1.pwr("GND", 195.58, sw1["1"][1] + 5.08)
    c18 = s1.place("Device:C", "C18", "100nF", 226.06, u1["26"][1] - 10.16, footprint=FP_C0603, mpn="CC0603KRX7R9BB104", lcsc="C14663", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    s1.wire_path([(226.06, u1["26"][1]), c18["2"]]); s1.junction(226.06, u1["26"][1])
    s1.pwr("GND", c18["1"][0], c18["1"][1] - 2.54, rot=180); s1.wire(c18["1"][0], c18["1"][1], c18["1"][0], c18["1"][1] - 2.54)

    # USB_DM (pin 51) & USB_DP (pin 52)
    s1.wire_path([u1["51"], (246.38, u1["51"][1])])
    s1.label("USB_DM", 246.38, u1["51"][1], justify="right")
    s1.wire_path([u1["52"], (246.38, u1["52"][1])])
    s1.label("USB_DP", 246.38, u1["52"][1], justify="right")

    # BOOTSEL on ~QSPI_SS (pin 60): R7 1k + SW2 to GND
    r7 = s1.place("Device:R", "R7", "1k", 231.14, u1["60"][1], rot=90,
                  footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190",
                  ref_off=(0, -3.0), val_off=(0, 3.0))
    sw2 = s1.place("Switch:SW_Push", "SW2", "BOOTSEL", 205.74, u1["60"][1],
                   footprint="Button_Switch_SMD:SW_SPST_TL3342", mpn="TS-1187A-B-A-B", lcsc="C318884",
                   ref_off=(0, -3.5), val_off=(0, 3.5))
    s1.wire_path([u1["60"], r7["2"]])
    s1.wire_path([r7["1"], sw2["2"]])
    s1.wire_path([sw2["1"], (195.58, sw2["1"][1]), (195.58, sw2["1"][1] + 5.08)])
    s1.pwr("GND", 195.58, sw2["1"][1] + 5.08)

    # Unused QSPI pins (internal 2MB flash inside RP2354A)
    for qp in ("56", "57", "59", "58", "55"):
        s1.no_connect(*u1[qp])

    # 12 MHz Crystal Y1 + R5 1k XOUT damping + C16, C17 30pF
    y1 = s1.place("Device:Crystal_GND24", "Y1", "12MHz", 208.28, 177.80,
                  footprint="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
                  mpn="X322512MSB4SI", lcsc="C9002",
                  ref_off=(0, -5.5), val_off=(0, -3.0))
    r5 = s1.place("Device:R", "R5", "1k", 233.68, u1["22"][1], rot=90,
                  footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190",
                  ref_off=(0, -3.0), val_off=(0, 3.0))
    c16 = s1.place("Device:C", "C16", "30pF", 195.58, 187.96, footprint=FP_C0603, mpn="CL10C300JB8NNNC", lcsc="C22397", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    c17 = s1.place("Device:C", "C17", "30pF", 220.98, 187.96, footprint=FP_C0603, mpn="CL10C300JB8NNNC", lcsc="C22397", ref_off=(3.5, -1.5), val_off=(3.5, 1.5))
    # XIN (pin 21) -> Y1 pin 1 & C16
    s1.wire_path([u1["21"], (195.58, u1["21"][1]), (195.58, y1["1"][1]), y1["1"]])
    s1.wire_path([(195.58, y1["1"][1]), c16["1"]]); s1.junction(195.58, y1["1"][1])
    # XOUT (pin 22) -> R5 -> Y1 pin 3 & C17
    s1.wire_path([u1["22"], r5["2"]])
    s1.wire_path([r5["1"], (220.98, r5["1"][1]), (220.98, y1["3"][1]), y1["3"]])
    s1.wire_path([(220.98, y1["3"][1]), c17["1"]]); s1.junction(220.98, y1["3"][1])
    # Crystal GND + C16/C17 GND
    xgnd_y = 195.58
    s1.wire_path([c16["2"], (c16["2"][0], xgnd_y), (c17["2"][0], xgnd_y), c17["2"]])
    s1.wire_path([y1["2"], (y1["2"][0], xgnd_y)]); s1.junction(y1["2"][0], xgnd_y)
    s1.pwr("GND", y1["2"][0], xgnd_y + 2.54); s1.wire(y1["2"][0], xgnd_y, y1["2"][0], xgnd_y + 2.54)

    # SWD 3-pin header J3 (SWCLK, GND, SWDIO)
    j3 = s1.place("Connector_Generic:Conn_01x03", "J3", "SWD", 215.90, 215.90, rot=180,
                  footprint="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
                  mpn="2.54-1*3P", lcsc="C492401",
                  ref_off=(0, -6.5), val_off=(0, 6.5))
    # rot=180: Pin 1 is bottom-right (x+5.08, y-2.54), Pin 2 mid-right (x+5.08, y), Pin 3 top-right (x+5.08, y+2.54)
    # Wait: verify with pin coords!
    s1.wire_path([u1["24"], (236.22, u1["24"][1]), (236.22, j3["1"][1]), j3["1"]])
    s1.wire_path([u1["25"], (233.68, u1["25"][1]), (233.68, j3["3"][1]), j3["3"]])
    s1.wire_path([j3["2"], (j3["2"][0] + 5.08, j3["2"][1]), (j3["2"][0] + 5.08, j3["2"][1] + 10.16)])
    s1.pwr("GND", j3["2"][0] + 5.08, j3["2"][1] + 10.16)

    # --- Right side of U1: SPI0 / Isolation Control Signals + Activity LED ---
    iso_gpio_map = [
        ("2",  "MCU_MISO",        "input"),   # GPIO0 = SPI0 RX
        ("3",  "MCU_PRINT_RDY_N", "input"),   # GPIO1 = Print Ready Interrupt (active low)
        ("4",  "MCU_SCK",         "output"),  # GPIO2 = SPI0 SCK
        ("5",  "MCU_MOSI",        "output"),  # GPIO3 = SPI0 TX
        ("7",  "MCU_595_RCLK",    "output"),  # GPIO4 = 74HCT595 Storage Latch
        ("8",  "MCU_595_OE_N",    "output"),  # GPIO5 = 74HCT595 Output Enable (active low)
        ("9",  "MCU_165_PL_N",    "output"),  # GPIO6 = 74HCT165 Parallel Load (active low)
        ("10", "MCU_595_SRCLR_N", "output"),  # GPIO7 = 74HCT595 Shift Clear (active low)
    ]
    for pin_num, gname, shape in iso_gpio_map:
        px, py = u1[pin_num]
        s1.wire(px, py, px + 20.32, py)
        s1.glabel(gname, px + 20.32, py, shape=shape, rot=0, justify="left")

    # GPIO25 (pin 37): Activity LED D3 (Blue) + R8 (1k)
    r8 = s1.place("Device:R", "R8", "1k", 327.66, u1["37"][1], rot=90,
                  footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190",
                  ref_off=(0, -3.0), val_off=(0, 3.0))
    d3 = s1.place("Device:LED", "D3", "ACT", 345.44, u1["37"][1], rot=180,
                  footprint=FP_LED0603, mpn="19-217/BHC-ZL1M2RY/3T", lcsc="C72041",
                  ref_off=(0, -3.5), val_off=(0, 3.5))
    # LED rot=180: pin2(A) is LEFT (x-3.81), pin1(K) is RIGHT (x+3.81)
    s1.wire_path([u1["37"], r8["1"]])
    s1.wire_path([r8["2"], d3["2"]])
    s1.wire_path([d3["1"], (d3["1"][0] + 5.08, d3["1"][1]), (d3["1"][0] + 5.08, d3["1"][1] + 5.08)])
    s1.pwr("GND", d3["1"][0] + 5.08, d3["1"][1] + 5.08)

    # Mark all remaining unused GPIOs with no_connect
    used_u1_gpios = {"2", "3", "4", "5", "7", "8", "9", "10", "37"}
    all_u1_gpios = [
        "2","3","4","5","7","8","9","10","12","13","14","15","16","17","18","19",
        "27","28","29","31","32","33","34","35","36","37","40","41","42","43"
    ]
    for gp in all_u1_gpios:
        if gp not in used_u1_gpios:
            s1.no_connect(*u1[gp])

    s1.write()

    # --------------------------------------------------------------------------
    # SHEET 2: Galvanic Isolation Barrier (PS1, U3-U6 HCPL-0631, Q1 AO3400A)
    # --------------------------------------------------------------------------
    s2 = SchematicBuilder(
        "isolation.kicad_sch",
        "Solartron 7075 Interface - Galvanic Isolation Barrier",
        2, 3, root_u, iso_u, paper="A3"
    )

    s2.text("USB / RP2354A SIDE (GND, +3V3, +5V)", 25, 22, size=2.2, bold=True)
    s2.text("ISOLATED SOLARTRON SIDE (ISO_GND, ISO_5V)", 230, 22, size=2.2, bold=True)
    # Prominent red dashed isolation barrier down center x = 198.12
    s2.dashed_line(198.12, 26, 198.12, 274, color=(200, 30, 30, 1.0), width=0.5)
    s2.text("GALVANIC ISOLATION BARRIER (1500VDC / 3750Vrms)", 150, 278, size=1.8, bold=True)

    # --- Isolated 5V-to-5V DC-DC Converter PS1 (B0505S-1WR3) at top ---
    s2.text("ISOLATED 5V-TO-5V POWER SUPPLY (1W, 1500VDC)", 140, 30, size=1.8, bold=True)
    ps1 = s2.place("Converter_DCDC:MEE1S0505SC", "PS1", "B0505S-1WR3", 198.12, 48.26,
                   footprint="Converter_DCDC:Converter_DCDC_Murata_MEE1SxxxxSC_THT",
                   mpn="B0505S-1WR3", lcsc="C131038",
                   ref_off=(0, -8.5), val_off=(0, 8.5))
    # Input side: +5V, GND, C19 4.7uF
    c19 = s2.place("Device:C", "C19", "4.7uF", 165.10, 53.34, footprint=FP_C0603, mpn="CL10A475KO8NNNC", lcsc="C19666", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    s2.wire_path([(154.94, ps1["2"][1]), ps1["2"]])
    s2.pwr("+5V", 154.94, ps1["2"][1])
    s2.wire_path([(165.10, ps1["2"][1]), c19["1"]]); s2.junction(165.10, ps1["2"][1])
    s2.wire_path([ps1["1"], (165.10, ps1["1"][1]), (165.10, 60.96), c19["2"]])
    s2.wire(165.10, 60.96, 165.10, 63.50); s2.pwr("GND", 165.10, 63.50); s2.junction(165.10, 60.96)

    # Output side: ISO_5V, ISO_GND, C20 10uF, C21 100nF, R10 1k preload, D4 green LED + R9 1k
    s2.wire_path([ps1["4"], (279.40, ps1["4"][1])])
    s2.pwr("ISO_5V", 279.40, ps1["4"][1])
    s2.wire_path([ps1["3"], (228.60, ps1["3"][1]), (228.60, 71.12), (271.78, 71.12)])
    s2.pwr("ISO_GND", 228.60, 73.66); s2.wire(228.60, 71.12, 228.60, 73.66); s2.junction(228.60, 71.12)

    c20 = s2.place("Device:C", "C20", "10uF", 236.22, 55.88, footprint=FP_C0805, mpn="CL21A106KAYNNNE", lcsc="C15850", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    c21 = s2.place("Device:C", "C21", "100nF", 248.92, 55.88, footprint=FP_C0603, mpn="CC0603KRX7R9BB104", lcsc="C14663", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    r10 = s2.place("Device:R", "R10", "1k", 261.62, 55.88, footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    r9  = s2.place("Device:R", "R9",  "1k", 271.78, 52.07, footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190", ref_off=(3.5, -1.5), val_off=(3.5, 1.5))
    d4  = s2.place("Device:LED", "D4", "ISO_PWR", 271.78, 63.50, rot=90, footprint=FP_LED0603, mpn="19-217/GHC-YR1S2/3T", lcsc="C72043", ref_off=(4.0, -1.5), val_off=(4.0, 1.5))

    for comp in (c20, c21, r10):
        s2.wire(comp["1"][0], ps1["4"][1], comp["1"][0], comp["1"][1]); s2.junction(comp["1"][0], ps1["4"][1])
        s2.wire(comp["2"][0], comp["2"][1], comp["2"][0], 71.12); s2.junction(comp["2"][0], 71.12)
    s2.wire(r9["1"][0], ps1["4"][1], r9["1"][0], r9["1"][1]); s2.junction(r9["1"][0], ps1["4"][1])
    s2.wire_path([r9["2"], d4["2"]])
    s2.wire(d4["1"][0], d4["1"][1], d4["1"][0], 71.12)

    # --- 3x Forward Dual High-Speed Optocouplers: U3, U4, U5 (MCU -> Isolated) ---
    # Each HCPL-0631 placed right on the barrier x = 198.12
    # LED drive: +3V3 -> 220R -> Anode (pin 1 / 4), Cathode (pin 2 / 3) -> MCU GPIO (active low LED -> non-inverting output!)
    # Output: VCC (pin 8) -> ISO_5V + 100nF, GND (pin 5) -> ISO_GND, VO1 (pin 7) & VO2 (pin 6) pulled up via 1k to ISO_5V
    fwd_optos = [
        ("U3", 99.06,  "MCU_SCK",         "ISO_SCK",         "MCU_MOSI",        "ISO_MOSI",        "R11", "R12", "R13", "R14", "C22"),
        ("U4", 142.24, "MCU_595_RCLK",    "ISO_595_RCLK",    "MCU_595_OE_N",    "ISO_595_OE_N",    "R15", "R16", "R17", "R18", "C23"),
        ("U5", 185.42, "MCU_165_PL_N",    "ISO_165_PL_N",    "MCU_595_SRCLR_N", "ISO_595_SRCLR_N", "R19", "R20", "R21", "R22", "C24"),
    ]
    for uref, uy, in1, out1, in2, out2, ra1, ra2, rpu1, rpu2, cdec in fwd_optos:
        u = s2.place("Isolator:HCPL-0631", uref, "HCPL-0631", 198.12, uy,
                     footprint=FP_SOIC8, mpn="HCPL-0631-500E", lcsc="C43949",
                     ref_off=(-6.0, -14.0), val_off=(6.0, -14.0))
        # Left side: 220R from +3V3 to A1(1) and A2(4)
        r_a1 = s2.place("Device:R", ra1, "220R", 172.72, u["1"][1], rot=90,
                        footprint=FP_R0603, mpn="0603WAF2200T5E", lcsc="C22962",
                        ref_off=(0, -3.0), val_off=(0, 3.0))
        r_a2 = s2.place("Device:R", ra2, "220R", 172.72, u["4"][1], rot=90,
                        footprint=FP_R0603, mpn="0603WAF2200T5E", lcsc="C22962",
                        ref_off=(0, -3.0), val_off=(0, 3.0))
        s2.wire_path([r_a1["2"], u["1"]])
        s2.wire_path([r_a2["2"], u["4"]])
        s2.wire_path([r_a1["1"], (160.02, r_a1["1"][1]), (160.02, r_a2["1"][1]), r_a2["1"]])
        s2.pwr("+3V3", 160.02, r_a1["1"][1] - 2.54)
        s2.wire(160.02, r_a1["1"][1] - 2.54, 160.02, r_a1["1"][1])
        s2.junction(160.02, r_a1["1"][1])

        # Cathodes C1(2) and C2(3) -> global labels from MCU
        s2.wire(142.24, u["2"][1], u["2"][0], u["2"][1])
        s2.glabel(in1, 142.24, u["2"][1], shape="input", rot=180, justify="right")
        s2.wire(142.24, u["3"][1], u["3"][0], u["3"][1])
        s2.glabel(in2, 142.24, u["3"][1], shape="input", rot=180, justify="right")

        # Right side: VCC(8) -> ISO_5V + 100nF decoupling, GND(5) -> ISO_GND
        s2.wire(u["8"][0], u["8"][1], u["8"][0], u["8"][1] - 2.54)
        s2.wire(u["8"][0], u["8"][1] - 2.54, 215.90, u["8"][1] - 2.54)
        s2.pwr("ISO_5V", 215.90, u["8"][1] - 5.08)
        s2.wire(215.90, u["8"][1] - 5.08, 215.90, u["8"][1] - 2.54); s2.junction(215.90, u["8"][1] - 2.54)

        s2.wire(u["5"][0], u["5"][1], u["5"][0], u["5"][1] + 2.54)
        s2.wire(u["5"][0], u["5"][1] + 2.54, 215.90, u["5"][1] + 2.54)
        s2.pwr("ISO_GND", 215.90, u["5"][1] + 5.08)
        s2.wire(215.90, u["5"][1] + 2.54, 215.90, u["5"][1] + 5.08); s2.junction(215.90, u["5"][1] + 2.54)

        cd = s2.place("Device:C", cdec, "100nF", 215.90, uy, footprint=FP_C0603, mpn="CC0603KRX7R9BB104", lcsc="C14663", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
        s2.wire(215.90, u["8"][1] - 2.54, cd["1"][0], cd["1"][1])
        s2.wire(cd["2"][0], cd["2"][1], 215.90, u["5"][1] + 2.54)

        # Pull-ups 1k on VO1(7) and VO2(6) to ISO_5V + global labels to isolated shift registers
        rp1 = s2.place("Device:R", rpu1, "1k", 231.14, u["7"][1] - 7.62, footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190", ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
        rp2 = s2.place("Device:R", rpu2, "1k", 241.30, u["6"][1] - 7.62, footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190", ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
        s2.wire(215.90, u["8"][1] - 2.54, 241.30, u["8"][1] - 2.54)
        s2.wire(rp1["1"][0], u["8"][1] - 2.54, rp1["1"][0], rp1["1"][1]); s2.junction(rp1["1"][0], u["8"][1] - 2.54)
        s2.wire(rp2["1"][0], u["8"][1] - 2.54, rp2["1"][0], rp2["1"][1])
        s2.wire(rp1["2"][0], rp1["2"][1], rp1["2"][0], u["7"][1]); s2.junction(rp1["2"][0], u["7"][1])
        s2.wire(rp2["2"][0], rp2["2"][1], rp2["2"][0], u["6"][1]); s2.junction(rp2["2"][0], u["6"][1])

        s2.wire(u["7"][0], u["7"][1], 259.08, u["7"][1])
        s2.glabel(out1, 259.08, u["7"][1], shape="output", rot=0, justify="left")
        s2.wire(u["6"][0], u["6"][1], 259.08, u["6"][1])
        s2.glabel(out2, 259.08, u["6"][1], shape="output", rot=0, justify="left")

    # --- 1x Reverse Dual High-Speed Optocoupler: U6 (Isolated -> MCU) ---
    # Mirror horizontally (mirror="y") so LED pins (1..4) face RIGHT (Isolated) and Detector pins (5..8) face LEFT (MCU)!
    uy = 231.14
    u6 = s2.place("Isolator:HCPL-0631", "U6", "HCPL-0631", 198.12, uy, mirror="y",
                  footprint=FP_SOIC8, mpn="HCPL-0631-500E", lcsc="C43949",
                  ref_off=(-6.0, -14.0), val_off=(6.0, -14.0))
    # Left side (MCU): VCC(8) -> +5V (with C25 100nF), GND(5) -> GND; VO1(7) & VO2(6) pulled up via 1k to +3V3!
    s2.wire(u6["8"][0], u6["8"][1], u6["8"][0], u6["8"][1] - 2.54)
    s2.wire(u6["8"][0], u6["8"][1] - 2.54, 180.34, u6["8"][1] - 2.54)
    s2.pwr("+5V", 180.34, u6["8"][1] - 5.08)
    s2.wire(180.34, u6["8"][1] - 5.08, 180.34, u6["8"][1] - 2.54); s2.junction(180.34, u6["8"][1] - 2.54)

    s2.wire(u6["5"][0], u6["5"][1], u6["5"][0], u6["5"][1] + 2.54)
    s2.wire(u6["5"][0], u6["5"][1] + 2.54, 180.34, u6["5"][1] + 2.54)
    s2.pwr("GND", 180.34, u6["5"][1] + 5.08)
    s2.wire(180.34, u6["5"][1] + 2.54, 180.34, u6["5"][1] + 5.08); s2.junction(180.34, u6["5"][1] + 2.54)

    c25 = s2.place("Device:C", "C25", "100nF", 180.34, uy, footprint=FP_C0603, mpn="CC0603KRX7R9BB104", lcsc="C14663", ref_off=(3.5, -1.5), val_off=(3.5, 1.5))
    s2.wire(180.34, u6["8"][1] - 2.54, c25["1"][0], c25["1"][1])
    s2.wire(c25["2"][0], c25["2"][1], 180.34, u6["5"][1] + 2.54)

    # Pull-ups to +3V3 on VO1(7)->MCU_MISO and VO2(6)->MCU_PRINT_RDY_N
    r23 = s2.place("Device:R", "R23", "1k", 165.10, u6["7"][1] - 7.62, footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    r24 = s2.place("Device:R", "R24", "1k", 154.94, u6["6"][1] - 7.62, footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190", ref_off=(-3.5, -1.5), val_off=(-3.5, 1.5))
    s2.wire(154.94, u6["8"][1] - 2.54, 165.10, u6["8"][1] - 2.54)
    s2.pwr("+3V3", 154.94, u6["8"][1] - 5.08)
    s2.wire(154.94, u6["8"][1] - 5.08, 154.94, u6["8"][1] - 2.54); s2.junction(154.94, u6["8"][1] - 2.54)
    s2.wire(r23["1"][0], u6["8"][1] - 2.54, r23["1"][0], r23["1"][1])
    s2.wire(r24["1"][0], u6["8"][1] - 2.54, r24["1"][0], r24["1"][1])
    s2.wire(r23["2"][0], r23["2"][1], r23["2"][0], u6["7"][1]); s2.junction(r23["2"][0], u6["7"][1])
    s2.wire(r24["2"][0], r24["2"][1], r24["2"][0], u6["6"][1]); s2.junction(r24["2"][0], u6["6"][1])

    s2.wire(139.70, u6["7"][1], u6["7"][0], u6["7"][1])
    s2.glabel("MCU_MISO", 139.70, u6["7"][1], shape="output", rot=180, justify="right")
    s2.wire(139.70, u6["6"][1], u6["6"][0], u6["6"][1])
    s2.glabel("MCU_PRINT_RDY_N", 139.70, u6["6"][1], shape="output", rot=180, justify="right")

    # Right side (Isolated) of U6:
    # Ch1: ISO_5V -> R25(470R) -> A1(1), C1(2) <- ISO_MISO (from U13 74HCT165 Q7)
    # Ch2: ISO_5V -> R26(470R) -> A2(4), C2(3) <- Q1(AO3400A) Drain, Source -> ISO_GND, Gate <- R27(1k) <- SKB_34_PRINT_LVL (+ R28 100k pulldown)
    r25 = s2.place("Device:R", "R25", "470R", 223.52, u6["1"][1], rot=90, footprint=FP_R0603, mpn="0603WAF4700T5E", lcsc="C23179", ref_off=(0, -3.0), val_off=(0, 3.0))
    r26 = s2.place("Device:R", "R26", "470R", 223.52, u6["4"][1], rot=90, footprint=FP_R0603, mpn="0603WAF4700T5E", lcsc="C23179", ref_off=(0, -3.0), val_off=(0, 3.0))
    s2.wire_path([u6["1"], r25["1"]])
    s2.wire_path([u6["4"], r26["1"]])
    s2.wire_path([r25["2"], (236.22, r25["2"][1]), (236.22, r26["2"][1]), r26["2"]])
    s2.pwr("ISO_5V", 236.22, r25["2"][1] - 2.54)
    s2.wire(236.22, r25["2"][1] - 2.54, 236.22, r25["2"][1]); s2.junction(236.22, r25["2"][1])

    # C1(2) -> ISO_MISO
    s2.wire(u6["2"][0], u6["2"][1], 259.08, u6["2"][1])
    s2.glabel("ISO_MISO", 259.08, u6["2"][1], shape="input", rot=0, justify="left")

    # Q1 AO3400A buffer for PRINT_LEVEL -> U6 C2(3)
    q1 = s2.place("Transistor_FET:AO3400A", "Q1", "AO3400A", 259.08, 241.30, mirror="y",
                  footprint="Package_TO_SOT_SMD:SOT-23", mpn="AO3400A", lcsc="C20917",
                  ref_off=(0, -7.5), val_off=(0, 8.5))
    # mirror="y": G(1) is RIGHT (+5.08, 0), D(3) is TOP-LEFT (-2.54, -5.08), S(2) is BOT-LEFT (-2.54, +5.08)
    s2.wire_path([u6["3"], (q1["3"][0], u6["3"][1]), q1["3"]])
    s2.wire_path([q1["2"], (q1["2"][0], q1["2"][1] + 2.54)])
    s2.pwr("ISO_GND", q1["2"][0], q1["2"][1] + 2.54)

    r27 = s2.place("Device:R", "R27", "1k", 281.94, q1["1"][1], rot=90, footprint=FP_R0603, mpn="0603WAF1001T5E", lcsc="C21190", ref_off=(0, -3.0), val_off=(0, 3.0))
    r28 = s2.place("Device:R", "R28", "100k", 271.78, q1["1"][1] + 7.62, footprint=FP_R0603, mpn="0603WAF1003T5E", lcsc="C25803", ref_off=(3.5, -1.5), val_off=(3.5, 1.5))
    s2.wire_path([q1["1"], r27["1"]])
    s2.wire_path([(271.78, q1["1"][1]), r28["1"]]); s2.junction(271.78, q1["1"][1])
    s2.wire_path([r28["2"], (271.78, r28["2"][1] + 2.54)])
    s2.pwr("ISO_GND", 271.78, r28["2"][1] + 2.54)
    s2.wire_path([r27["2"], (297.18, r27["2"][1])])
    s2.glabel("SKB_34_PRINT_LVL", 297.18, r27["2"][1], shape="input", rot=0, justify="left")

    s2.write()

    # --------------------------------------------------------------------------
    # SHEET 3: Shift Registers (5x 74HCT165, 2x 74HCT595), 9x RN, & DD-50P J1
    # --------------------------------------------------------------------------
    s3 = SchematicBuilder(
        "solartron_io.kicad_sch",
        "Solartron 7075 Interface - Shift Registers & DD-50P Connector",
        3, 3, root_u, io_u, paper="A3"
    )

    s3.text("ISOLATED PISO SHIFT REGISTERS (5x 74HCT165: 36 SOLARTRON OUTPUTS)", 20, 18, size=1.8, bold=True)

    # Place 5x 74HCT165 in two neat rows on left/center:
    # Row 1: U9, U10, U11 at y = 66.04, x = 55.88, 121.92, 187.96
    # Row 2: U12, U13 at y = 149.86, x = 55.88, 121.92
    piso_specs = [
        ("U9",  55.88,  66.04, [1,2,3,4,5,6,7,8],        "ISO_GND",  "SR165_Q0", "C26"),
        ("U10", 121.92, 66.04, [9,10,11,12,13,14,15,16], "SR165_Q0", "SR165_Q1", "C27"),
        ("U11", 187.96, 66.04, [17,18,19,20,21,22,23,24],"SR165_Q1", "SR165_Q2", "C28"),
        ("U12", 55.88,  149.86,[25,26,27,28,29,30,31,32],"SR165_Q2", "SR165_Q3", "C29"),
        ("U13", 121.92, 149.86,[33,34,35,36,None,None,None,None], "SR165_Q3", "ISO_MISO", "C30"),
    ]
    d_pins_165 = ["11", "12", "13", "14", "3", "4", "5", "6"]  # D0..D7

    for uref, ux, uy, skb_list, ds_src, q7_dst, cdec in piso_specs:
        u = s3.place("74xx:74HC165", uref, "74HCT165", ux, uy,
                     footprint=FP_SOIC16, mpn="74HCT165D,653", lcsc="C456131",
                     ref_off=(-6.5, -20.0), val_off=(6.5, -20.0))
        # Power & decoupling
        s3.pwr("ISO_5V", u["16"][0], u["16"][1] - 2.54); s3.wire(u["16"][0], u["16"][1], u["16"][0], u["16"][1] - 2.54)
        s3.pwr("ISO_GND", u["8"][0], u["8"][1] + 2.54); s3.wire(u["8"][0], u["8"][1], u["8"][0], u["8"][1] + 2.54)
        c = s3.place("Device:C", cdec, "100nF", ux + 17.78, uy - 5.08, footprint=FP_C0603, mpn="CC0603KRX7R9BB104", lcsc="C14663", ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
        s3.pwr("ISO_5V", c["1"][0], c["1"][1] - 2.54); s3.wire(c["1"][0], c["1"][1], c["1"][0], c["1"][1] - 2.54)
        s3.pwr("ISO_GND", c["2"][0], c["2"][1] + 2.54); s3.wire(c["2"][0], c["2"][1], c["2"][0], c["2"][1] + 2.54)

        # DS (pin 10)
        if ds_src == "ISO_GND":
            s3.wire(u["10"][0], u["10"][1], u["10"][0] - 5.08, u["10"][1])
            s3.wire(u["10"][0] - 5.08, u["10"][1], u["10"][0] - 5.08, u["10"][1] - 5.08)
            s3.pwr("ISO_GND", u["10"][0] - 5.08, u["10"][1] - 5.08, rot=180)
        else:
            s3.wire(u["10"][0], u["10"][1], u["10"][0] - 7.62, u["10"][1])
            s3.label(ds_src, u["10"][0] - 7.62, u["10"][1], justify="right")

        # Q7 (pin 9) & ~Q7 (pin 7)
        s3.wire(u["9"][0], u["9"][1], u["9"][0] + 7.62, u["9"][1])
        if q7_dst == "ISO_MISO":
            s3.glabel("ISO_MISO", u["9"][0] + 7.62, u["9"][1], shape="output", rot=0, justify="left")
        else:
            s3.label(q7_dst, u["9"][0] + 7.62, u["9"][1], justify="left")
        s3.no_connect(*u["7"])

        # Control pins: ~PL (1), CP (2), ~CE (15 -> ISO_GND)
        s3.wire(u["1"][0], u["1"][1], u["1"][0] - 10.16, u["1"][1])
        s3.glabel("ISO_165_PL_N", u["1"][0] - 10.16, u["1"][1], shape="input", rot=180, justify="right")
        s3.wire(u["2"][0], u["2"][1], u["2"][0] - 10.16, u["2"][1])
        s3.glabel("ISO_SCK", u["2"][0] - 10.16, u["2"][1], shape="input", rot=180, justify="right")
        s3.wire(u["15"][0], u["15"][1], u["15"][0] - 5.08, u["15"][1])
        s3.pwr("ISO_GND", u["15"][0] - 5.08, u["15"][1] + 2.54)
        s3.wire(u["15"][0] - 5.08, u["15"][1], u["15"][0] - 5.08, u["15"][1] + 2.54)

        # Data inputs D0..D7
        unused_pts = []
        for dp, skb_p in zip(d_pins_165, skb_list):
            px, py = u[dp]
            if skb_p is not None:
                s3.wire(px, py, px - 12.70, py)
                s3.label(f"PISO_{skb_p:02d}", px - 12.70, py, justify="right")
            else:
                s3.wire(px, py, px - 5.08, py)
                unused_pts.append((px - 5.08, py))
        if unused_pts:
            ux_bus = unused_pts[0][0]
            y_top = min(p[1] for p in unused_pts)
            y_bot = max(p[1] for p in unused_pts) + 2.54
            s3.wire(ux_bus, y_top, ux_bus, y_bot)
            s3.pwr("ISO_GND", ux_bus, y_bot)

    # --- 2x SIPO Shift Registers (U7, U8: 74HCT595 -> 13 Solartron Command Inputs) ---
    s3.text("ISOLATED SIPO SHIFT REGISTERS (2x 74HCT595: 13 SOLARTRON INPUTS)", 20, 198, size=1.8, bold=True)
    sipo_specs = [
        ("U7", 50.80,  238.76, [38,39,40,41,42,43,44,45], "ISO_MOSI", "SR595_Q0", "C31"),
        ("U8", 137.16, 238.76, [46,47,48,49,50,None,None,None], "SR595_Q0", None, "C32"),
    ]
    q_pins_595 = ["15", "1", "2", "3", "4", "5", "6", "7"]  # QA..QH

    for uref, ux, uy, skb_list, ser_src, qh_dst, cdec in sipo_specs:
        u = s3.place("74xx:74HCT595", uref, "74HCT595", ux, uy,
                     footprint=FP_SOIC16, mpn="74HCT595D,118", lcsc="C282339",
                     ref_off=(-6.5, -15.0), val_off=(6.5, -15.0))
        s3.pwr("ISO_5V", u["16"][0], u["16"][1] - 2.54); s3.wire(u["16"][0], u["16"][1], u["16"][0], u["16"][1] - 2.54)
        s3.pwr("ISO_GND", u["8"][0], u["8"][1] + 2.54); s3.wire(u["8"][0], u["8"][1], u["8"][0], u["8"][1] + 2.54)
        c = s3.place("Device:C", cdec, "100nF", ux + 17.78, uy - 22.86, footprint=FP_C0603, mpn="CC0603KRX7R9BB104", lcsc="C14663", ref_off=(3.2, -1.5), val_off=(3.2, 1.5))
        s3.pwr("ISO_5V", c["1"][0], c["1"][1] - 2.54); s3.wire(c["1"][0], c["1"][1], c["1"][0], c["1"][1] - 2.54)
        s3.pwr("ISO_GND", c["2"][0], c["2"][1] + 2.54); s3.wire(c["2"][0], c["2"][1], c["2"][0], c["2"][1] + 2.54)

        # SER (14)
        s3.wire(u["14"][0], u["14"][1], u["14"][0] - 12.70, u["14"][1])
        if ser_src == "ISO_MOSI":
            s3.glabel("ISO_MOSI", u["14"][0] - 12.70, u["14"][1], shape="input", rot=180, justify="right")
        else:
            s3.label(ser_src, u["14"][0] - 12.70, u["14"][1], justify="right")

        # Control inputs: SRCLK(11), ~SRCLR(10), RCLK(12), ~OE(13)
        for cp, gname in [("11", "ISO_SCK"), ("10", "ISO_595_SRCLR_N"), ("12", "ISO_595_RCLK"), ("13", "ISO_595_OE_N")]:
            s3.wire(u[cp][0], u[cp][1], u[cp][0] - 12.70, u[cp][1])
            s3.glabel(gname, u[cp][0] - 12.70, u[cp][1], shape="input", rot=180, justify="right")

        # Outputs QA..QH -> direct to Solartron SKB pins 38..50
        for qp, skb_p in zip(q_pins_595, skb_list):
            px, py = u[qp]
            if skb_p is not None:
                s3.wire(px, py, px + 7.62, py)
                s3.label(f"SKB_{skb_p:02d}_{SKB_PIN_NAMES[skb_p]}", px + 7.62, py, justify="left")
            else:
                s3.no_connect(px, py)

        # QH' (pin 9)
        if qh_dst:
            s3.wire(u["9"][0], u["9"][1], u["9"][0] + 10.16, u["9"][1])
            s3.label(qh_dst, u["9"][0] + 10.16, u["9"][1], justify="left")
        else:
            s3.no_connect(*u["9"])

    # --- 9x 1k 4-Element Resistor Arrays (RN1..RN9: SKB 1..36 -> PISO 1..36) ---
    s3.text("INPUT PROTECTION RESISTOR ARRAYS (9x 4x1k, SKB 1-36 -> PISO)", 210, 118, size=1.5, bold=True)
    for idx in range(9):
        col = idx % 2
        row = idx // 2
        rx = 228.60 + col * 53.34
        ry = 134.62 + row * 30.48
        rn = s3.place("Device:R_Pack04", f"RN{idx+1}", "4x1k", rx, ry, rot=90,
                      footprint=FP_RARR, mpn="4D03WGJ0102T5E", lcsc="C20197",
                      ref_off=(0, -8.5), val_off=(0, 8.5))
        pairs = [("1", "8"), ("2", "7"), ("3", "6"), ("4", "5")]
        for k, (pa, pb) in enumerate(pairs):
            skb_p = idx * 4 + k + 1
            # Right pin (pa) = SKB_xx, Left pin (pb) = PISO_xx
            s3.wire(rn[pa][0], rn[pa][1], rn[pa][0] + 6.35, rn[pa][1])
            if skb_p == 34:
                s3.glabel("SKB_34_PRINT_LVL", rn[pa][0] + 6.35, rn[pa][1], shape="input", rot=0, justify="left")
            else:
                s3.label(f"SKB_{skb_p:02d}", rn[pa][0] + 6.35, rn[pa][1], justify="left")
            s3.wire(rn[pb][0], rn[pb][1], rn[pb][0] - 6.35, rn[pb][1])
            s3.label(f"PISO_{skb_p:02d}", rn[pb][0] - 6.35, rn[pb][1], justify="right")

    # --- DD-50P Vertical Male D-Sub Connector J1 (Right side of Sheet 3) ---
    s3.text("SOLARTRON 70754 50-WAY D-SUB (SKB MATING PLUG, BOTTOM SIDE)", 305, 18, size=1.8, bold=True)
    j1 = s3.place("solartron_7075:DD50P_Vertical", "J1", "DD50P364TXLF", 355.60, 144.78,
                  footprint="solartron_7075:DSUB-50_Pins_Vertical_P2.77x2.84mm_MountingHoles",
                  mpn="DD50P364TXLF", lcsc="",
                  ref_off=(-12.0, -35.5), val_off=(12.0, -35.5))

    # Connect pins 1..25 (Left side of J1)
    for p in range(1, 26):
        px, py = j1[str(p)]
        s3.wire(px, py, px - 15.24, py)
        s3.label(f"SKB_{p:02d}", px - 15.24, py, justify="right")

    # Connect pins 26..50 (Right side of J1)
    for p in range(26, 51):
        px, py = j1[str(p)]
        if p <= 36:
            s3.wire(px, py, px + 15.24, py)
            if p == 34:
                # Single global label connecting J1.34, RN9.2, and Sheet 2 Q1 interrupt buffer
                s3.glabel("SKB_34_PRINT_LVL", px + 15.24, py, shape="output", rot=0, justify="left")
            else:
                s3.label(f"SKB_{p:02d}", px + 15.24, py, justify="left")
        elif p == 37:
            # Pin 37: EARTH / Logic '0' level -> ISO_GND (cleanly to the right)
            s3.wire(px, py, px + 7.62, py)
            s3.label("ISO_GND", px + 7.62, py, justify="left")
        else:
            # Pins 38..50: Command inputs from 74HCT595 U7, U8
            s3.wire(px, py, px + 15.24, py)
            s3.label(f"SKB_{p:02d}_{SKB_PIN_NAMES[p]}", px + 15.24, py, justify="left")

    s3.write()

    # Summary of BOM across all 3 sheets
    all_bom = s1.bom_entries + s2.bom_entries + s3.bom_entries
    print(f"Total BOM components: {len(all_bom)}")

if __name__ == "__main__":
    write_dd50p_footprint()
    write_custom_sym_lib()
    write_lib_tables_and_project()
    build_all_schematics()
