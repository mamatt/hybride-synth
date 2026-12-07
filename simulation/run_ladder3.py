import subprocess, numpy as np, re, json
exec(open('run_ladder.py').read().split("# --- 1)")[0])
# --- 3) auto-oscillation : transitoire, cv=2.5 (f_pole ~3,8 kHz), k=4.6 et 5
def with_pulse(h):
    return h
out={}
for k in (4.3,4.6,5.0):
    s=head.replace("Vcv cv 0 2.0","Vcv cv 0 2.5").replace("Vk k 0 0","Vk k 0 %g"%k).replace("Vin vin 0 dc 0 ac 1","Vin vin 0 dc 0 ac 1 pulse(0 2m 10u 1u 1u 100u 1)")
    s+=".control\nset noaskquit\ntran 2u 60m uic\nwrdata osc_k%g.txt v(a4,b4)\n.endc\n.end\n"%k
    open('r_osc.cir','w').write(s); subprocess.run(['ngspice','-b','r_osc.cir'],capture_output=True)
    d=load('osc_k%g.txt'%k); t=d[:,0]; v=d[:,1]
    # amplitude sur fenetres de 5 ms
    amps=[float(np.max(np.abs(v[(t>=a)&(t<a+5e-3)]))) if np.any((t>=a)&(t<a+5e-3)) else 0 for a in np.arange(0,60e-3,5e-3)]
    w=(t>50e-3); tt=t[w]; vv=v[w]-v[w].mean()
    tu=np.arange(tt[0],tt[-1],2e-6); vu=np.interp(tu,tt,vv)
    sp=np.abs(np.fft.rfft(vu*np.hanning(len(vu)))); fr=np.fft.rfftfreq(len(vu),2e-6)
    f0=fr[np.argmax(sp)]
    h=[sp[np.argmin(abs(fr-n*f0))] for n in (1,2,3)]
    out[k]=dict(amp_pk_by_5ms=[round(a*1e3,2) for a in amps],f_osc=float(f0),h2_dB=float(20*np.log10(h[1]/h[0])),h3_dB=float(20*np.log10(h[2]/h[0])))
    print("k",k,out[k])
json.dump(out,open('osc.json','w'),indent=1)
