from pathlib import Path
import numpy as np
import csv
folder=Path(__file__).parent
for case in ['Vitesse_Brusque','Rampe_2s','Rampe_5s']:
 t,v,m,q,e,mix=np.loadtxt(folder/(case+'_bilan.csv'),delimiter=',',skiprows=1).T
 assert np.allclose(m,998.2*(v-v[0]))
 assert np.allclose(e,m+q)
 print(case,'stock perdu (kg)',round(-m[-1],3),'export (kg)',round(q[-1],3),'écart (%)',round(100*e[-1]/(v[0]*998.2),4))
s=np.loadtxt(folder/'Sondes.csv',delimiter=',',skiprows=1)
for k in range(1,7,2):
 a,b=s[:,k].argmax(),s[:,k+1].argmax()
 print('crêtes 15 et 18 m (mm)',s[a,k],s[b,k+1],'célérité apparente (m/s)',3/(s[b,0]-s[a,0]))
