import sys,csv,re; sys.path.insert(0,'/home/claude/sch')
import circuit as C
from collections import OrderedDict
def natkey(r):
    m=re.match(r'([A-Za-z#]+)(\d+)',r); return (m.group(1),int(m.group(2)))
smt=OrderedDict(); hand=OrderedDict()
for p in C.parts:
    if p['nobom']: continue
    key=(p['value'],p['fp'].split(':')[1],p['lcsc'])
    (hand if p['hand'] else smt).setdefault(key,[]).append(p['ref'])
with open('out/bom_jlcpcb.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
    for (v,fp,l),refs in sorted(smt.items(),key=lambda x:(x[0][1],x[0][0])): w.writerow([v,','.join(sorted(refs,key=natkey)),fp,l])
with open('out/bom_manuel_aliexpress.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['Article','Designator','Quantite','Footprint'])
    for (v,fp,l),refs in sorted(hand.items(),key=lambda x:x[0][0]): w.writerow([v,','.join(sorted(refs,key=natkey)),len(refs),fp])
jlc={r for refs in smt.values() for r in refs}
rows=list(csv.DictReader(open('out/pos_kicad.csv',encoding='utf-8')))
n=0
with open('out/cpl_jlcpcb_PRELIMINAIRE.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for r in sorted(rows,key=lambda r:natkey(r['Ref'])):
        if r['Ref'] in jlc:
            w.writerow([r['Ref'],r['PosX']+'mm',r['PosY']+'mm','Bottom' if r['Side']=='bottom' else 'Top',round(float(r['Rot']))%360]); n+=1
print('BOM SMT',len(jlc),'composants ; CPL',n,'lignes ; manquants :',sorted(jlc-{r['Ref'] for r in rows})[:10])
