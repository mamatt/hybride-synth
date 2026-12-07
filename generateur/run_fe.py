import subprocess, numpy as np, json, re
from spice_gen import netlist
def run(cv,ctrl,tag,audio='dc 0 ac 1'):
    txt=netlist(cv=cv,audio=audio)+"\n.control\nset noaskquit\n"+ctrl+"\n.endc\n.end\n"
    open(f'fe_{tag}.cir','w').write(txt)
    p=subprocess.run(['ngspice','-b',f'fe_{tag}.cir'],capture_output=True,text=True)
    return p.stdout+p.stderr
res={}
# 1) cutoff, sans resonance, VCA ouvert (CV_VCA=2.048)
for cc in (0.5,1.0,1.5,2.0):
    out=run(dict(CV_CUTOFF=cc,CV_RES=0,CV_VCA=2.048),"ac dec 40 20 100k\nwrdata fe_ac_cut%g.txt vdb(AUDIO_FILT) vdb(OUT_BUF)\n"%cc,'ac')
    d=np.loadtxt('fe_ac_cut%g.txt'%cc); f=d[:,0]; g1=d[:,1]; g2=d[:,3]
    pb=g1[np.argmin(abs(f-20))]
    i=np.where(g1<pb-3)[0][0]; f3=np.interp(pb-3,[g1[i],g1[i-1]],[f[i],f[i-1]])
    res[f'cut{cc}']=dict(passband_dB_filt=float(pb),passband_lin=float(10**(pb/20)),f3dB=float(f3),outbuf_dB=float(g2[np.argmin(abs(f-20))]))
    print('CUTOFF CV=%.1f : gain passband AUDIO_FILT = %.2f dB (%.3f), f-3dB = %.0f Hz, OUT_BUF = %.2f dB'%(cc,pb,10**(pb/20),f3,g2[np.argmin(abs(f-20))]))
# 2) resonance
for cr in (0.2,0.6,1.0,1.2,1.3,1.4):
    out=run(dict(CV_CUTOFF=1.5,CV_RES=cr,CV_VCA=2.048),"ac dec 100 50 20k\nwrdata fe_ac_res%g.txt vdb(AUDIO_FILT)\nop\nprint v(IABC_B)\n"%cr,'acr')
    d=np.loadtxt('fe_ac_res%g.txt'%cr); f=d[:,0]; g=d[:,1]; i=np.argmax(g)
    iab=max(0,(6*cr-1.4)/22e3)
    keff=12690*iab
    res[f'res{cr}']=dict(Iabc_uA=iab*1e6,k_theory=keff,peak_dB_vs_dc=float(g[i]-g[0]),f_peak=float(f[i]),dc_dB=float(g[0]))
    print('RESONANCE CV_RES=%.1f : Iabc_B=%.0f uA, k_theo=%.2f, pic %.1f dB au-dessus du gain DC (%.1f dB) a %.0f Hz'%(cr,iab*1e6,keff,g[i]-g[0],g[0],f[i]))
# 3) VCA : gain total OUT_BUF / AUDIO_FILT vs CV_VCA (a 1 kHz, cutoff ouvert, sans resonance)
rows=[]
for cv in (0.0,0.2,0.3,0.5,1.0,1.5,2.0,2.048):
    out=run(dict(CV_CUTOFF=2.0,CV_RES=0,CV_VCA=cv),"ac lin 1 1k 1k\nprint vm(AUDIO_FILT) vm(OUT_BUF)\n",'acv')
    m=re.findall(r"vm\((audio_filt|out_buf)\)\s*=\s*([-\d.e+]+)",out)
    v={a:float(b) for a,b in m}
    rows.append((cv,v['out_buf']/v['audio_filt']))
    print('VCA CV=%.3f : gain OUT_BUF/AUDIO_FILT = %.4f'%(cv,rows[-1][1]))
res['vca']=rows
json.dump(res,open('fe_results.json','w'),indent=1)
