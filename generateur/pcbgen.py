import sys, math, json
sys.path.insert(0,'/home/claude/sch')
import pcbnew
import circuit as C
FPDIR='/usr/share/kicad/footprints'
OX,OY=100.0,60.0          # decalage de la carte dans la page KiCad
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(OX+x),pcbnew.FromMM(OY+y))
def mm(v): return pcbnew.ToMM(v)
board=pcbnew.BOARD()
board.SetCopperLayerCount(4)
# ---------- nets ----------
netinfo={}
def getnet(name):
    if name not in netinfo:
        n=pcbnew.NETINFO_ITEM(board,name); board.Add(n); netinfo[name]=n
    return netinfo[name]
# ---------- contour ----------
def seg(x1,y1,x2,y2,layer=pcbnew.Edge_Cuts,w=0.15):
    s=pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetWidth(pcbnew.FromMM(w))
    s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); board.Add(s)
for a,b,c,d in ((0,0,100,0),(100,0,100,100),(100,100,0,100),(0,100,0,0)): seg(a,b,c,d)
def text(x,y,t,layer=pcbnew.Cmts_User,size=1.5):
    tx=pcbnew.PCB_TEXT(board); tx.SetText(t); tx.SetLayer(layer); tx.SetPosition(V(x,y)); tx.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size),pcbnew.FromMM(size))); board.Add(tx)
def rect(x1,y1,x2,y2,layer=pcbnew.Dwgs_User):
    for a,b,c,d in ((x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1)): seg(a,b,c,d,layer,0.1)
# ---------- empreintes ----------
FP={}
def make(p):
    lib,name=p['fp'].split(':')
    fp=pcbnew.FootprintLoad(f'{FPDIR}/{lib}.pretty',name)
    fp.SetReference(p['ref']); fp.SetValue(p['value'])
    for pad in fp.Pads():
        pn=pad.GetNumber()
        net=p['pins'].get(pn)
        if net and net!='NC': pad.SetNet(getnet(net))
    board.Add(fp); FP[p['ref']]=fp
    return fp
SKIP=lambda p: p['libid'].startswith('power:')
for p in C.parts:
    if SKIP(p): continue
    make(p)
print(len(FP),'empreintes creees')
def padpos(fp,num):
    for pad in fp.Pads():
        if pad.GetNumber()==str(num): return (mm(pad.GetPosition().x)-OX,mm(pad.GetPosition().y)-OY)
def place(ref,x,y,rot=0,back=False):
    fp=FP[ref]
    fp.SetPosition(V(x,y)); fp.SetOrientationDegrees(0)
    if back and fp.GetLayer()==pcbnew.F_Cu: fp.Flip(V(x,y),True)
    fp.SetOrientationDegrees(rot) if not back else fp.SetOrientationDegrees(rot)
    return fp
def align_pads(ref,pa,pb,direction,target,back=False,pos=(50,50)):
    """cherche la rotation qui oriente le vecteur pad pa -> pad pb dans 'direction' (dx,dy), puis cale pa sur target"""
    fp=FP[ref]
    for rot in (0,90,180,270):
        place(ref,pos[0],pos[1],rot,back)
        a=padpos(fp,pa); b=padpos(fp,pb); v=(b[0]-a[0],b[1]-a[1]); n=math.hypot(*v)
        if n>0 and (v[0]/n)*direction[0]+(v[1]/n)*direction[1]>0.99:
            a=padpos(fp,pa); fp.Move(pcbnew.VECTOR2I(pcbnew.FromMM(target[0]-a[0]),pcbnew.FromMM(target[1]-a[1]))); return rot
    raise Exception('rotation introuvable '+ref)
refs={p['role']:p['ref'] for p in C.parts if p['role']}
def R_(role): 
    m=[p['ref'] for p in C.parts if p['role']==role]; assert m,role; return m[0]
exec(open('/home/claude/sch/placement.py').read())
# references et valeurs : couche Fab (evite les avertissements de serigraphie), trous M3 sans texte
for r,fp in FP.items():
    back=fp.GetLayer()==pcbnew.B_Cu
    fp.Reference().SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab)
    fp.Value().SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab); fp.Value().SetVisible(False)
    if r.startswith('H'): fp.Reference().SetVisible(False)
board.Save('/home/claude/sch/out/synthe_hybride.kicad_pcb')
print('PCB ecrit')
