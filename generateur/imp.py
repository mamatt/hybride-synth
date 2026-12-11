import sys; sys.path.insert(0,'/home/claude/sch')
from route_lib import *
ses,dst,locks=sys.argv[1],sys.argv[2],set(sys.argv[3].split(','))
src=sys.argv[4] if len(sys.argv)>4 else BASE
b=pcbnew.LoadBoard(src); n=import_ses(b,ses,lock_nets=locks); print('segments/vias',n)
L,V=net_lengths(b,locks); print({k:round(v) for k,v in L.items()},V); pcbnew.SaveBoard(dst,b)
