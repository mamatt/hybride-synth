import subprocess, numpy as np, json, re
# THD de l'OTA au gain max. Iabc est fige (valeur obtenue en .op) car les AOP a limites dures gênent le transitoire.
base=open('vca.cir').read(); head0=base[:base.index('.control')].replace("Vdac=2.0","Vdac=4.096")
out=subprocess.run(['ngspice','-b'],input=head0+".control\nop\nprint v(ia)\n.endc\n.end\n",capture_output=True,text=True).stdout
ia=float(re.search(r"v\(ia\)\s*=\s*([-\d.e+]+)",out).group(1)); print("Iabc(4.096V)=%.1f uA"%(ia*1e6))
head=re.sub(r"Biabc 0 iabc_n I = .*", "Biabc 0 iabc_n I = %g"%ia, head0)
head=re.sub(r"Boa2 .*\n","",head); head=re.sub(r"Boa1 .*\n","",head)
thd={}
for amp in (0.25,0.5,1.0,2.0,3.0):
    h=head.replace("sin(0 1 1k)","sin(0 %g 1k)"%amp)
    s=h+".control\nset noaskquit\ntran 5u 20m\nwrdata vca_thd_%g.txt v(outn)\n.endc\n.end\n"%amp
    open('r_vt.cir','w').write(s); subprocess.run(['ngspice','-b','r_vt.cir'],capture_output=True)
    d=np.loadtxt('vca_thd_%g.txt'%amp); t=d[:,0]; v=d[:,1]
    tu=np.arange(10e-3,20e-3-5e-6,5e-6); vu=np.interp(tu,t,v); vu-=vu.mean()
    sp=np.abs(np.fft.rfft(vu))/len(vu)*2; fr=np.fft.rfftfreq(len(vu),5e-6)
    harm=[sp[np.argmin(abs(fr-n*1000))] for n in range(1,8)]
    thd[amp]=dict(out_pk=float(harm[0]),THD_percent=float(np.sqrt(sum(x**2 for x in harm[1:]))/harm[0]*100))
    print("THD OTA Vin_pk=%.2f V -> out_pk=%.3f V THD=%.2f %%"%(amp,harm[0],thd[amp]['THD_percent']))
json.dump(thd,open('vca_thd.json','w'),indent=1)
