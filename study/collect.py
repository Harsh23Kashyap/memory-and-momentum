"""Exact k=1 sampling with cross-condition repetition transfer; no external dependencies."""
import csv,json,math,random,statistics
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
EPS=[.01,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.]
RHOS=[0.,.25,.5,.75,.9]
def features(rows):
    mass=[0.,0.,0.];hist=[0,0,0];out=[]
    for t,r in enumerate(rows):
        choice=ord(r['player.choice'])-65
        assert [int(r[k]) for k in ['safe_choice','medRisk_choice','highRisk_choice']]==[int(j==choice) for j in range(3)]
        assert r['valid_answer']=='1' and r['player.didnt_respond']=='0'
        if t:out.append({'trial':t+1,'choice':choice,'previous':ord(rows[t-1]['player.choice'])-65,'sample':[v/t for v in mass],'frequency':[(v+1)/(t+3) for v in hist]})
        pay=[float(r['player.outcome'+c]) for c in 'ABC'];best=max(pay);ties=[j for j,v in enumerate(pay) if v==best]
        for j in ties:mass[j]+=1/len(ties)
        hist[choice]+=1
    return out
def prob(f,e,rho):
    return [(1-rho)*((1-e)*v+e/3)+rho*(j==f['previous']) for j,v in enumerate(f['sample'])]
def score(fs,e,rho):return sum(math.log(prob(f,e,rho)[f['choice']]) for f in fs)
def main():
    out=ROOT/'first-results';out.mkdir(exist_ok=False)
    groups=defaultdict(list)
    with (ROOT/'sources/released/Experiment2_data.csv').open() as h:
        for r in csv.DictReader(h):groups[(r['participant.code'],r['player.tax'])].append(r)
    people=sorted({k[0] for k in groups});assert len(people)==161 and len(groups)==322
    records=[];fits=[];summaries=[]
    for i,p in enumerate(people,1):
        fs={}
        for tax in ['0.4','0.8']:
            rows=sorted(groups[p,tax],key=lambda r:int(r['trial']));assert [int(r['trial']) for r in rows]==list(range(1,101));fs[tax]=features(rows)
        totals=defaultdict(float)
        for test,train in [('0.4','0.8'),('0.8','0.4')]:
            base=max(((score(fs[train],e,0),e,0.) for e in EPS),key=lambda a:a[0])
            ext=max(((score(fs[train],e,rho),e,rho) for rho in RHOS for e in EPS),key=lambda a:a[0])
            fits.append({'participant':i,'test_tax':test,'baseline_epsilon':base[1],'extension_epsilon':ext[1],'extension_rho':ext[2],'training_baseline_ll':base[0],'training_extension_ll':ext[0]})
            for f in fs[test]:
                ps={'sample':prob(f,base[1],0),'sample_repeat':prob(f,ext[1],ext[2]),'uniform':[1/3]*3,'repeat95':[.05/3+.95*(j==f['previous']) for j in range(3)],'choice_frequency':f['frequency']}
                rec={'participant':i,'tax':test,**f,'probabilities':ps};records.append(rec)
                for name,values in ps.items():totals[name]+=math.log(values[f['choice']])
        summaries.append({'participant':i,'scores':dict(totals),'delta':totals['sample_repeat']-totals['sample']})
    ds=[x['delta'] for x in summaries];rng=random.Random(20261216);boot=sorted(statistics.mean(rng.choices(ds,k=len(ds))) for _ in range(10000))
    summary={'participants':161,'conditions':322,'scored_trials':len(records),'models_total_ll':{k:sum(x['scores'][k] for x in summaries) for k in summaries[0]['scores']},'primary_mean_participant_delta':statistics.mean(ds),'primary_ci95':[boot[249],boot[9749]],'wins':sum(d>1e-9 for d in ds),'ties':sum(abs(d)<=1e-9 for d in ds),'losses':sum(d< -1e-9 for d in ds),'scope':'Exact k=1 only; conditional predictions; not full paper reproduction or cognitive mechanism evidence.'}
    for name,data in [('predictions',records),('fits',fits),('participants',summaries),('summary',summary)]:
        (out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
