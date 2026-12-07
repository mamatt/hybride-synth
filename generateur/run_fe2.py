import subprocess, numpy as np, json
from spice_gen import netlist
def tran(cv,audio,tstop,tstep,tag,vecs="v(OUT_BUF) v(AUDIO_FILT) v(A4,B4)"):
    txt=netlist(cv=cv,audio=audio)+f"\n.control\nset noaskquit\ntran {tstep} {tstop}\nwrdata fe_{tag}.txt {vecs}\n.endc\n.end\n"
    open(f'fe_{tag}.cir','w').write(txt)
    p=subprocess.run(['ngspice','-b',f'fe_{tag}.cir'],capture_output=True,text=True)
    return np.loadtxt(f'fe_{tag}.txt')
def thd(t,v,f0,t0,n):
    T=1/f0; tu=t0+np.arange(int(n*T/2e-6))*2e-6; vu=np.interp(tu,t,v); vu-=vu.mean()
    P=int(round(n*T/2e-6)); vu=vu[:P]
    sp=np.abs(np.fft.rfft(vu))/len(vu)*2; fr=np.fft.rfftfreq(len(vu),2e-6)
    h=[sp[np.argmin(abs(fr-k*f0))] for k in range(1,8)]
    return h[0], np.sqrt(sum(x*x for x in h[1:]))/h[0]*100
out={}
print("THD chaine complete, 1 kHz, CV_CUTOFF=1.5 (f-3dB 6,3 kHz), CV_VCA=2,048 (gain max), k=0")
for amp in (0.5,1.0,2.0,2.5,3.0):
    d=tran(dict(CV_CUTOFF=1.5,CV_RES=0,CV_VCA=2.048),f'dc 0 ac 1 sin(0 {amp} 1k)','12m' ,'2u',f'thd{amp}')
    t=d[:,0]; v=d[:,1]; a,th=thd(t,v,1000,4e-3,8)
    # niveau a l'entree de l'OTA : AUDIO_FILT pk / 101
    af=np.max(np.abs(d[t>4e-3,3]))
    out[amp]=dict(out_pk=a,thd=th,audio_filt_pk=af,ladder_dm_pk=float(np.max(np.abs(d[t>4e-3,5]))))
    print(" audio %.1f V pk -> ladder DM %.1f mV pk, AUDIO_FILT %.2f V pk, OUT_BUF %.3f V pk, THD %.2f %%"%(amp,out[amp]['ladder_dm_pk']*1e3,af,a,th))
print("AUTO-OSCILLATION : CV_CUTOFF=1.0 (pole ~2,6 kHz), CV_RES=1.7 (k~5), VCA ouvert")
d=tran(dict(CV_CUTOFF=1.0,CV_RES=1.7,CV_VCA=2.048),'dc 0 ac 1 pulse(0 0.5 10u 1u 1u 100u 1)','80m','4u','osc')
t=d[:,0]; w=t>60e-3
for name,col in (('OUT_BUF',1),('AUDIO_FILT',3),('ladder DM',5)):
    print(" %s : amplitude crete %.3f %s"%(name,np.max(np.abs(d[w,col])),'V' if col!=5 else 'V'))
tu=np.arange(60e-3,80e-3,4e-6); vu=np.interp(tu,t,d[:,1]); vu-=vu.mean()
sp=np.abs(np.fft.rfft(vu*np.hanning(len(vu)))); fr=np.fft.rfftfreq(len(vu),4e-6)
print(" frequence d'oscillation : %.0f Hz"%fr[np.argmax(sp)])
out['osc']=dict(out_pk=float(np.max(np.abs(d[w,1]))),filt_pk=float(np.max(np.abs(d[w,3]))),f=float(fr[np.argmax(sp)]))
json.dump(out,open('fe2_results.json','w'),indent=1)
