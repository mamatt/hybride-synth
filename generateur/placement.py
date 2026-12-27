import re
# ---------------- PLACEMENT (coordonnees carte, vue de FACE, origine en haut a gauche) ----------------
# Face avant (couche Top) : potentiometres + embase OLED. Face arriere (couche Bottom) : tout le reste.
import math
def ref_by(**kw):
    m=[p['ref'] for p in C.parts if all(p.get(k)==v for k,v in kw.items())]; return m
def bbox(fp):
    box=fp.GetBoundingBox(False,False)
    return (mm(box.GetX())-OX,mm(box.GetY())-OY,mm(box.GetRight())-OX,mm(box.GetBottom())-OY)
def is_tht(fp): return any(pd.GetAttribute()==pcbnew.PAD_ATTRIB_PTH for pd in fp.Pads())
OCC=[]   # (x0,y0,x1,y1,side)
def occupy_pads(ref):
    fp=FP[ref]
    for pd in fp.Pads():
        b=pd.GetBoundingBox(); OCC.append((mm(b.GetX())-OX,mm(b.GetY())-OY,mm(b.GetRight())-OX,mm(b.GetBottom())-OY,'FB',ref))
def occupy(ref,side=None):
    fp=FP[ref]; b=bbox(fp)
    s=side or ('FB' if is_tht(fp) else ('B' if fp.GetLayer()==pcbnew.B_Cu else 'F'))
    OCC.append((b[0],b[1],b[2],b[3],s,ref)); return b
# ----- face avant -----
POTS={'Potentiomètre Cutoff':(27,52),'Potentiomètre Resonance':(27,83),'Potentiomètre Mix OSC1/OSC2':(73,83),'Potentiomètre Forme d onde (Macro)':(73,52),
      'Potentiomètre Volume (taper log), sens horaire = plus fort':(84,18)}
SHAFT=(7.0,2.5)
for role,(x,y) in POTS.items():
    r=ref_by(role=role)[0]; place(r,x-SHAFT[0],y-SHAFT[1],0,False); occupy_pads(r)
oled=ref_by(value='OLED')[0]
align_pads(oled,'1','4',(1,0),(16.34,8.8),False); occupy(oled)
holes=ref_by(libid='Mechanical:MountingHole')
for ref,(x,y) in zip(holes,((96,4),(4,39),(4,96),(96,96))): place(ref,x,y,0,False); occupy(ref)
# ----- connecteurs sur la tranche haute (face arriere) -----
j1=ref_by(ref='J1')[0]
align_pads(j1,'1','4',(1,0),(36.19,7.0),True); occupy(j1)   # module USB-C 4 trous : 4 broches (pas 2,54) centrees sur x=40, recepteur du module en saillie sur la tranche haute
j11=ref_by(ref='J11')[0]
JACK_OVERHANG=7.0   # mm de jack (bague filetee) en dehors du bord haut de la carte
rot=align_pads(j11,'T','S',(0,-1),(68.5,26.7-JACK_OVERHANG),True,pos=(60,40)); occupy(j11)
# ----- DevKit, modules (embases sur la face arriere) -----
align_pads('J3','1','22',(1,0),(23.33,41.0),True); occupy('J3')
align_pads('J4','1','22',(1,0),(23.33,63.86),True); occupy('J4')
align_pads('J5','1','8',(0,1),(94,27),True); occupy('J5')
align_pads('J2','1','5',(0,1),(13.5,15.5),True); occupy('J2')
align_pads('J9','1','6',(1,0),(56.5,71.0),True); occupy('J9')
align_pads('J10','1','3',(1,0),(56.5,86.24),True); occupy('J10')
align_pads('J7','1','6',(1,0),(85,69),True); occupy('J7')
align_pads('J8','1','4',(1,0),(85,84.24),True); occupy('J8')
align_pads('RZ1','1','2',(0,1),(60.0,66.4),True); occupy('RZ1')
align_pads('U6','1','8',(0,1),(12.5,70.5),True); occupy('U6')

# ===== BLOC VCF COMPACT (expo converter + ladder + tampons), face arriere =====
XS=[22.8,32.3,41.8,51.3]
LAD={1:('Q12','Q13'),2:('Q14','Q15'),3:('Q16','Q17'),4:('Q18','Q19')}
TAIL={1:('Q4','Q5'),2:('Q6','Q7'),3:('Q8','Q9'),4:('Q10','Q11')}
CAPS=['C27','C28','C29','C30']
for n in (1,2,3,4):
    x=XS[n-1]
    place(LAD[n][0],x,74.8,0,True); occupy(LAD[n][0])
    place(LAD[n][1],x,78.8,0,True); occupy(LAD[n][1])
    place(TAIL[n][0],x,83.2,0,True); occupy(TAIL[n][0])
    place(TAIL[n][1],x,87.2,0,True); occupy(TAIL[n][1])
    align_pads(CAPS[n-1],'1','2',(1,0),(x-2.5,91.1),True); occupy(CAPS[n-1])
align_pads('RT1','1','2',(0,1),(37.0,80.0),True); occupy('RT1')
place('U1',18.8,69.4,0,True); occupy('U1')
place('Q3',18.8,77.0,0,True); occupy('Q3')
place('U3',32.0,69.0,0,True); occupy('U3')
place('U4',47.0,69.0,0,True); occupy('U4')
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
Z_V=(14.5,66.2,54.8,99.2); Z_R=(55,67,98,99.2); Z_ANALL=(2.5,67,98,99.2)
order=[ # (refs, zones)
 (['C1','C5'],[Z_PWL]),
 (['F1','FB1','D1'],[Z_POW]),
 (['C9','C12'],[Z_LEFT]),
 (['FB2','FB3'],[Z_RIGHT,Z_LEFT]),
 (['U2','U5','U7','U8'],[Z_R]),
]
def pk(ref_list,zones):
    for r in ref_list: pack(r,zones)
for rl,z in order: pk(rl,z)
# tests points : THT pads
tps=[p['ref'] for p in C.parts if p['libid']=='Connector:TestPoint']
# ===== placement conscient des connexions (analogique) =====
import collections, math
GLOBALNETS={'GND','GNDA','+12V','-12V','+3V3','+3V3_POT','+5V_IN','+5V_SW','+5V_DK','VBUS','VBUS_F','+12V_RAW','-12V_RAW'}
PLACED=set(['J1','J2','J3','J4','J5','J6','J7','J8','J9','J10','J11','U6','U1','U3','U4','Q3','RT1','RZ1']+[r for r in FP if r.startswith('RV') or r.startswith('H')]+[q for n in LAD for q in LAD[n]+TAIL[n]]+CAPS)
PART={p['ref']:p for p in C.parts}
SENSF=set(['C1N','TB_OUT','TB','E_BUS','CV_D','A0','B0','A1','B1','A2','B2','A3','B3','A4','B4'])
def padxy(ref,pad):
    for pd in FP[ref].Pads():
        if pd.GetNumber()==pad: return (mm(pd.GetPosition().x)-OX,mm(pd.GetPosition().y)-OY)
def anchor(ref):
    p=PART[ref]; pts=[]
    m=re.match(r'Découplage (U\d)',p['role']) if p['libid']=='Device:C' else None
    if m:
        ic={'U1':'U1','U4':'U2','U2':'U3','U3':'U4','U5':'U5','U8':'U6','U6':'U7','U7':'U8'}.get(m.group(1))
        other=[n for n in p['pins'].values() if n in ('+12V','-12V')]
        if ic in PLACED and other:
            for pd in FP[ic].Pads():
                if pd.GetNetname()==other[0]: return (mm(pd.GetPosition().x)-OX,mm(pd.GetPosition().y)-OY)
    nets=[n for n in p['pins'].values() if n not in GLOBALNETS and n!='NC']
    sens=[n for n in nets if n in SENSF]
    cand=sens if sens else nets
    best=None
    for net in cand:
        pts=[]
        for q in C.parts:
            if q['ref'] in PLACED and q['ref']!=ref:
                for pn,nn in q['pins'].items():
                    if nn==net:
                        xy=padxy(q['ref'],pn)
                        if xy: pts.append(xy)
        if pts and (best is None or len(pts)<len(best)): best=pts
    if not best: return None
    return (sum(x for x,y in best)/len(best),sum(y for x,y in best)/len(best))
def pack_near(ref,zones,anc,step=0.5,back=True):
    fp=FP[ref]; place(ref,0,0,0,back); rb=bbox(fp)
    cands=[]
    for z in zones:
        y=z[1]-rb[1]
        while y+rb[3]<=z[3]+1e-6:
            x=z[0]-rb[0]
            while x+rb[2]<=z[2]+1e-6:
                cx=x+(rb[0]+rb[2])/2; cy=y+(rb[1]+rb[3])/2
                cands.append((math.hypot(cx-anc[0],cy-anc[1]),x,y,z))
                x+=step
            y+=step
    cands.sort(key=lambda c:c[0])
    for d,x,y,z in cands:
        b=(x+rb[0],y+rb[1],x+rb[2],y+rb[3])
        if free(b,z):
            place(ref,x,y,0,back); occupy(ref); PLACED.add(ref); return d
    print('NON PLACE (near) :',ref); return None
ANA=('expo_ladder','sortie_vca','iabc')
analog=[p['ref'] for p in C.parts if p['sheet'] in ANA and not p['hand'] and p['ref'] not in PLACED]
tps_an=[p['ref'] for p in C.parts if p['libid']=='Connector:TestPoint' and any(n in ('E_BUS','TB') for n in p['pins'].values())]
def area(ref):
    b=bbox(FP[ref]); return (b[2]-b[0])*(b[3]-b[1])
ics=[r for r in analog if PART[r]['libid'].startswith('Amplifier')]
rest_p=[r for r in analog if r not in ics]
# 1) autres circuits integres : pres des nets deja places, zone analogique droite
for r in ics:
    anc=anchor(r) or (70,80)
    pack_near(r,[Z_R,Z_V],anc)
# 2) passifs : passes successives (ceux dont l'ancre est connue d'abord)
remaining=rest_p+tps_an
for it in range(6):
    nxt=[]
    for r in sorted(remaining,key=lambda r:(0 if any(n in SENSF for n in PART[r]['pins'].values()) else 1,-area(r))):
        anc=anchor(r)
        if anc is None: nxt.append(r); continue
        pack_near(r,[Z_ANALL],anc)
    remaining=[r for r in nxt if r not in PLACED]
    if not remaining: break
for r in remaining: pack(r,[Z_ANALL])
# 3) numerique et alimentation : par zones
groups={}
for p in C.parts:
    if p['libid'].startswith('power') or p['hand'] or p['ref'] in PLACED or p['sheet'] in ANA: continue
    groups.setdefault((p['sheet'],p['group']),[]).append(p['ref'])
for (sh,gr),rl in groups.items():
    if sh=='alimentation': z=[Z_POW] if 'Filtres' not in gr else [Z_POW,Z_LEFT]
    else: z=[Z_MID,Z_RIGHT,Z_LEFT]
    rl=[r for r in rl if r not in PLACED]
    rl.sort(key=lambda r:-area(r)); pk(rl,z)
tps=[p['ref'] for p in C.parts if p['libid']=='Connector:TestPoint' and p['ref'] not in PLACED]
for r in tps: pack(r,[Z_POW,Z_R,Z_MID],0.6)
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
rect(54.5,69.7,84.4,87.5); text(69,76,'PCM5102A (approx.)',pcbnew.Dwgs_User,1.2)
rect(84.5,67.7,98.5,85.5); text(91.5,76,'MCP4728 (approx.)',pcbnew.Dwgs_User,1.2)
rect(14.5,66.2,54.8,99.2); text(33,100.6,'BLOC VCF COMPACT (expo + ladder)',pcbnew.Dwgs_User,1.2)
rect(12,10,36,36); text(24,23,'DC-DC (approx.)',pcbnew.Dwgs_User,1.2)
text(40,-2,'Module USB-C 4 trous (tranche haute)',pcbnew.Dwgs_User,1.2); text(60,-9,'Jack 6.35 (depasse de 7 mm)',pcbnew.Dwgs_User,1.2)
text(50,102,'ZONE ANALOGIQUE (y>67) - GNDA',pcbnew.Dwgs_User,1.2); text(50,-5,'ZONE NUMERIQUE / ALIM (y<67) - GND',pcbnew.Dwgs_User,1.2)
# ----- controle de chevauchement -----
refsl=list(FP.keys()); boxes={r:bbox(FP[r]) for r in refsl if not r.startswith('RV')}
for r in refsl:
    if r.startswith('RV'):
        for k,pd in enumerate(FP[r].Pads()):
            bb=pd.GetBoundingBox(); boxes[r+'.p%d'%k]=(mm(bb.GetX())-OX,mm(bb.GetY())-OY,mm(bb.GetRight())-OX,mm(bb.GetBottom())-OY); FP[r+'.p%d'%k]=FP[r]
refsl=list(boxes.keys())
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
    z.SetMinThickness(pcbnew.FromMM(0.25)); z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    board.Add(z); return z
POLY_A=[(0.4,36),(15.0,36),(15.0,67.4),(99.6,67.4),(99.6,99.6),(0.4,99.6)]
POLY_D=[(0.4,0.4),(99.6,0.4),(99.6,67.0),(15.6,67.0),(15.6,35.4),(0.4,35.4)]
zone('GNDA',POLY_A,pcbnew.In1_Cu); zone('GND',POLY_D,pcbnew.In1_Cu)
zone('+12V',POLY_A,pcbnew.In2_Cu); zone('+3V3',POLY_D,pcbnew.In2_Cu)
board.SetCopperLayerCount(4)
board.GetDesignSettings().SetAuxOrigin(V(0,100))
# ----- export des positions -----
import json as _j
pos={}
for r,fp in FP.items():
    side='Bottom' if fp.GetLayer()==pcbnew.B_Cu else 'Top'
    pos[r]=dict(x=round(mm(fp.GetPosition().x)-OX,3),y=round(mm(fp.GetPosition().y)-OY,3),side=side,rot=round(fp.GetOrientationDegrees(),1),value=fp.GetValue(),tht=is_tht(fp))
_j.dump(pos,open('/home/claude/sch/out/placement.json','w'),indent=1)
