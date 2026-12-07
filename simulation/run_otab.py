import subprocess, numpy as np, json
base=open('ladder.cir').read(); head=base[:base.index('.control')]
head=head.replace("V(k)*(V(a4)-V(b4))","520*V(k)*tanh((V(a4)-V(b4))/0.0517)")   # Vk = courant Iabc de l'OTA B [A] ; Rfb = 520 ohm
head=head.replace("Vcv cv 0 2.0","Vcv cv 0 2.5")
res={}
for ib in (100e-6,250e-6,350e-6,400e-6,450e-6,500e-6):
    s=head.replace("Vk k 0 0","Vk k 0 %g"%ib)+".control\nset noaskquit\nac dec 100 200 20k\nwrdata otab_ac_%d.txt vdb(a4,b4)\n.endc\n.end\n"%int(ib*1e6)
    open('r_ob.cir','w').write(s); subprocess.run(['ngspice','-b','r_ob.cir'],capture_output=True)
    d=np.loadtxt('otab_ac_%d.txt'%int(ib*1e6)); i=np.argmax(d[:,1])
    keff=ib*520/0.0517
    res[int(ib*1e6)]=dict(k_eff=keff,peak_dB=float(d[i,1]),f_peak=float(d[i,0]))
    print("Iabc_B=%3d uA  k_eff=%.2f  pic=%.1f dB @ %.0f Hz"%(ib*1e6,keff,d[i,1],d[i,0]))
# transitoire a Iabc_B=500 uA (k_eff=5,03)
s=head.replace("Vk k 0 0","Vk k 0 500u").replace("Vin vin 0 dc 0 ac 1","Vin vin 0 dc 0 ac 1 pulse(0 2m 10u 1u 1u 100u 1)")+".control\nset noaskquit\ntran 2u 40m uic\nwrdata otab_tran.txt v(a4,b4)\n.endc\n.end\n"
open('r_ob.cir','w').write(s); subprocess.run(['ngspice','-b','r_ob.cir'],capture_output=True)
d=np.loadtxt('otab_tran.txt'); t=d[:,0]; v=d[:,1]; w=t>30e-3
tu=np.arange(30e-3,40e-3,2e-6); vu=np.interp(tu,t[w],v[w]); vu-=vu.mean()
sp=np.abs(np.fft.rfft(vu*np.hanning(len(vu)))); fr=np.fft.rfftfreq(len(vu),2e-6)
res['osc_500uA']=dict(amp_pk_mV=float(np.max(np.abs(vu))*1e3),f_osc=float(fr[np.argmax(sp)]))
print("Oscillation OTA B 500 uA :",res['osc_500uA'])
json.dump(res,open('otab.json','w'),indent=1)
