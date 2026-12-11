import pcbnew, os, re, sys
OUT='/home/claude/sch/out'
src=sys.argv[1] if len(sys.argv)>1 else f'{OUT}/synthe_hybride.kicad_pcb'
b=pcbnew.LoadBoard(src)
for z in list(b.Zones()): b.Remove(z)            # pas de plans pendant l'autoroutage : les deux couches servent au routage
dsn=f'{OUT}/route.dsn'; pcbnew.ExportSpecctraDSN(b,dsn)
s=open(dsn).read()
a=s.index('    (class kicad_default'); e=s.index('  (wiring')
nets=re.search(r'\(class kicad_default "" (.*?)\n      \(circuit',s[a:e],re.S).group(1).split()
alim={'+12V','-12V','+12V_RAW','-12V_RAW','+5V_IN','+5V_SW','+5V_DK','VBUS','VBUS_F','+3V3','+3V3_POT'}
sens={'C1N','CV_D','TB','TB_OUT','E_BUS','A0','B0','A1','B1','A2','B2','A3','B3','A4','B4','N_SUM','V3','V3_DIV','LAD_A4B','LAD_B4B','IABC_A','IABC_B'}
def cls(name,ns,w,c): return f'    (class {name} "" {" ".join(ns)}\n      (circuit\n        (use_via Via[0-1]_600:300_um)\n      )\n      (rule\n        (width {w})\n        (clearance {c})\n      )\n    )\n'
nd=[n for n in nets if n not in alim and n not in sens]
new=cls('kicad_default',nd,180,150.1)+cls('Alim',[n for n in nets if n in alim],400,200.1)+cls('Analogique_sensible',[n for n in nets if n in sens],200,250.1)+'  )\n'
open(f'{OUT}/route_cls.dsn','w').write(s[:a]+new+s[e:]); print('dsn pret, plans retires')
