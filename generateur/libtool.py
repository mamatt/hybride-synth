import copy, os
from sexp import *
LIBDIR='/usr/share/kicad/symbols'
_cache={}
def _lib(name):
    if name not in _cache:
        r=load(f'{LIBDIR}/{name}.kicad_sym')
        _cache[name]={val(s[1]):s for s in r if isinstance(s,list) and s and s[0]=='symbol'}
    return _cache[name]
def resolve(libid):
    lib,name=libid.split(':')
    S=_lib(lib); s=S[name]
    ext=[x for x in s if isinstance(x,list) and x and x[0]=='extends']
    if not ext: return copy.deepcopy(s)
    parent=resolve(lib+':'+val(ext[0][1]))
    pname=val(parent[1])
    # parent sub-symbols renamed to child name
    out=[parent[0],('S',name)]
    child_props={val(x[1]):x for x in s if isinstance(x,list) and x and x[0]=='property'}
    for x in parent[2:]:
        if isinstance(x,list) and x and x[0]=='property' and val(x[1]) in child_props:
            out.append(child_props[val(x[1])])
        elif isinstance(x,list) and x and x[0]=='symbol':
            x=copy.deepcopy(x); x[1]=('S',val(x[1]).replace(pname,name,1)); out.append(x)
        else: out.append(x)
    return out
def pins(libid):
    s=resolve(libid); out=[]
    for sub in s:
        if isinstance(sub,list) and sub and sub[0]=='symbol':
            unit=int(val(sub[1]).rsplit('_',2)[1])
            for p in sub:
                if isinstance(p,list) and p and p[0]=='pin':
                    at=[x for x in p if isinstance(x,list) and x[0]=='at'][0]
                    nm=[x for x in p if isinstance(x,list) and x[0]=='name'][0]
                    nu=[x for x in p if isinstance(x,list) and x[0]=='number'][0]
                    out.append(dict(unit=unit,num=val(nu[1]),name=val(nm[1]),x=float(at[1]),y=float(at[2]),ang=float(at[3]),type=p[1]))
    return out
