import subprocess, numpy as np, re, json
base=open('vca.cir').read(); head=base[:base.index('.control')]
def run(ctrl,params={},tag='v'):
    h=head
    for k,v in params.items():
        h=re.sub(r"(%s=)[^\s]+"%k, r"\g<1>%s"%v, h, count=1)
    s=h+".control\nset noaskquit\n"+ctrl+".endc\n.end\n"
    open('r_%s.cir'%tag,'w').write(s)
    return subprocess.run(['ngspice','-b','r_%s.cir'%tag],capture_output=True,text=True).stdout
def val(out,name): return float(re.search(name+r"\s*=\s*([-\d.e+]+)",out).group(1))
# 1) gain petit signal a 1 kHz et courant Iabc vs Vdac
rows=[]
for vd in np.arange(0,4.1,0.25):
    out=run("op\nprint v(ia)\nac lin 1 1k 1k\nprint vm(outn)\n",{'Vdac':'%g'%vd})
    ia=val(out,r"v\(ia\)"); g=val(out,r"vm\(outn\)")
    rows.append((vd,ia,g))
rows=np.array(rows); json.dump(rows.tolist(),open('vca_gain.json','w'))
print("Vdac  Iabc[uA]  gain[lin]  gain[dB]")
for r in rows: print("%.2f %8.1f %9.4f %8.1f"%(r[0],r[1]*1e6,r[2],20*np.log10(max(r[2],1e-9))))
# gain theorique a Iabc : gm*ratio*RL
VT=0.02585
print("theorie a Iabc=Imax: ", rows[-1][1]/(2*VT)*(100/(9900+100))*10e3)
# 2) fuite a Vdac=0 en fonction des rails +-5 % (4 coins) et DAC code 0
print("FUITE (Vdac=0) selon rails")
leak=[]
for vp,vn in ((12,-12),(12.6,-12.6),(11.4,-11.4),(12.6,-11.4),(11.4,-12.6)):
    out=run("op\nprint v(ia)\n",{'Vdac':'0','Vplus':'%g'%vp,'Vminus':'%g'%vn})
    ia=val(out,r"v\(ia\)"); leak.append((vp,vn,ia)); print(vp,vn,"Iabc(0)=%.2f uA"%(ia*1e6))
json.dump(leak,open('vca_leak.json','w'))
# seuil : Vdac a partir duquel Iabc>1uA pour chaque coin
print("SEUIL Vdac pour Iabc>1uA")
for vp,vn in ((12,-12),(12.6,-12.6),(11.4,-11.4),(12.6,-11.4),(11.4,-12.6)):
    for vd in np.arange(0,4.0,0.01):
        out=run("op\nprint v(ia)\n",{'Vdac':'%g'%vd,'Vplus':'%g'%vp,'Vminus':'%g'%vn},'s')
        if val(out,r"v\(ia\)")>1e-6: print(vp,vn,"seuil Vdac=%.2f V"%vd); break
