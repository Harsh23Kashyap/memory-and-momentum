from pathlib import Path
import json,hashlib,math
P=Path(__file__).resolve().parents[1]
for n,h in json.loads((P/'PUBLIC_EVIDENCE_SEAL.json').read_text()).items():assert hashlib.sha256((P/n).read_bytes()).hexdigest()==h,n
study=json.loads((P/'site/study.json').read_text());assert study['summary']==json.loads((P/'first-results/summary.json').read_text());assert study['participants']==json.loads((P/'first-results/participants.json').read_text())
fits=json.loads((P/'first-results/fits.json').read_text());all_fits=[];totals={};seen=0
for person in study['participants']:
 i=person['participant'];p=json.loads((P/f'site/people/{i}.json').read_text());assert p['participant']==i and len(p['rows'])==198;assert p['fits']==[r for r in fits if r['participant']==i];all_fits+=p['fits'];scores={k:0. for k in person['scores']}
 for r in p['rows']:
  assert r['participant']==i and 2<=r['trial']<=100 and r['tax'] in ['0.4','0.8'];assert set(r)=={'participant','tax','trial','choice','previous','sample','frequency','probabilities'}
  for k,ps in r['probabilities'].items():assert len(ps)==3 and min(ps)>0 and abs(sum(ps)-1)<1e-10;scores[k]+=math.log(ps[r['choice']])
  seen+=1
 for k,v in scores.items():assert abs(v-person['scores'][k])<1e-8;totals[k]=totals.get(k,0)+v
assert seen==31878
for k,v in totals.items():assert abs(v-study['summary']['models_total_ll'][k])<1e-7
for f in (P/'site').rglob('*'):
 if f.is_file():
  text=f.read_text();assert all(s not in text for s in ['participant.code','mturk_worker_id','participant.time_started','participant.ip_address'])
print('PASS161aliasbundles/31878predictions/publicseals/projections/no raw metadata keys')
