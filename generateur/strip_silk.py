import sys,re
sys.path.insert(0,'/home/claude/sch')
from sexp import tokenize, parse, val, dump
src,dst=sys.argv[1],sys.argv[2]
t=tokenize(open(src,encoding='utf-8').read()); tree,_=parse(t,0)
SILK=('"F.SilkS"','"B.SilkS"')
def layer_of(x):
    for y in x:
        if isinstance(y,list) and y and y[0]=='layer': return val(y[1])
n=0
for i,fp in enumerate(tree):
    if isinstance(fp,list) and fp and fp[0]=='footprint':
        ref=None
        for y in fp:
            if isinstance(y,list) and len(y)>2 and y[0]=='fp_text' and val(y[1])=='reference': ref=val(y[2])
        if ref and (re.match(r'(R|C|Q)\d+$',ref) or ref in ('D1','J11')):
            kept=[]
            for y in fp:
                if isinstance(y,list) and y and y[0] in ('fp_line','fp_poly','fp_circle','fp_arc','fp_rect') and layer_of(y) in ('F.SilkS','B.SilkS'): n+=1; continue
                if ref in ('D1','J11') and isinstance(y,list) and y and y[0]=='fp_text' and val(y[1])=='user' and layer_of(y) in ('F.SilkS','B.SilkS'): n+=1; continue
                kept.append(y)
            tree[i]=kept
def pretty(x,d=0):
    if not isinstance(x,list): return dump(x)
    if d>=2: return dump(x)
    return '('+(dump(x[0]) if x else '')+''.join('\n'+'  '*(d+1)+pretty(c,d+1) for c in x[1:])+'\n'+'  '*d+')'
open(dst,'w',encoding='utf-8').write(pretty(tree)+'\n'); print('elements de serigraphie retires :',n)
