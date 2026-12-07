import numpy as np, json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(3,2,figsize=(13,13)); ax=ax.ravel()
# 1 expo
for t,c in ((15,'tab:blue'),(27,'k'),(35,'tab:orange'),(45,'tab:red')):
    d=np.loadtxt(f'expo_{t}.txt'); ax[0].semilogy(d[:,0],-d[:,1]*1e6,color=c,label=f'{t} °C')
ax[0].set_title('A. Convertisseur expo : courant de queue vs CV (DAC)'); ax[0].set_xlabel('Tension DAC MCP4728 [V]'); ax[0].set_ylabel('I queue [µA]'); ax[0].grid(True,which='both',alpha=.3); ax[0].legend()
# 2 derive
d27=np.loadtxt('expo_27.txt')
for t,c in ((15,'tab:blue'),(35,'tab:orange'),(45,'tab:red')):
    d=np.loadtxt(f'expo_{t}.txt'); ax[1].plot(d[:,0],1200*np.log2(d[:,1]/d27[:,1]),color=c,label=f'{t} °C vs 27 °C')
ax[1].set_title('A. Dérive en température (sans compensation)'); ax[1].set_xlabel('Tension DAC [V]'); ax[1].set_ylabel('écart [cents]'); ax[1].grid(alpha=.3); ax[1].legend()
# 3 ladder cutoff
for cv in (0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0):
    d=np.loadtxt('ac_cv%g.txt'%cv); ax[2].semilogx(d[:,0],d[:,1],label=f'CV={cv} V')
ax[2].set_ylim(-80,3); ax[2].set_xlim(10,2e5); ax[2].set_title('B. Ladder 4 pôles, k=0 : réponse vs CV'); ax[2].set_xlabel('Hz'); ax[2].set_ylabel('dB'); ax[2].grid(True,which='both',alpha=.3); ax[2].legend(fontsize=7,ncol=2)
# 4 resonance
for k in (0,1,2,3,3.5,3.8,3.95):
    d=np.loadtxt('ac_k%g.txt'%k); ax[3].semilogx(d[:,0],d[:,1],label=f'k={k}')
ax[3].set_title('B. Ladder, CV=2,0 V : résonance (k=4 : oscillation)'); ax[3].set_xlabel('Hz'); ax[3].set_ylabel('dB'); ax[3].grid(True,which='both',alpha=.3); ax[3].legend(fontsize=8)
# 5 oscillation
for k,c in ((4.6,'tab:green'),(5.0,'tab:purple')):
    d=np.loadtxt('osc_k%g.txt'%k); ax[4].plot(d[:,0]*1e3,d[:,1]*1e3,color=c,lw=.6,label=f'k={k}')
ax[4].set_title('B. Auto-oscillation (CV=2,5 V) : sortie différentielle'); ax[4].set_xlabel('ms'); ax[4].set_ylabel('mV'); ax[4].grid(alpha=.3); ax[4].legend()
# 6 VCA
g=np.array(json.load(open('vca_gain.json')))
ax[5].plot(g[:,0],g[:,2],'o-',label='gain petit signal (lin.)'); ax[5].axvline(0.48,color='gray',ls='--'); ax[5].text(0.52,0.05,'seuil 0,48 V\n(rails ±5 %)',fontsize=8)
ax[5].set_title('C. VCA OTA : gain vs tension DAC (1/100, RL=10 kΩ)'); ax[5].set_xlabel('Tension DAC [V]'); ax[5].set_ylabel('gain linéaire'); ax[5].grid(alpha=.3); ax[5].legend()
plt.tight_layout(); plt.savefig('etape2_resultats.png',dpi=110)
print('ok')
