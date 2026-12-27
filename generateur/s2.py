import sys; sys.path.insert(0,'/home/claude/sch')
from route_lib import *
src,tag,mp=sys.argv[1],sys.argv[2],int(sys.argv[3])
fixed=['C1N','TB_OUT','CV_D','A0','B0','A1','B1','A2','B2','A3','B3','A4','B4']
b=pcbnew.LoadBoard(src)   # 4 couches : les plans internes restent dans le DSN
export_dsn(b,f'{OUT}/{tag}.dsn','rest',fix_nets=fixed)
ok,t=run_fr(f'{OUT}/{tag}.dsn',f'{OUT}/{tag}.ses',mp); print(tag,ok,'%.0f s'%t)
