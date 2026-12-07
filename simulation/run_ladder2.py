import subprocess, numpy as np, re, json
exec(open('run_ladder.py').read().split("# --- 1)")[0])
# --- 1bis) correction : -3 dB theorique d'une chaine de 4 poles identiques = 0.435*fpole
fc=json.load(open('fc_sim.json'))
for cv,v in fc.items():
    v['f3_theory']=v['f_pole_theory']*(2**0.25-1)**0.5
    v['ratio_sim_theory']=v['f3dB']/v['f3_theory']
json.dump(fc,open('fc_sim.json','w'),indent=1)
print("CUTOFF  cv  I_tail[uA]  f3dB_sim  f3dB_theo  ratio")
for cv,v in fc.items(): print(cv,"%.2f"%(v['I_tail']*1e6),"%.0f"%v['f3dB'],"%.0f"%v['f3_theory'],"%.3f"%v['ratio_sim_theory'])
# --- 2) resonance : AC a cv=2.0
reson={}
for k in (0,1,2,3,3.5,3.8,3.95):
    run(2.0,k,"ac dec 100 50 20k\nwrdata ac_k%g.txt vdb(a4,b4)\n"%k,"acr")
    d=load('ac_k%g.txt'%k); f=d[:,0]; m=d[:,1]
    i=np.argmax(m); reson[k]=dict(peak_dB=float(m[i]),peak_f=float(f[i]),dc_dB=float(m[0]))
print("RESONANCE k : peak_dB, f_peak, gain_dc_dB"); 
for k,v in reson.items(): print(k,"%.1f"%v['peak_dB'],"%.0f"%v['peak_f'],"%.1f"%v['dc_dB'])
json.dump(reson,open('reson.json','w'),indent=1)
