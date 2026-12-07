import sys; sys.path.insert(0,'/home/claude/sch')
import circuit as C
from libtool import pins as libpins
from collections import defaultdict
types={}
for lid in {p['libid'] for p in C.parts}:
    for q in libpins(lid): types[(lid,q['num'])]=(q['type'],q['name'])
nets=defaultdict(list)
for p in C.parts:
    for num,net in p['pins'].items():
        if net=='NC': continue
        t=types.get((p['libid'],num),('?','?'))
        nets[net].append((p['ref'],num,t[0],t[1]))
POWER={'+12V','-12V','GND','GNDA','+3V3'}
issues=0
for net,nodes in sorted(nets.items()):
    ts=[n[2] for n in nodes]
    outs=[n for n in nodes if n[2]=='output']
    pw_out=[n for n in nodes if n[2]=='power_out']
    pw_in=[n for n in nodes if n[2]=='power_in']
    real=[n for n in nodes if not n[0].startswith('#')]
    if len(real)==1 and net not in POWER:
        print('NET A UNE SEULE BROCHE :',net,real); issues+=1
    if len(outs)>1:
        # ok si une meme sortie est reliee a une entree (suiveur) : on signale seulement les sorties de composants differents
        refs={(o[0]) for o in outs}
        print('PLUSIEURS SORTIES sur',net,outs); issues+=1
    if pw_in and not pw_out and net not in POWER:
        print('PIN D ALIMENTATION SANS SOURCE :',net,pw_in); issues+=1
    if pw_in and not pw_out and net in POWER:
        # drapeau PWR_FLAG est place par ref #FLG
        if not any(n[0].startswith('#FLG') for n in nodes): print('PAS DE PWR_FLAG sur',net); issues+=1
    inputs=[n for n in nodes if n[2] in ('input',)]
    drivers=[n for n in nodes if n[2] in ('output','bidirectional','passive','power_out','tri_state','open_collector')]
    if inputs and not drivers: print('ENTREE SANS PILOTE :',net,inputs); issues+=1
print('controles termines, remarques :',issues)
# broches non connectees mais pas declarees NC
