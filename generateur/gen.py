import uuid, math, json, os, sys
sys.path.insert(0,'/home/claude/sch')
from libtool import resolve, pins as libpins
from sexp import dump, val
import circuit as C

OUT='/home/claude/sch/out'
os.makedirs(OUT,exist_ok=True)
PROJECT='synthe_hybride'
POWER={'+12V':'power:+12V','-12V':'power:-12V','GND':'power:GND','GNDA':'power:GNDA','+3V3':'power:+3V3'}
def uid(): return str(uuid.uuid4())
def f(v):
    s=('%.4f'%v).rstrip('0').rstrip('.')
    return '0' if s in ('-0','') else s
ROOT=uid()
SHEETUID={k:uid() for k in C.SHEETS}

# ---------- nets : locaux / globaux ----------
net_sheets={}
for p in C.parts:
    for n in p['pins'].values():
        if n!='NC': net_sheets.setdefault(n,set()).add(p['sheet'])
GLOBAL={n for n,s in net_sheets.items() if len(s)>1 and n not in POWER}

def esc(t): return t.replace('"','\\"')
def eff(size=1.27,hide=False,justify=None,bold=False):
    j=f' (justify {justify})' if justify else ''
    return f'(effects (font (size {size} {size}){" bold" if bold else ""}){j}{" hide" if hide else ""})'

# ---------- placements ----------
class Plc: pass
def placements():
    out=[]
    for p in C.parts:
        lp=libpins(p['libid'])
        units=sorted({q['unit'] for q in lp if q['unit']>0}) or [1]
        for u in units:
            pl=Plc(); pl.part=p; pl.unit=u; pl.pins=[]
            for q in lp:
                if q['unit'] in (0,u) and (q['unit']!=0 or u==units[0]):
                    net=p['pins'].get(q['num'])
                    if net is None:
                        net='NC'; 
                        if p['libid'] not in ('Mechanical:MountingHole',): print('AVERT: broche non definie',p['ref'],q['num'],q['name'])
                    d=dict(q); d['net']=net; pl.pins.append(d)
            out.append(pl)
    return out
PL=placements()

def outward(ang):
    c=-math.cos(math.radians(ang)); s=math.sin(math.radians(ang))
    if abs(c)>abs(s): return (1 if c>0 else -1,0)
    return (0,1 if s>0 else -1)
STUB=5.08
def layout(pls,paper_w,paper_h):
    x0,y0=20.32,30.48; cx,cy=x0,y0; rowh=0; last=None; maxy=0
    for pl in pls:
        pts=[(q['x'],-q['y']) for q in pl.pins] or [(-2.54,-2.54),(2.54,2.54)]
        xmin=min(a for a,b in pts); xmax=max(a for a,b in pts); ymin=min(b for a,b in pts); ymax=max(b for a,b in pts)
        ext={(1,0):0,(-1,0):0,(0,1):0,(0,-1):0}
        seen=set()
        for q in pl.pins:
            if q['net']=='NC': continue
            key=(q['x'],q['y'])
            if key in seen: continue
            seen.add(key)
            d=outward(q['ang']); L=len(q['net'])*1.1+3 if q['net'] not in POWER else 8
            ext[d]=max(ext[d],STUB+L)
        w=ext[(-1,0)]+(xmax-xmin)+ext[(1,0)]+8; h=ext[(0,-1)]+(ymax-ymin)+ext[(0,1)]+10
        grp=pl.part['group']
        if grp!=last:
            if last is not None: cx=x0; cy+=rowh+14
            pl.title=(x0,cy-8,grp); cy+=2; cx=x0; rowh=0; last=grp
        else: pl.title=None
        if cx+w>paper_w-20:
            cx=x0; cy+=rowh+4; rowh=0
        ox=cx+ext[(-1,0)]-xmin; oy=cy+ext[(0,-1)]-ymin
        ox=math.ceil(ox/2.54)*2.54; oy=math.ceil(oy/2.54)*2.54
        pl.ox,pl.oy=round(ox,4),round(oy,4); pl.bbox=(xmin,xmax,ymin,ymax); pl.ext=ext
        cx+=w; rowh=max(rowh,h); maxy=max(maxy,cy+h)
    return maxy
PAPERS=[('A3',420,297),('A2',594,420),('A1',841,594),('A0',1189,841)]

def lib_block(libids):
    s=''
    for lid in sorted(libids):
        sym=resolve(lid); sym[1]=('S',lid)
        s+='    '+dump(sym)+'\n'
    return s

def write_sheet(key,title,desc):
    skey=key
    pls=[p for p in PL if p.part['sheet']==skey]
    for name,w,h in PAPERS:
        maxy=layout(pls,w,h)
        if maxy<h-20: paper=name; break
    pathid=f'/{ROOT}/{SHEETUID[skey]}'
    body=[]; libids=set(); pwrn=[0]
    def power_inst(net,x,y,od):
        libid=POWER[net]; libids.add(libid)
        base_up = (net not in ('GND','GNDA'))   # corps vers le haut pour les +V/-V
        # rotation pour que le corps s'etende vers l'exterieur (od)
        if base_up: rot={ (0,-1):0,(-1,0):90,(0,1):180,(1,0):270}[od]
        else: rot={ (0,1):0,(1,0):90,(0,-1):180,(-1,0):270}[od]
        pwrn[0]+=1; r=f'#PWR{skey[:3].upper()}{pwrn[0]:03d}'
        return (f'  (symbol (lib_id "{libid}") (at {f(x)} {f(y)} {rot}) (unit 1) (in_bom no) (on_board no) (dnp no)\n'
                f'    (uuid {uid()})\n'
                f'    (property "Reference" "{r}" (at {f(x)} {f(y)} 0) {eff(hide=True)})\n'
                f'    (property "Value" "{net}" (at {f(x)} {f(y)} 0) {eff(hide=True)})\n'
                f'    (property "Footprint" "" (at {f(x)} {f(y)} 0) {eff(hide=True)})\n'
                f'    (property "Datasheet" "" (at {f(x)} {f(y)} 0) {eff(hide=True)})\n'
                f'    (pin "1" (uuid {uid()}))\n'
                f'    (instances (project "{PROJECT}" (path "{pathid}" (reference "{r}") (unit 1))))\n  )')
    for pl in pls:
        p=pl.part
        if pl.title:
            x,y,t=pl.title; body.append(f'  (text "{esc(t)}" (at {f(x)} {f(y)} 0) {eff(2.0,bold=True,justify="left bottom")} (uuid {uid()}))')
        libids.add(p['libid'])
        ox,oy=pl.ox,pl.oy
        xmin,xmax,ymin,ymax=pl.bbox
        two = len({q['x'] for q in pl.pins})==1 and len(pl.pins)==2
        rx,ry=(ox+3.0,oy-1.27) if two else (ox+xmin,oy+ymin-1.5-1.27)
        vx,vy=(ox+3.0,oy+1.27) if two else (ox+xmin,oy+ymin-1.5)
        props=[('Reference',p['ref'],rx,ry,False),('Value',p['value'],vx,vy,False),('Footprint',p['fp'],ox,oy,True),('Datasheet','~',ox,oy,True)]
        if p['lcsc']: props.append(('LCSC',p['lcsc'],ox,oy,True))
        props.append(('Assembly','Hand' if p['hand'] else ('JLCPCB' if not p['nobom'] else ''),ox,oy,True))
        if p['role']: props.append(('Role',p['role'],ox,oy,True))
        pr=''.join(f'    (property "{k}" "{esc(v)}" (at {f(x)} {f(y)} 0) {eff(hide=h)}{"" }  )\n'.replace(' )\n',')\n') for k,v,x,y,h in props)
        pinuids=''.join(f'    (pin "{q["num"]}" (uuid {uid()}))\n' for q in pl.pins)
        bom='no' if p['nobom'] else 'yes'
        body.append(f'  (symbol (lib_id "{p["libid"]}") (at {f(ox)} {f(oy)} 0) (unit {pl.unit}) (in_bom {bom}) (on_board {"no" if p["nobom"] and p["libid"].startswith("power") else "yes"}) (dnp no)\n    (uuid {uid()})\n{pr}{pinuids}    (instances (project "{PROJECT}" (path "{pathid}" (reference "{p["ref"]}") (unit {pl.unit}))))\n  )')
        seen={}
        for q in pl.pins:
            px,py=round(ox+q['x'],4),round(oy-q['y'],4)
            key=(px,py)
            if key in seen:
                if seen[key]!=q['net']: print('CONFLIT broches superposees',p['ref'],q['num'],seen[key],q['net'])
                continue
            seen[key]=q['net']
            net=q['net']
            if net=='NC':
                body.append(f'  (no_connect (at {f(px)} {f(py)}) (uuid {uid()}))'); continue
            od=outward(q['ang'])
            if net in POWER:
                L=2.54
                ex,ey=round(px+od[0]*L,4),round(py+od[1]*L,4)
                body.append(f'  (wire (pts (xy {f(px)} {f(py)}) (xy {f(ex)} {f(ey)})) (stroke (width 0) (type default)) (uuid {uid()}))')
                body.append(power_inst(net,ex,ey,od)); continue
            ex,ey=round(px+od[0]*STUB,4),round(py+od[1]*STUB,4)
            body.append(f'  (wire (pts (xy {f(px)} {f(py)}) (xy {f(ex)} {f(ey)})) (stroke (width 0) (type default)) (uuid {uid()}))')
            ang={(1,0):0,(0,-1):90,(-1,0):180,(0,1):270}[od]
            just='left bottom' if ang in (0,90) else 'right bottom'
            if net in GLOBAL:
                body.append(f'  (global_label "{esc(net)}" (shape bidirectional) (at {f(ex)} {f(ey)} {ang}) (fields_autoplaced)\n    {eff(justify=just.split()[0])} (uuid {uid()})\n    (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {f(ex)} {f(ey)} 0) {eff(hide=True)})\n  )')
            else:
                body.append(f'  (label "{esc(net)}" (at {f(ex)} {f(ey)} {ang}) {eff(justify=just)} (uuid {uid()}))')
    paperdef=f'(paper "{paper}")'
    txt=(f'(kicad_sch (version 20230121) (generator eeschema)\n\n  (uuid {uid()})\n\n  {paperdef}\n\n'
         f'  (title_block (title "{esc(title)}") (date "2026-12-04") (rev "A") (company "Synthe hybride ESP32-S3") (comment 1 "{esc(desc)}") (comment 2 "Genere par script - connectivite verifiee, placement a retoucher"))\n\n'
         f'  (lib_symbols\n{lib_block(libids)}  )\n\n'+'\n'.join(body)+f'\n\n  (sheet_instances (path "/" (page "1")))\n)\n')
    open(f'{OUT}/{skey}.kicad_sch','w',encoding='utf-8').write(txt)
    return paper

papers={}
for k,(title,desc) in C.SHEETS.items():
    papers[k]=write_sheet(k,title,desc)
# ---------- racine ----------
sheets=''
x=20.32; 
for i,(k,(title,desc)) in enumerate(C.SHEETS.items(),2):
    sheets+=(f'  (sheet (at {f(x)} 50.8) (size 45.72 20.32) (fields_autoplaced)\n    (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0))\n    (uuid {SHEETUID[k]})\n'
             f'    (property "Sheetname" "{title}" (at {f(x)} 50.04 0) {eff(justify="left bottom")})\n'
             f'    (property "Sheetfile" "{k}.kicad_sch" (at {f(x)} 71.88 0) {eff(justify="left top")})\n'
             f'    (instances (project "{PROJECT}" (path "/{ROOT}" (page "{i}"))))\n  )\n'
             f'  (text "{esc(desc)}" (at {f(x)} 76 0) {eff(1.27,justify="left top")} (uuid {uid()}))\n')
    x+=62
root=(f'(kicad_sch (version 20230121) (generator eeschema)\n\n  (uuid {ROOT})\n\n  (paper "A3")\n\n'
      f'  (title_block (title "Synthe hybride ESP32-S3 - ladder Moog et VCA analogiques") (date "2026-12-04") (rev "A") (company "Etape 3 - schema"))\n\n  (lib_symbols\n  )\n\n'
      f'  (text "Synthe hybride : DCO numeriques ESP32-S3, VCF ladder a transistors, VCA a OTA, USB-C unique (MIDI + alimentation)" (at 20.32 30.48 0) {eff(2.5,bold=True,justify="left bottom")} (uuid {uid()}))\n'
      +sheets+'\n  (sheet_instances (path "/" (page "1")))\n)\n')
open(f'{OUT}/{PROJECT}.kicad_sch','w',encoding='utf-8').write(root)
open(f'{OUT}/{PROJECT}.kicad_pro','w').write(json.dumps({"meta":{"filename":f"{PROJECT}.kicad_pro","version":1},"sheets":[],"text_variables":{}},indent=2))
json.dump(dict(papers=papers),open(f'{OUT}/_layout.json','w'))
print('ecrit',papers)
