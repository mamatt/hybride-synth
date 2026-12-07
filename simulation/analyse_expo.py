import numpy as np
res={}
for t in (15,27,35,45):
    d=np.loadtxt('expo_%d.txt'%t); res[t]=(d[:,0],-d[:,1])
    print(t,"I(0)=%.3e I(4.096)=%.3e octaves=%.2f"%(res[t][1][0],res[t][1][-1],np.log2(res[t][1][-1]/res[t][1][0])))
cv,I=res[27]; VT=8.617333e-5*300.15
err=1200*(np.log2(I/I[0])-(cv/25)/(VT*np.log(2)))
print("ecart a la loi ideale (cents) min/max:",err.min(),err.max())
for t in (15,35,45):
    print(t,"C vs 27C : en haut %.0f cents, en bas %.2f cents"%(1200*np.log2(res[t][1][-1]/res[27][1][-1]),1200*np.log2(res[t][1][0]/res[27][1][0])))
