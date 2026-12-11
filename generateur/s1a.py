import sys; sys.path.insert(0,'/home/claude/sch')
from route_lib import *
S1A=['C1N','TB_OUT','CV_D','A0','B0','A1','B1','A2','B2','A3','B3','A4','B4']
b=pcbnew.LoadBoard(BASE); only_nets(b,set(S1A)); strip_zones(b)
export_dsn(b,f'{OUT}/s1a.dsn','sens',keepout=True)
ok,t=run_fr(f'{OUT}/s1a.dsn',f'{OUT}/s1a.ses',3); print('1a',ok,'%.0f s'%t)
