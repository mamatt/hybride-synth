import sys; sys.path.insert(0,'/home/claude/sch')
from sexp import *
import circuit as C
r=load('out/synthe.net')
nets=[x for x in r if isinstance(x,list) and x[0]=='nets'][0]
kc={}
for n in nets[1:]:
    if not (isinstance(n,list) and n[0]=='net'): continue
    name=[val(x[1]) for x in n if isinstance(x,list) and x[0]=='name'][0]
    nodes={(val(x[1][1]) if isinstance(x[1],list) else None) for x in []}
    nd=set()
    for x in n:
        if isinstance(x,list) and x[0]=='node':
            ref=[val(y[1]) for y in x if isinstance(y,list) and y[0]=='ref'][0]
            pin=[val(y[1]) for y in x if isinstance(y,list) and y[0]=='pin'][0]
            nd.add((ref,pin))
    kc[name]=nd
# donnees attendues
exp={}
for p in C.parts:
    for pin,net in p['pins'].items():
        if net=='NC' or p['libid'].startswith('power:'): continue
        exp.setdefault(net,set()).add((p['ref'],pin))
def norm(n):
    return n.split('/')[-1] if n.startswith('/') else n
kcn={}
for n,nd in kc.items():
    nd={x for x in nd if not x[0].startswith('#')}
    if nd: kcn.setdefault(norm(n),set()).update(nd)
bad=0
for n,nd in exp.items():
    k=kcn.get(n)
    if k is None: print('NET ABSENT dans KiCad:',n,sorted(nd)[:4]); bad+=1; continue
    if k!=nd:
        print('DIFFERENCE sur',n,'attendu-sans:',sorted(nd-k)[:6],'en plus:',sorted(k-nd)[:6]); bad+=1
extra=[n for n in kcn if n not in exp]
print('nets attendus',len(exp),'nets KiCad (hors flags)',len(kcn),'ecarts',bad)
print('nets KiCad non attendus (ex. Net-(...) non connectes):',[n for n in extra][:20])
