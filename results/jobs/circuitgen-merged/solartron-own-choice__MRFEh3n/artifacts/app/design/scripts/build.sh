#!/bin/bash
# Rebuilds the whole design.  Needs KiCad 10 and a Python with numba, numpy, pypdf, reportlab that can also import pcbnew.
# usage: PY=/path/to/python scripts/build.sh      (routing takes about a minute)
set -e; cd "$(dirname "$0")/.."; PY=${PY:-python3}; N=solartron_7075_interface; T=$(mktemp -d)
$PY scripts/make_lib.py; $PY scripts/make_sch.py
kicad-cli sch export netlist --format kicadsexpr -o $T/n.net $N.kicad_sch
$PY scripts/make_pro.py $T/n.net; $PY scripts/make_pcb.py $T/n.net
SEED=0 $PY scripts/router.py layout_unrouted.kicad_pcb layout_routed.kicad_pcb
$PY scripts/finish_pcb.py layout_routed.kicad_pcb $N.kicad_pcb
$PY scripts/make_pro.py $T/n.net > /dev/null      # again: saving a board from pcbnew resets the project's rules
kicad-cli pcb drc --severity-all --schematic-parity --refill-zones --save-board --exit-code-violations -o $T/drc.rpt $N.kicad_pcb; tail -5 $T/drc.rpt
$PY scripts/check_board.py $N.kicad_pcb $T/n.net; $PY scripts/export.py
$PY scripts/make_pro.py $T/n.net > /dev/null; rm -f layout_*.kicad_pr? *.kicad_prl; $PY scripts/check_output.py
