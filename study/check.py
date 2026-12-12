"""Independent saved-bound/work audit and fresh reference replay, not a new experiment."""
import hashlib,json,subprocess,selectors
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
 for name,h in json.loads((ROOT/'FREEZE.json').read_text()).items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
 records=[json.loads(line) for line in (ROOT/'results/first-outcomes.jsonl').read_text().splitlines()]
 assert records[-1]['kind']=='terminal'
 controls={c['id']:c for c in json.loads((ROOT/'inputs/controls.json').read_text())}
 source={c['id']:c for c in json.loads((ROOT/'sources/cohort-private.json').read_text())}
 refs={r['id']:r for r in records if r['kind']=='source'};assert len(refs)==3584
 groups=defaultdict(list);batches=[r for r in records if r['kind']=='batch']
 for row in records:
  if row['kind']=='control':
   c=controls[row['id']];r=row['reference'];assert row['initial']['validity']==0
   if c['expect_valid_throughout']:assert r['lower']==1
   else:
    assert r['lower']<=c['analytic_first_zero']+1e-12
    if r['status'] in [1,2]:assert c['analytic_first_zero']<=r['upper_or_sentinel']+1e-12 and r['upper_or_sentinel']-r['lower']<.01
    else:assert r['status'] in [4,5,6]
 for case in source.values():
  if 'reference' in refs[case['id']]:groups[case['member'],case['block']].append(case['id'])
 for batch in batches:
  ids=groups[batch['member'],batch['block']];assert set(q['id'] for q in batch['queries'])==set(ids)
  cutoff=1.;visited=0
  for q in batch['queries']:
   assert q['cutoff_before']==cutoff;cutoff=min(cutoff,q['lower']);visited+=q['visited']
  assert cutoff==batch['global_lower']==min(refs[i]['reference']['lower'] for i in ids)
  assert visited==batch['visited']
 assert len(batches)==3*len(groups)
 # Separate replay loop does not import experiment runner or its parser.
 families={(2,3):(2,1),(2,6):(2,2),(2,10):(2,3),(2,15):(2,4),(2,4):(1,1),(2,9):(1,2),(3,4):(3,1),(3,10):(3,2),(3,20):(3,3),(3,8):(1,1),(3,6):(2,1)}
 replayed=0
 with (ROOT/'sources/checker-stderr.txt').open('a') as err:
  process=subprocess.Popen([str(ROOT/'sources/driver')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,bufsize=1)
  try:
   selector=selectors.DefaultSelector();selector.register(process.stdout,selectors.EVENT_READ)
   for id,row in refs.items():
    if 'reference' not in row:continue
    c=source[id];n=c['dimension'];s,p=families[n,c['nodes_per_element']]
    process.stdin.write(' '.join(map(str,[1,n,s,p,1.,*c['control_coordinates']]))+'\n');process.stdin.flush()
    assert selector.select(60),'Replay timeout'
    values=process.stdout.readline().split();assert len(values)==7
    expected=row['reference'];assert float(values[0])==expected['lower'] and float(values[1])==expected['upper_or_sentinel']
    assert int(values[2])==expected['visited'] and int(values[3])==expected['status'];replayed+=1
  finally:
   process.stdin.close();process.wait(timeout=5)
 report={'passed':True,'source_records':3584,'analytic_controls':len(controls),'unresolved_controls':sum(r['reference']['status'] in [4,5,6] for r in records if r['kind']=='control'),'authored_batches':len(groups),'method_batches':len(batches),'references_replayed':replayed,'limits':'Reference replay reuses the adapted kernel; batch arithmetic and analytic control oracles are independently checked. This is not a formal proof of the port or a full simulator reproduction.'}
 (ROOT/'results/independent-check.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
