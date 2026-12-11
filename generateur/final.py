import sys; sys.path.insert(0,'/home/claude/sch')
from route_lib import *
src,ses,dst=sys.argv[1:4]
b=pcbnew.LoadBoard(src); n=import_ses(b,ses); print('segments/vias importes',n)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); b.BuildConnectivity()
print('connexions non routees (KiCad, apres remplissage) :',b.GetConnectivity().GetUnconnectedCount(False))
trk=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]; vias=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
print('pistes',len(trk),'vias',len(vias),'longueur %.0f mm'%sum(mm(t.GetLength()) for t in trk))
L,V=net_lengths(b,{'C1N','TB_OUT','TB','E_BUS','CV_D','A0','B0','A1','B1','A2','B2','A3','B3','A4','B4','N_SUM','V3','VCA_OUT','LAD_A4B','LAD_B4B'})
print({k:(round(v),V.get(k,0)) for k,v in sorted(L.items())})
pcbnew.SaveBoard(dst,b)
