import subprocess, numpy as np, re, json, os
base=open('ladder.cir').read()
head=base[:base.index('.control')]
def run(vcv,k,ctrl,tag,Cs="47n",temp=27):
    h=head.replace("Vcv cv 0 2.0","Vcv cv 0 %g"%vcv).replace("Vk k 0 0","Vk k 0 %g"%k).replace(".param Cs=47n",".param Cs=%s"%Cs)
    s=h+".control\nset noaskquit\noption temp=%g\n"%temp+ctrl+".endc\n.end\n"
    fn='r_%s.cir'%tag; open(fn,'w').write(s)
    p=subprocess.run(['ngspice','-b',fn],capture_output=True,text=True)
    return p.stdout+p.stderr
def load(f): return np.loadtxt(f)
res={}
# --- 1) Balayage du cutoff, k=0 : AC ---
fc_sim={}
for cv in (0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0):
    run(cv,0,"ac dec 60 10 200k\nwrdata ac_cv%g.txt vdb(a4,b4) vp(a4,b4) i(Vp)\n"%cv,"ac")
    out=run(cv,0,"op\nprint @qt1a[ic]\n","op")
    I=float(re.search(r"@qt1a\[ic\] = ([-\d.e+]+)",out).group(1))
    d=load('ac_cv%g.txt'%cv); f=d[:,0]; mag=d[:,1]
    # -3 dB
    idx=np.where(mag<-3)[0][0]
    f3=np.interp(-3,[mag[idx],mag[idx-1]],[f[idx],f[idx-1]])
    # attendu pour 1 pole : f_pole = I/(2pi*2VT*C) ; -3dB du 4 poles = f_pole*sqrt(sqrt(2)-1)
    VT=8.617333e-5*300.15
    fp=I/(2*np.pi*2*VT*47e-9)
    fc_sim[cv]=dict(I_tail=I,f3dB=f3,f_pole_theory=fp,f3_theory=fp*np.sqrt(np.sqrt(2)-1))
print(json.dumps(fc_sim,indent=1))
json.dump(fc_sim,open('fc_sim.json','w'))
