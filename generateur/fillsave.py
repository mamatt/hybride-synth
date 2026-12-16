import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1]); f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); b.BuildConnectivity()
print('liaisons ouvertes apres remplissage :',b.GetConnectivity().GetUnconnectedCount(False),'| vias',sum(1 for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T),'| pistes',sum(1 for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T))
pcbnew.SaveBoard(sys.argv[2],b)
