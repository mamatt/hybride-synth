import re, sys
sys.path.insert(0,'/home/claude/sch')
import circuit as C
def node(n):
    if n in ('GND','GNDA'): return '0'
    if n=='+12V': return 'p12'
    if n=='-12V': return 'n12'
    return re.sub(r'[^A-Za-z0-9_]','_',n)
def sval(v):
    v=v.replace(' film','')
    v=v.replace('M','Meg') if re.fullmatch(r'[\d.]+M',v) else v
    return v
def netlist(sheets=('expo_ladder','sortie_vca','iabc'),cv=None,audio='dc 0 ac 1',extra='',pole=True):
    cv=cv or {}
    L=['* netlist SPICE generee depuis circuit.py (Etape 3)','.include models.inc','Vp p12 0 12','Vn n12 0 -12']
    L.append('Vaudio AUDIO_L 0 %s'%audio)
    for k,v in {**dict(CV_CUTOFF=1.0,CV_VCA=1.5,CV_RES=0.0,CV_SPARE=0.0),**cv}.items():
        L.append('V%s %s 0 %s'%(k.lower(),k,v))
    for p in C.parts:
        if p['sheet'] not in sheets: continue
        lid=p['libid']; r=p['ref']; pins=p['pins']
        if lid=='Device:R': L.append('R%s %s %s %s'%(r,node(pins['1']),node(pins['2']),sval(p['value'])))
        elif lid=='Device:C': L.append('C%s %s %s %s'%(r,node(pins['1']),node(pins['2']),sval(p['value'])))
        elif lid=='Transistor_BJT:MMBT3904': L.append('Q%s %s %s %s Q3904'%(r,node(pins['3']),node(pins['1']),node(pins['2'])))
        elif lid in ('Amplifier_Operational:TL072','Amplifier_Operational:LM358'):
            lo,hi=('-10.5','10.5') if 'TL072' in lid else ('-11.98','10.5')
            mid=(float(lo)+float(hi))/2; half=(float(hi)-float(lo))/2
            for u,(po,pn,pp) in enumerate((('1','2','3'),('7','6','5')),1):
                o,n_,p_=node(pins[po]),node(pins[pn]),node(pins[pp])
                t=f'{r}_{u}'
                # gain lineaire 2e5 -> pole dominant (15 Hz) -> ecretage doux en sortie (ordre correct)
                L.append(f'E{t}g x{t} 0 {p_} {n_} 2e5')
                if pole: L.append(f'R{t}p x{t} y{t} 1k'); L.append(f'C{t}p y{t} 0 10.6u')
                else: L.append(f'R{t}p x{t} y{t} 1'); 
                L.append(f'B{t} {o} 0 V = {mid:.3f}+{half:.3f}*tanh((V(y{t})-({mid:.3f}))/{half:.3f})')
        elif lid=='Amplifier_Operational:LM13700':
            for tag,(pb,pp,pn,po,pa) in (('A',('1','3','4','5','1')),('B',('16','14','13','12','16'))):
                ia=node(pins[pb]); 
                L.append(f'Bpin{tag}{r} {ia} n12 I = max(0,(V({ia})-V(n12)-1.4))/1')
                L.append(f'Bota{tag}{r} 0 {node(pins[po])} I = max(0,(V({ia})-V(n12)-1.4))*tanh((V({node(pins[pp])})-V({node(pins[pn])}))/0.0517)')
    L.append(extra)
    return '\n'.join(L)
if __name__=='__main__':
    txt=netlist()+"\n.control\nset noaskquit\nop\nprint v(E_BUS) v(TB) v(V3) v(A0) v(B0) v(A1) v(A4) v(B4) v(N_SUM) v(LAD_A4B) v(AUDIO_FILT) v(VCA_OUT) v(OUT_BUF) v(VR) v(IABC_A) v(IABC_B) v(IA_OUT) v(DA_OUT)\n.endc\n.end\n"
    open('fe.cir','w').write(txt)
