#!/bin/bash
# usage: clean_all.sh in.kicad_pcb out.kicad_pcb
cp "$1" /tmp/ca0.kicad_pcb; n=0
for i in 1 2 3 4 5 6 7 8; do
  r=$(python3 /home/claude/sch/clean.py /tmp/ca$((i-1)).kicad_pcb /tmp/ca$i.kicad_pcb 2>&1 | grep PASS | grep -o '[0-9]*$'); n=$i
  [ "$r" = "0" ] && break
done
cp /tmp/ca$n.kicad_pcb "$2"; echo "nettoyage termine ($n passes)"
