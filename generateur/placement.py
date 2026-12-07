# ---------------- PLACEMENT (coordonnees carte, vue de FACE, origine en haut a gauche) ----------------
# Face avant (couche Top) : potentiometres + embase OLED. Face arriere (couche Bottom) : tout le reste.
import math
def ref_by(**kw):
    m=[p['ref'] for p in C.parts if all(p.get(k)==v for k,v in kw.items())]; return m
def bbox(fp):
    box=fp.GetBoundingBox(False,False)
    return (mm(box.GetX())-OX,mm(box.GetY())-OY,mm(box.GetRight())-OX,mm(box.GetBottom())-OY)
def is_tht(fp): return any(pd.GetAttribute()==pcbnew.PAD_ATTRIB_PTH for pd in fp.Pads())
OCC=[]   # (x0,y0,x1,y1,side) side: 'F','B' ou 'FB'
def occupy(ref,side=None):
    fp=FP[ref]; b=bbox(fp)
    s=side or ('FB' if is_tht(fp) else ('B' if fp.GetLayer()==pcbnew.B_Cu else 'F'))
    OCC.append((b[0],b[1],b[2],b[3],s,ref)); return b
# ----- face avant -----
POTS={'Potentiomètre Cutoff':(27,52),'Potentiomètre Resonance':(27,83),'Potentiomètre Mix OSC1/OSC2':(73,83),'Potentiomètre Forme d onde (Macro)':(73,52),
      'Potentiomètre Volume (taper log), sens horaire = plus fort':(84,18)}
SHAFT=(7.0,2.5)
for role,(x,y) in POTS.items():
    r=ref_by(role=role)[0]; place(r,x-SHAFT[0],y-SHAFT[1],0,False); occupy(r)
oled=ref_by(value='OLED')[0]
align_pads(oled,'1','4',(1,0),(16.34,8.8),False); occupy(oled)
holes=ref_by(libid='Mechanical:MountingHole')
for ref,(x,y) in zip(holes,((96,4),(4,39),(4,96),(96,96))): place(ref,x,y,0,False); occupy(ref)
# ----- connecteurs sur la tranche haute (face arriere) -----
j1=ref_by(ref='J1')[0]
for rot in (0,90,180,270):
    place(j1,40,3.9,rot,True)
    a=padpos(FP[j1],'A4')
    if a and a[1]>3.9+2: break
b=bbox(FP[j1])
if b[1]<0: FP[j1].Move(pcbnew.VECTOR2I(0,pcbnew.FromMM(-b[1]+0.05)))
occupy(j1)
j11=ref_by(ref='J11')[0]
rot=align_pads(j11,'T','S',(0,-1),(68.5,26.7),True,pos=(60,40)); occupy(j11)
# ----- DevKit, modules (embases sur la face arriere) -----
align_pads('J3','1','22',(1,0),(23.33,41.0),True); occupy('J3')
align_pads('J4','1','22',(1,0),(23.33,63.86),True); occupy('J4')
align_pads('J5','1','8',(0,1),(94,27),True); occupy('J5')
align_pads('J2','1','5',(0,1),(13.5,15.5),True); occupy('J2')
align_pads('J9','1','6',(1,0),(40,69),True); occupy('J9')
align_pads('J10','1','3',(1,0),(40,84.24),True); occupy('J10')
align_pads('J7','1','6',(1,0),(82,69),True); occupy('J7')
align_pads('J8','1','4',(1,0),(82,84.24),True); occupy('J8')
align_pads('NT1','1','2',(0,1),(46.0,66.0),True); occupy('NT1')
align_pads('U6','1','8',(0,1),(12.5,70.5),True); occupy('U6')
# ----- packer -----
def free(b,zone,margin=0.35):
    if b[0]<zone[0] or b[1]<zone[1] or b[2]>zone[2] or b[3]>zone[3]: return False
    if b[0]<0.8 or b[1]<0.5 or b[2]>99.2 or b[3]>99.2: return False
    for o in OCC:
        if b[0]<o[2]+margin and b[2]>o[0]-margin and b[1]<o[3]+margin and b[3]>o[1]-margin: return False
    return True
def pack(ref,zones,step=0.6,back=True):
    fp=FP[ref]
    place(ref,0,0,0,back)
    rb=bbox(fp)   # bbox relative a l'origine (position 0,0)
    for z in zones:
        y=z[1]-rb[1]
        while y+rb[3]<=z[3]+1e-6:
            x=z[0]-rb[0]
            while x+rb[2]<=z[2]+1e-6:
                b=(x+rb[0],y+rb[1],x+rb[2],y+rb[3])
                if free(b,z):
                    place(ref,x,y,0,back); occupy(ref); return True
                x+=step
            y+=step
    print('NON PLACE :',ref,fp.GetValue()); return False
Z_PWL=(2.5,10,10.8,37); Z_POW=(11,10,34,37); Z_TOPR=(75,22,98,37)
Z_LEFT=(2.5,38,14.5,66); Z_RIGHT=(85.5,38,98,66)
Z_MID=(16,42.5,84.5,62.5)
Z_ANL=(14,67,38.5,98); Z_ANB=(38.5,86,98,98.8); Z_ANM=(38.5,67,98,86); Z_ANALL=(2.5,67,98,98.8)
order=[ # (refs, zones)
 (['C1','C5'],[Z_PWL]),
 (['F1','FB1','D1'],[Z_POW]),
 (['C9','C12'],[Z_LEFT]),
 (['FB2','FB3'],[Z_RIGHT,Z_LEFT]),
 (['C27','C28','C29','C30'],[Z_ANB,Z_ANM]),
 (['U1','U2','U4','U5','U7','U8'],[Z_ANL,Z_ANM,Z_ANB]),
]
def pk(ref_list,zones):
    for r in ref_list: pack(r,zones)
for rl,z in order: pk(rl,z)
# tests points : THT pads
tps=[p['ref'] for p in C.parts if p['libid']=='Connector:TestPoint']
# groupes SMD
groups={}
for p in C.parts:
    if p['libid'].startswith('power') or p['hand']: continue
    groups.setdefault((p['sheet'],p['group']),[]).append(p['ref'])
done=set(FP[r].GetReference() for r in ('U1','U2','U4','U5','U7','U8','NT1'))
GZ={('alimentation','USB-C et protection'):[Z_POW],('alimentation','Interrupteur des +-12 V (commande GPIO21)'):[Z_POW],
    ('alimentation','Filtres des rails +-12 V'):[Z_POW,Z_LEFT],('alimentation','Masses et points de test'):[Z_POW],
    ('mcu_ui',None):[Z_MID,Z_RIGHT,Z_LEFT]}
for (sh,gr),rl in groups.items():
    rl=[r for r in rl if r not in done]
    if (sh,gr) in GZ: z=GZ[(sh,gr)]
    elif sh=='mcu_ui': z=[Z_MID,Z_RIGHT,Z_LEFT]
    elif gr.startswith('Ladder') or gr.startswith('Queues'): z=[Z_ANB,Z_ANM,Z_ANL]
    elif gr.startswith('Expo'): z=[Z_ANL,Z_ANALL]
    elif gr.startswith('Entrée'): z=[Z_ANM,Z_ANL,Z_ANB]
    else: z=[Z_ANALL]
    # gros d'abord (SOT-23 avant passifs)
    rl.sort(key=lambda r: -abs((lambda b:(b[2]-b[0])*(b[3]-b[1]))(bbox(FP[r]))))
    pk(rl,z)
# NTC au centre des transistors du ladder (Q12 a Q19)
lad=[FP[r] for r in ('Q12','Q13','Q14','Q15','Q16','Q17','Q18','Q19')]
cx=sum(mm(f.GetPosition().x)-OX for f in lad)/8; cy=sum(mm(f.GetPosition().y)-OY for f in lad)/8
print('centre du ladder',round(cx,1),round(cy,1))
pack('RT1',[(cx-9,cy-7,cx+9,cy+7),Z_ANB,Z_ANM])
# points de test (pastilles, partout ou il reste de la place, face arriere)
for r in tps: pack(r,[Z_POW,Z_ANALL,Z_MID],0.6)
# ----- net-tie : pres du point de jonction -----

# ----- annotations (couche Dwgs.User) -----
def circle(x,y,r,layer=pcbnew.Dwgs_User):
    c=pcbnew.PCB_SHAPE(board); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetLayer(layer); c.SetWidth(pcbnew.FromMM(0.1)); c.SetCenter(V(x,y)); c.SetEnd(V(x+r,y)); board.Add(c)
for role,(x,y) in POTS.items():
    d=30 if 'Cutoff' in role else 20
    circle(x,y,d/2)
text(27,52,'Cutoff (bouton D30)',pcbnew.Dwgs_User,1.2); text(73,52,'Forme d onde',pcbnew.Dwgs_User,1.2); text(27,83,'Resonance',pcbnew.Dwgs_User,1.2); text(73,83,'Mix OSC1/OSC2',pcbnew.Dwgs_User,1.2); text(84,18,'Volume',pcbnew.Dwgs_User,1.2)
rect(6.5,6.3,33.8,34.1); text(20,20,'OLED 0.96 (face avant)',pcbnew.Dwgs_User,1.2)
rect(15.4,39.7,84.6,65.1); text(50,52,'DevKit ESP32-S3 (face arriere, survol 8.5 mm)',pcbnew.Dwgs_User,1.2)
rect(38,67.7,70,85.5); text(54,76,'PCM5102A (approx.)',pcbnew.Dwgs_User,1.2)
rect(80.5,67.7,97.5,85.5); text(89,76,'MCP4728 (approx.)',pcbnew.Dwgs_User,1.2)
rect(12,10,36,36); text(24,23,'DC-DC (approx.)',pcbnew.Dwgs_User,1.2)
text(40,-2,'USB-C (tranche haute)',pcbnew.Dwgs_User,1.2); text(60,-2,'Jack 6.35 (tranche haute)',pcbnew.Dwgs_User,1.2)
text(50,102,'ZONE ANALOGIQUE (y>67) - GNDA',pcbnew.Dwgs_User,1.2); text(50,-5,'ZONE NUMERIQUE / ALIM (y<67) - GND',pcbnew.Dwgs_User,1.2)
# ----- controle de chevauchement -----
refsl=list(FP.keys()); boxes={r:bbox(FP[r]) for r in refsl}
def sides(r):
    fp=FP[r]; return 'FB' if is_tht(fp) else ('B' if fp.GetLayer()==pcbnew.B_Cu else 'F')
bad=[]
for i,a in enumerate(refsl):
    for b in refsl[i+1:]:
        sa,sb=sides(a),sides(b)
        if not (('F' in sa and 'F' in sb) or ('B' in sa and 'B' in sb)): continue
        A,B=boxes[a],boxes[b]
        ox=min(A[2],B[2])-max(A[0],B[0]); oy=min(A[3],B[3])-max(A[1],B[1])
        if ox>0.05 and oy>0.05: bad.append((a,b,round(ox,2),round(oy,2)))
print('CHEVAUCHEMENTS (boites englobantes) :',len(bad)); print(bad[:40])
out=[r for r in refsl if boxes[r][0]<-0.01 or boxes[r][1]<-0.01 or boxes[r][2]>100.01 or boxes[r][3]>100.01]
print('HORS CARTE (boite englobante) :',out)

# ----- zones de cuivre (face avant = plans de masse), non remplies -----
def zone(netname,pts,layer=pcbnew.F_Cu):
    z=pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(getnet(netname))
    ol=pcbnew.SHAPE_LINE_CHAIN()
    for x,y in pts: ol.Append(V(x,y))
    ol.SetClosed(True); z.Outline().AddOutline(ol)
    z.SetMinThickness(pcbnew.FromMM(0.25)); z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    board.Add(z); return z
zone('GNDA',[(0.4,36),(15.0,36),(15.0,66.7),(99.6,66.7),(99.6,99.6),(0.4,99.6)])
zone('GND',[(0.4,0.4),(99.6,0.4),(99.6,65.9),(15.6,65.9),(15.6,35.4),(0.4,35.4)])
board.SetCopperLayerCount(2)
board.GetDesignSettings().SetAuxOrigin(V(0,100))
# ----- export des positions -----
import json as _j
pos={}
for r,fp in FP.items():
    side='Bottom' if fp.GetLayer()==pcbnew.B_Cu else 'Top'
    pos[r]=dict(x=round(mm(fp.GetPosition().x)-OX,3),y=round(mm(fp.GetPosition().y)-OY,3),side=side,rot=round(fp.GetOrientationDegrees(),1),value=fp.GetValue(),tht=is_tht(fp))
_j.dump(pos,open('/home/claude/sch/out/placement.json','w'),indent=1)
