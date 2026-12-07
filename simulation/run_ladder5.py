import subprocess, numpy as np, re, json, random
exec(open('run_ladder.py').read().split("# --- 1)")[0])
# --- THD pres de la frequence de coupure : cv=2.0 (Itail 27uA, f3dB 751 Hz, pole 1,77 kHz), signal 700 Hz
thd2={}
for amp in (0.005,0.010,0.025,0.050):
    s=head.replace("Vcv cv 0 2.0","Vcv cv 0 2.0").replace("Vin vin 0 dc 0 ac 1","Vin vin 0 dc 0 ac 1 sin(0 %g 700)"%amp)
    s+=".control\nset noaskquit\ntran 5u 50m uic\nwrdata thd2_%g.txt v(a4,b4)\n.endc\n.end\n"%amp
    open('r_thd.cir','w').write(s); subprocess.run(['ngspice','-b','r_thd.cir'],capture_output=True)
    d=load('thd2_%g.txt'%amp); t=d[:,0]; v=d[:,1]
    t0=25e-3; n=int((50e-3-t0)/5e-6)
    tu=t0+np.arange(n)*5e-6; vu=np.interp(tu,t,v); vu-=vu.mean()
    # fenetre = 17 periodes entieres de 700 Hz
    P=int(round(17/700/5e-6)); vu=vu[:P]
    sp=np.abs(np.fft.rfft(vu))/len(vu)*2; fr=np.fft.rfftfreq(len(vu),5e-6)
    harm=[sp[np.argmin(abs(fr-n*700))] for n in range(1,8)]
    thd2[amp]=dict(out_pk_mV=float(harm[0]*1e3),THD_percent=float(np.sqrt(sum(h**2 for h in harm[1:]))/harm[0]*100),H3_dB=float(20*np.log10(harm[2]/harm[0])))
    print("THD pres fc",amp,thd2[amp])
json.dump(thd2,open('thd2.json','w'),indent=1)
# --- dispersion d'appariement : area des 8 queues ~ N(1, 8%) , 30 tirages
random.seed(1)
tails=['QT1a','QT1b','QT2a','QT2b','QT3a','QT3b','QT4a','QT4b']
mc=[]
for i in range(30):
    s=head.replace("Vcv cv 0 2.0","Vcv cv 0 2.5").replace("Vk k 0 0","Vk k 0 3.5")
    for tname in tails:
        a=max(0.7,random.gauss(1,0.08))
        s=re.sub(r"^(%s .* Q3904)$"%tname,r"\1 %.4f"%a,s,flags=re.M)
    s+=".control\nset noaskquit\nac dec 60 50 20k\nwrdata mc_%d.txt vdb(a4,b4)\n.endc\n.end\n"%i
    open('r_mc.cir','w').write(s); subprocess.run(['ngspice','-b','r_mc.cir'],capture_output=True)
    d=load('mc_%d.txt'%i); f=d[:,0]; m=d[:,1]; j=np.argmax(m)
    mc.append((float(f[j]),float(m[j])))
mc=np.array(mc)
print("MC k=3.5, cv=2.5 (8 queues, sigma 8 pct): f_pic moy=%.0f Hz sigma=%.0f Hz (%.1f cents) ; pic dB moy=%.1f sigma=%.1f (min %.1f max %.1f)"%(mc[:,0].mean(),mc[:,0].std(),1200*np.log2(1+mc[:,0].std()/mc[:,0].mean()),mc[:,1].mean(),mc[:,1].std(),mc[:,1].min(),mc[:,1].max()))
json.dump(dict(f_mean=float(mc[:,0].mean()),f_std=float(mc[:,0].std()),pk_mean=float(mc[:,1].mean()),pk_std=float(mc[:,1].std()),pk_min=float(mc[:,1].min()),pk_max=float(mc[:,1].max())),open('mc.json','w'),indent=1)
