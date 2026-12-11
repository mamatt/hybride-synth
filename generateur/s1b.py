import sys; sys.path.insert(0,'/home/claude/sch')
from route_lib import *
S1A=['C1N','TB_OUT','CV_D','A0','B0','A1','B1','A2','B2','A3','B3','A4','B4']; S1B=['TB','E_BUS']
b=pcbnew.LoadBoard('/tmp/s1a.kicad_pcb'); only_nets(b,set(S1A+S1B)); strip_zones(b)
export_dsn(b,f'{OUT}/s1b.dsn','sens',fix_nets=S1A)
ok,t=run_fr(f'{OUT}/s1b.dsn',f'{OUT}/s1b.ses',3); print('1b',ok,'%.0f s'%t)
