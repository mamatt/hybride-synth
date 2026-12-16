import pcbnew, sys, collections
f=sys.argv[1]
b=pcbnew.LoadBoard(f); mm=pcbnew.ToMM
par={}
def find(a):
    par.setdefault(a,a)
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
def uni(a,b): par[find(a)]=find(b)
def key(p,l): return (round(mm(p.x),3),round(mm(p.y),3),l)
pads=collections.defaultdict(list)   # net -> [(refpad, positions)]
for fp in b.GetFootprints():
    for pd in fp.Pads():
        n=pd.GetNetname()
        if not n: continue
        tht=pd.GetAttribute()==pcbnew.PAD_ATTRIB_PTH or pd.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH
        layers=['F','B'] if tht else (['B'] if fp.GetLayer()==pcbnew.B_Cu else ['F'])
        pid=(fp.GetReference(),pd.GetNumber(),pd.GetPosition().x,pd.GetPosition().y)
        pads[n].append((pid,[key(pd.GetPosition(),l) for l in layers]))
        for k in [key(pd.GetPosition(),l) for l in layers]: find(k)
        if len(layers)==2: uni(key(pd.GetPosition(),'F'),key(pd.GetPosition(),'B'))
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_VIA_T:
        uni(key(t.GetPosition(),'F'),key(t.GetPosition(),'B'))
    else:
        l='F' if t.GetLayer()==pcbnew.F_Cu else 'B'
        uni(key(t.GetStart(),l),key(t.GetEnd(),l))
# extremites de pistes -> pastilles du meme net (test geometrique, comme KiCad)
padobjs=collections.defaultdict(list)
for fp in b.GetFootprints():
    for pd in fp.Pads():
        if pd.GetNetname(): padobjs[pd.GetNetname()].append((fp,pd))
for t in b.GetTracks():
    if t.Type()!=pcbnew.PCB_TRACE_T: continue
    l='F' if t.GetLayer()==pcbnew.F_Cu else 'B'
    for p in (t.GetStart(),t.GetEnd()):
        for fp,pd in padobjs.get(t.GetNetname(),[]):
            if pd.GetLayerSet().Contains(t.GetLayer()) and pd.HitTest(p,pcbnew.FromMM(0.01)):
                uni(key(p,l),key(pd.GetPosition(),l))
# zones (plan F.Cu rempli suppose conducteur sur tout le polygone)
for z in b.Zones():
    net=z.GetNetname(); ol=z.Outline()
    pn=('PLANE',net); find(pn)
    allk=[k for k in list(par.keys()) if isinstance(k,tuple) and len(k)==3 and k[2]=='F']
    # points du net uniquement : pastilles/vias connectes au net de la zone
    for pid,ks in pads.get(net,[]):
        for k in ks:
            if k[2]=='F' and ol.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(k[0]),pcbnew.FromMM(k[1]))): uni(k,pn)
    for t in b.GetTracks():
        if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()==net and ol.Contains(t.GetPosition()): uni(key(t.GetPosition(),'F'),pn)
tot=0; res=[]
for net,pl in pads.items():
    comps=set(find(ks[0]) for pid,ks in pl)
    if len(comps)>1: res.append((net,len(comps)-1)); tot+=len(comps)-1
res.sort(key=lambda x:-x[1])
print('liaisons manquantes (estimation par union-find) :',tot,'sur',len(res),'nets')
print(res[:40])
