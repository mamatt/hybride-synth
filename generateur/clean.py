import pcbnew, sys, collections
src,dst=sys.argv[1],sys.argv[2]
b=pcbnew.LoadBoard(src); mm=pcbnew.ToMM
def key(p): return (round(mm(p.x),3),round(mm(p.y),3))
pads=collections.defaultdict(list)
for fp in b.GetFootprints():
    for pd in fp.Pads():
        if pd.GetNetname(): pads[pd.GetNetname()].append(pd)
def clean_pass():
    tr=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
    vias=collections.defaultdict(set)
    for t in b.GetTracks():
        if t.Type()==pcbnew.PCB_VIA_T: vias[t.GetNetname()].add(key(t.GetPosition()))
    ends=collections.Counter()
    for t in tr:
        for p in (t.GetStart(),t.GetEnd()): ends[(key(p),t.GetLayer(),t.GetNetname())]+=1
    rm=[]
    for t in tr:
        if key(t.GetStart())==key(t.GetEnd()): rm.append(t); continue
        for p in (t.GetStart(),t.GetEnd()):
            k=key(p); net=t.GetNetname(); ok=ends[(k,t.GetLayer(),net)]>1 or k in vias[net]
            if not ok:
                for pd in pads[net]:
                    layers=pd.GetLayerSet()
                    if layers.Contains(t.GetLayer()) and pd.HitTest(p,pcbnew.FromMM(0.01)): ok=True; break
            if not ok: rm.append(t); break
    for t in rm: b.Remove(t)
    return len(rm)
tot=clean_pass()
pcbnew.SaveBoard(dst,b)
print('PASS : pistes retirees',tot)
