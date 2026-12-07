import re
def tokenize(s):
    toks=[];i=0;n=len(s)
    while i<n:
        c=s[i]
        if c in ' \t\r\n': i+=1
        elif c=='(' or c==')': toks.append(c); i+=1
        elif c=='"':
            j=i+1; buf=[]
            while s[j]!='"':
                if s[j]=='\\': buf.append(s[j:j+2]); j+=2
                else: buf.append(s[j]); j+=1
            toks.append(('S',''.join(buf))); i=j+1
        else:
            j=i
            while j<n and s[j] not in ' \t\r\n()': j+=1
            toks.append(s[i:j]); i=j
    return toks
def parse(toks,pos=0):
    assert toks[pos]=='('
    pos+=1; out=[]
    while toks[pos]!=')':
        if toks[pos]=='(':
            sub,pos=parse(toks,pos); out.append(sub)
        else:
            out.append(toks[pos]); pos+=1
    return out,pos+1
def load(path):
    t=tokenize(open(path,encoding='utf-8').read()); r,_=parse(t,0); return r
def val(x): return x[1] if isinstance(x,tuple) else x
def dump(x):
    if isinstance(x,list): return '('+' '.join(dump(i) for i in x)+')'
    if isinstance(x,tuple): return '"'+x[1]+'"'
    return x
