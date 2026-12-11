import pcbnew, sys, re
sys.path.insert(0,'/home/claude/sch')
from sexp import load, val
ses,dst=sys.argv[1],sys.argv[2]
OX,OY=100.0,60.0
b=pcbnew.LoadBoard('/home/claude/sch/out/synthe_hybride.kicad_pcb')
def P(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x/10000.0),pcbnew.FromMM(-y/10000.0))
r=load(ses)
routes=[x for x in r if isinstance(x,list) and x[0]=='routes'][0]
nw=[x for x in routes if isinstance(x,list) and x[0]=='network_out'][0]
ntr=nv=0; missing=set()
for net in nw[1:]:
    if not (isinstance(net,list) and net[0]=='net'): continue
    name=val(net[1]); ni=b.FindNet(name)
    if ni is None: missing.add(name); continue
    for el in net[2:]:
        if not isinstance(el,list): continue
        if el[0]=='wire':
            path=[x for x in el if isinstance(x,list) and x[0]=='path'][0]
            layer={'F.Cu':pcbnew.F_Cu,'B.Cu':pcbnew.B_Cu}[val(path[1])]; w=float(path[2])
            pts=[(float(path[i]),float(path[i+1])) for i in range(3,len(path),2)]
            for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
                t=pcbnew.PCB_TRACK(b); t.SetStart(P(x1,y1)); t.SetEnd(P(x2,y2)); t.SetWidth(pcbnew.FromMM(w/10000.0)); t.SetLayer(layer); t.SetNet(ni); b.Add(t); ntr+=1
        elif el[0]=='via':
            m=re.search(r'_(\d+):(\d+)_um',val(el[1])); d,dr=int(m.group(1)),int(m.group(2))
            v=pcbnew.PCB_VIA(b); v.SetPosition(P(float(el[2]),float(el[3]))); v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetWidth(pcbnew.FromMM(d/1000.0)); v.SetDrill(pcbnew.FromMM(dr/1000.0)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(ni); b.Add(v); nv+=1
print('segments importes',ntr,'vias',nv,'nets absents',missing)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.BuildConnectivity()
print('connexions non routees apres import et remplissage :',b.GetConnectivity().GetUnconnectedCount(False))
trk=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
print('longueur totale pistes %.0f mm'%sum(pcbnew.ToMM(t.GetLength()) for t in trk))
pcbnew.SaveBoard(dst,b)
