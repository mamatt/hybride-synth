import pcbnew, subprocess, re, sys, os, time
sys.path.insert(0,'/home/claude/sch')
from sexp import load, val
OUT='/home/claude/sch/out'; BASE=f'{OUT}/synthe_hybride.kicad_pcb'
SENS=['C1N','TB_OUT','TB','E_BUS','CV_D','A0','B0','A1','B1','A2','B2','A3','B3','A4','B4']
ALIM={'+12V','-12V','+12V_RAW','-12V_RAW','+5V_IN','+5V_SW','+5V_DK','VBUS','VBUS_F','+3V3','+3V3_POT'}
def mm(v): return pcbnew.ToMM(v)
def strip_zones(b):
    for z in list(b.Zones()): b.Remove(z)
def keepout_front(b):
    z=pcbnew.ZONE(b); z.SetLayer(pcbnew.F_Cu)
    ol=pcbnew.SHAPE_LINE_CHAIN()
    for x,y in ((100.3,60.3),(199.7,60.3),(199.7,159.7),(100.3,159.7)): ol.Append(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
    ol.SetClosed(True); z.Outline().AddOutline(ol)
    z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
    b.Add(z)
def only_nets(b,keep):
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetname() not in keep: pd.SetNetCode(0)
def export_dsn(b,path,mode,fix_nets=None,keepout=False):
    pcbnew.ExportSpecctraDSN(b,path)
    s=open(path).read()
    if keepout:
        k=''.join('    (keepout "" (polygon %s 0 100300 -60300 199700 -60300 199700 -159700 100300 -159700))\n'%l for l in ('F.Cu','In1.Cu','In2.Cu'))
        i=s.index('    (via ')
        s=s[:i]+k+s[i:]
    a=s.index('    (class kicad_default'); e=s.index('  (wiring')
    nets=re.search(r'\(class kicad_default "" (.*?)\n      \(circuit',s[a:e],re.S).group(1).split()
    vname=re.search(r'\(via "?(Via\[[^"\s)]+)"?\)',s).group(1)
    def cls(name,ns,w,c): return f'    (class {name} "" {" ".join(ns)}\n      (circuit\n        (use_via {vname})\n      )\n      (rule\n        (width {w})\n        (clearance {c})\n      )\n    )\n'
    if mode=='sens':
        new=cls('kicad_default',nets,200,250.1)+'  )\n'
    else:
        sens=set(SENS)
        nd=[n for n in nets if n not in ALIM and n not in sens]
        new=cls('kicad_default',nd,180,150.1)+cls('Alim',[n for n in nets if n in ALIM],400,200.1)+cls('Analogique_sensible',[n for n in nets if n in sens],200,250.1)+'  )\n'
    s=s[:a]+new+s[e:]
    if fix_nets:
        # fige les fils des nets sensibles deja routes
        def fix(m):
            blk=m.group(0)
            for n in fix_nets:
                if re.search(r'\(net %s\)'%re.escape(n),blk): return blk.replace('(type route)','(type fix)')
            return blk
        s=re.sub(r'\(wire\s*\(path[^)]*\)[^()]*(?:\([^()]*\)[^()]*)*\)',fix,s)
    open(path,'w').write(s)
def run_fr(dsn,ses,mp,mt=1,timeout=285):
    t=time.time()
    subprocess.run(f'timeout {timeout} xvfb-run -a java -Djava.awt.headless=false -jar /tmp/freerouting.jar -de {dsn} -do {ses} -mp {mp} -mt {mt} > {OUT}/fr_last.log 2>&1',shell=True)
    return os.path.exists(ses),time.time()-t
def import_ses(b,ses,lock_nets=None):
    def P(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(round(x/10.0)/1000.0),pcbnew.FromMM(-round(y/10.0)/1000.0))
    r=load(ses); routes=[x for x in r if isinstance(x,list) and x[0]=='routes'][0]
    nw=[x for x in routes if isinstance(x,list) and x[0]=='network_out'][0]
    ntr=nv=0
    for net in nw[1:]:
        if not (isinstance(net,list) and net[0]=='net'): continue
        name=val(net[1]); ni=b.FindNet(name)
        if ni is None: continue
        for el in net[2:]:
            if not isinstance(el,list): continue
            if el[0]=='wire':
                path=[x for x in el if isinstance(x,list) and x[0]=='path'][0]
                layer={'F.Cu':pcbnew.F_Cu,'B.Cu':pcbnew.B_Cu,'In1.Cu':pcbnew.In1_Cu,'In2.Cu':pcbnew.In2_Cu}[val(path[1])]; w=float(path[2])
                pts=[(float(path[i]),float(path[i+1])) for i in range(3,len(path),2)]
                for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
                    if (round(x1/10.0),round(y1/10.0))==(round(x2/10.0),round(y2/10.0)): continue
                    t=pcbnew.PCB_TRACK(b); t.SetStart(P(x1,y1)); t.SetEnd(P(x2,y2)); t.SetWidth(pcbnew.FromMM(w/10000.0)); t.SetLayer(layer); t.SetNet(ni)
                    if lock_nets and name in lock_nets: t.SetLocked(True)
                    b.Add(t); ntr+=1
            elif el[0]=='via':
                m=re.search(r'_(\d+):(\d+)_um',val(el[1])); d,dr=int(m.group(1)),int(m.group(2))
                v=pcbnew.PCB_VIA(b); v.SetPosition(P(float(el[2]),float(el[3]))); v.SetViaType(pcbnew.VIATYPE_THROUGH)
                v.SetWidth(pcbnew.FromMM(d/1000.0)); v.SetDrill(pcbnew.FromMM(dr/1000.0)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(ni)
                pass
                b.Add(v); nv+=1
    return ntr,nv
def net_lengths(b,nets):
    L={}; V={}
    for t in b.GetTracks():
        n=t.GetNetname()
        if n in nets:
            if t.Type()==pcbnew.PCB_VIA_T: V[n]=V.get(n,0)+1
            else: L[n]=L.get(n,0)+mm(t.GetLength())
    return L,V
