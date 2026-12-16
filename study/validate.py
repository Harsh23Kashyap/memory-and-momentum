"""Independent reconstruction from source rows, without importing collector."""
import csv,json,math,hashlib,statistics
from pathlib import Path
from collections import defaultdict,Counter
P=Path(__file__).resolve().parents[1]
for n,h in json.loads((P/'STUDY_FREEZE.json').read_text()).items():assert hashlib.sha256((P/n).read_bytes()).hexdigest()==h
source=defaultdict(list)
for r in csv.DictReader((P/'sources/released/Experiment2_data.csv').open()):source[r['participant.code'],r['player.tax']].append(r)
people=sorted({p for p,t in source});pred=json.loads((P/'first-results/predictions.json').read_text());fits=json.loads((P/'first-results/fits.json').read_text());fitidx={(r['participant'],r['test_tax']):r for r in fits};features={};totals=defaultdict(lambda:defaultdict(float))
for i,person in enumerate(people,1):
 for tax in ['0.4','0.8']:
  rows=sorted(source[person,tax],key=lambda r:int(r['trial']));fs=[]
  for t in range(1,100):
   prior=rows[:t];votes=[]
   for row in prior:
    v=tuple(float(row['player.outcome'+a]) for a in 'ABC');best=max(v);w=[j for j in range(3) if v[j]==best];votes.append(tuple(1/len(w) if j in w else 0 for j in range(3)))
   sample=[math.fsum(v[j] for v in votes)/t for j in range(3)];choice=ord(rows[t]['player.choice'])-65;previous=ord(rows[t-1]['player.choice'])-65;counts=Counter(r['player.choice'] for r in prior)
   fs.append((sample,choice,previous,[(counts[a]+1)/(t+3) for a in 'ABC']))
  features[i,tax]=fs
# Exhaustively reselect fits with independent likelihood expression.
eps=[.01]+[j/10 for j in range(1,11)];rhos=[0,.25,.5,.75,.9]
def ll(fs,e,rho):
 return math.fsum(math.log((1-rho)*((1-e)*s[c]+e/3)+rho*int(c==last)) for s,c,last,f in fs)
for i in range(1,162):
 for test,train in [('0.4','0.8'),('0.8','0.4')]:
  f=fitidx[i,test];b=max(((ll(features[i,train],e,0),e) for e in eps),key=lambda x:x[0]);x=max(((ll(features[i,train],e,r),e,r) for r in rhos for e in eps),key=lambda x:x[0]);assert (b[1],x[1],x[2])==(f['baseline_epsilon'],f['extension_epsilon'],f['extension_rho'])
for r in pred:
 i,tax,t=r['participant'],r['tax'],r['trial'];s,c,last,freq=features[i,tax][t-2];f=fitidx[i,tax]
 assert c==r['choice'] and last==r['previous']
 for j in range(3):assert abs(s[j]-r['sample'][j])<1e-12
 def mix(e,rho):return [(1-rho)*((1-e)*s[j]+e/3)+rho*int(j==last) for j in range(3)]
 expected={'sample':mix(f['baseline_epsilon'],0),'sample_repeat':mix(f['extension_epsilon'],f['extension_rho']),'uniform':[1/3]*3,'repeat95':[.05/3+.95*int(j==last) for j in range(3)],'choice_frequency':freq}
 for model,values in expected.items():
  assert abs(sum(values)-1)<1e-12
  assert all(abs(a-b)<1e-12 for a,b in zip(values,r['probabilities'][model]))
  totals[i][model]+=math.log(values[c])
summary=json.loads((P/'first-results/summary.json').read_text());ds=[totals[i]['sample_repeat']-totals[i]['sample'] for i in range(1,162)]
for model,value in summary['models_total_ll'].items():assert abs(math.fsum(totals[i][model] for i in totals)-value)<1e-7
assert abs(statistics.mean(ds)-summary['primary_mean_participant_delta'])<1e-10
assert [sum(d>1e-9 for d in ds),sum(abs(d)<=1e-9 for d in ds),sum(d< -1e-9 for d in ds)]==[summary[k] for k in ['wins','ties','losses']]
(P/'qa').mkdir(exist_ok=True);(P/'qa/independent-validation.json').write_text(json.dumps({'passed':True,'source_rows':32200,'predictions':len(pred),'probability_values':len(pred)*15,'exhaustively_reselected_fits':322,'freeze_unchanged':True,'bootstrap_independently_recomputed':False},indent=2)+'\n');print('PASS: all held-out probabilities, transferred grid fits, total scores and participant deltas independently reconstructed. Bootstrap not independently recomputed yet.')
