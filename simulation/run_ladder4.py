import subprocess, numpy as np, re, json
exec(open('run_ladder.py').read().split("# --- 1)")[0])
# --- 4) THD a 1 kHz, cv=3.5 (f3dB ~7,1 kHz), k=0
thd={}
for amp in (0.005,0.010,0.025,0.050,0.100):
    s=head.replace("Vcv cv 0 2.0","Vcv cv 0 3.5").replace("Vin vin 0 dc 0 ac 1","Vin vin 0 dc 0 ac 1 sin(0 %g 1k)"%amp)
    s+=".control\nset noaskquit\ntran 2u 20m uic\nwrdata thd_%g.txt v(a4,b4)\n.endc\n.end\n"%amp
    open('r_thd.cir','w').write(s); subprocess.run(['ngspice','-b','r_thd.cir'],capture_output=True)
    d=load('thd_%g.txt'%amp); t=d[:,0]; v=d[:,1]
    w=t>=10e-3; tt=t[w]; vv=v[w]
    tu=np.arange(10e-3,20e-3-2e-6,2e-6); vu=np.interp(tu,tt,vv); vu-=vu.mean()
    sp=np.abs(np.fft.rfft(vu))/len(vu)*2; fr=np.fft.rfftfreq(len(vu),2e-6)
    harm=[sp[np.argmin(abs(fr-n*1000))] for n in range(1,8)]
    thdv=np.sqrt(sum(h**2 for h in harm[1:]))/harm[0]
    thd[amp]=dict(out_pk_mV=harm[0]*1e3,THD_percent=float(thdv*100),H3_dB=float(20*np.log10(harm[2]/harm[0])))
    print(amp,thd[amp])
json.dump(thd,open('thd.json','w'),indent=1)
# --- 5) bruit : 20 Hz - 20 kHz
noise={}
for cv,k in ((2.5,0),(3.5,0),(3.5,3)):
    out=run(cv,k,"noise v(a4,b4) Vin dec 30 20 20k\nsetplot noise2\nprint onoise_total inoise_total\n","noise")
    m=re.findall(r"(onoise_total|inoise_total)\s*=\s*([-\d.e+]+)",out)
    noise[f"cv{cv}_k{k}"]={a:float(b) for a,b in m}
    print(cv,k,noise[f"cv{cv}_k{k}"])
json.dump(noise,open('noise.json','w'),indent=1)
