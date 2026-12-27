#!/bin/bash
# usage: clean_all.sh in.kicad_pcb out.kicad_pcb  (alterne retrait des bouts de piste et des vias isoles, un processus par passe)
cp "$1" /tmp/ca0.kicad_pcb; n=0; zero=0
for i in $(seq 1 12); do
  if [ $((i%2)) -eq 1 ]; then mode=stub; else mode=via; fi
  r=$(python3 /home/claude/sch/clean.py /tmp/ca$((i-1)).kicad_pcb /tmp/ca$i.kicad_pcb $mode 2>&1 | grep PASS | grep -o '[0-9]*$'); n=$i
  if [ "$r" = "0" ]; then zero=$((zero+1)); else zero=0; fi
  [ $zero -ge 2 ] && break
done
cp /tmp/ca$n.kicad_pcb "$2"; echo "nettoyage termine ($n passes)"
