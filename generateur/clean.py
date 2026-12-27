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
def via_pass():
    zones=[z for z in b.Zones()]
    tr=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
    ends=collections.defaultdict(set)
    for t in tr:
        for p in (t.GetStart(),t.GetEnd()): ends[(key(p),t.GetNetname())].add(t.GetLayer())
    rm=[]
    for v in [t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]:
        net=v.GetNetname(); k=key(v.GetPosition()); layers=set(ends.get((k,net),set()))
        for pd in pads[net]:
            if pd.HitTest(v.GetPosition(),pcbnew.FromMM(0.01)): layers|={pcbnew.F_Cu,pcbnew.B_Cu} if pd.GetAttribute()==pcbnew.PAD_ATTRIB_PTH else {l for l in (pcbnew.F_Cu,pcbnew.B_Cu) if pd.GetLayerSet().Contains(l)}
        for z in zones:
            if z.GetNetname()==net and z.Outline().Contains(v.GetPosition()): layers.add(z.GetLayer())
        if len(layers)<2: rm.append(v)
    for v in rm: b.Remove(v)
    return len(rm)
mode=sys.argv[3] if len(sys.argv)>3 else 'stub'
tot=via_pass() if mode=='via' else clean_pass()
pcbnew.SaveBoard(dst,b)
print('PASS : pistes retirees',tot)
