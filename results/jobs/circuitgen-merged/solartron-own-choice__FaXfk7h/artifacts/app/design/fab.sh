set -eu
cd "$(dirname "$0")"
python3 board.py place
g++ -O3 route.cpp -o /tmp/route
/tmp/route $(cat order) <geom >tracks
python3 board.py
cat drc.txt
grep -q 'Found 0 DRC violations' drc.txt
grep -q 'Found 0 unconnected' drc.txt
mkdir -p fab
kicad-cli pcb export gerbers -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,F.Paste,Edge.Cuts --subtract-soldermask -o fab/ SKB.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th -u mm -o fab/ SKB.kicad_pcb
for layer in F.Cu In1.Cu In2.Cu B.Cu F.Silkscreen B.Silkscreen;do
kicad-cli pcb export pdf -l "$layer,Edge.Cuts" --black-and-white -o "/tmp/$layer.pdf" SKB.kicad_pcb
done
python3 export.py
python3 prints.py
python3 pcbprints.py
python3 eeschema.py
kicad-cli sch export netlist --format kicadxml -o /tmp/SKB.xml SKB.kicad_sch
python3 check.py > validation.txt
cat validation.txt
