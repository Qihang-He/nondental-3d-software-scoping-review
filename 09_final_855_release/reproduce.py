# Run with Python 3 and numpy, scipy, scikit-learn.
from pathlib import Path
from collections import Counter as C
import csv, hashlib, runpy
import numpy as np
from scipy.spatial.distance import squareform,pdist
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.stats import chi2_contingency
from sklearn.metrics import adjusted_rand_score as ari, silhouette_score
Q=Path(__file__).resolve().parent
def read(name):
 with (Q/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(path,header,rows):
 expected=read(path.name)
 assert len(expected)==len(rows)
 for row,r in zip(rows,expected):
  for key,val in zip(header,row):
   if val is None:assert not r[key]
   elif isinstance(val,(float,np.floating)):assert np.isclose(val,float(r[key]),atol=1e-9)
   else:assert str(val)==r[key],(key,val,r[key])
def join(values):return '; '.join(sorted(values))
a=read('analysis.csv'); m=read('matrix.csv');N=len(a)
assert N==len(m)==855 and [r['Record key'] for r in a]==[r['Key'] for r in m]
M0=np.array([list(r.values())[1:] for r in m],int)
A,B,H=M0[:,:12],M0[:,12:18],M0[:,18:]
X=np.c_[B,H]
def cluster():
 dist=squareform(pdist(X,'jaccard'));orders=[];boots=[];sol=[];members=[]
 def fit(ix,i):
  dd=dist[np.ix_(ix,ix)];z=linkage(squareform(dd,checks=False),method='average');lab={};scores={}
  for k in (range(2,9) if i>=-1 else [4,6]):
   l=lab[k]=fcluster(z,k,'maxclust');c=C(l)
   if i>=-1:
    ss=silhouette_score(dd,l,metric='precomputed');ok=min(c.values())>=.05*N
    sol.append([i,k,len(c),join(map(str,sorted(c.values()))),ok,ss])
    if ok:scores[k]=ss
  return lab,max(scores,key=scores.get) if scores else None
 base,k=fit(np.arange(N),-1);assert k==6
 for i in range(20):
  ix=np.random.default_rng(i).permutation(N);l,k=fit(ix,i)
  orders.append([i,k,ari(base[6][ix],l[k]) if k else None,*[ari(base[j][ix],l[j]) for j in [4,6]]])
 for i,ix in enumerate(np.random.default_rng(20260912).integers(N,size=(100,N))):
  l,_=fit(ix,-2);boots.append([i,*[ari(base[j][ix],l[j]) for j in [4,6]]])
 write(Q/'K.csv',['seed','K','actual','sizes','eligible','silhouette'],sol)
 write(Q/'orders.csv',['seed','selected','reselected','fixed4','fixed6'],orders)
 write(Q/'bootstrap.csv',['iteration','fixed4','fixed6'],boots)
 print('orders',C(r[1] for r in orders),np.nanmean(np.array(orders,float),0),'boot',np.mean(boots,0),np.std(boots,0))

 return base
base=cluster()
for k,col in [(4,'Sensitivity K4'),(6,'Selected K6')]:
 assert list(base[k])==[int(r[col]) for r in a]
for M,row in zip([A,B],read('permutation.csv')):
 m=M.T@H;chi,p,df,e=chi2_contingency(m);rng=np.random.default_rng(20261115)
 def cs(t):return (t*t/(t.sum(1)[:,None]*t.sum(0)[None,:])).sum()*t.sum()-t.sum()
 null=np.array([cs(M.T@rng.permutation(H)) for _ in range(10000)])
 assert np.isclose(float(row['chi']),chi) and int(row['exceed'])==sum(null>=chi-1e-8)
 assert np.isclose(float(row['V']),np.sqrt(chi/m.sum()/(min(m.shape)-1)))
 print(row['test'],chi,row['V'],row['p'])
ev={r['Record key']:r['period'] for r in read('Evidence.csv')}
assert len(ev)==42 and 'unknown' not in set(ev.values())
assert C(r['Half2'] for r in a if r['Half2']!='unknown')==C({r['period']:int(r['archived']) for r in read('Counts.csv')})
assert C(ev.get(r['Record key'],r['Half2']) for r in a)==C({r['period']:int(r['expanded']) for r in read('Counts.csv')})
runpy.run_path(str(Q/'verify.py'))
print('Checks passed')
