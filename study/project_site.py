"""Build a source-bound public viewer from immutable first outputs."""
import gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def write(path,value):
 body=(json.dumps(value,separators=(',',':'),ensure_ascii=False)+'\n').encode();(ROOT/'website'/path).write_bytes(body)
 return hashlib.sha256(body).hexdigest()
if __name__=='__main__':
 records=[json.loads(line) for line in (ROOT/'results/first-outcomes.jsonl').read_text().splitlines()]
 outcomes={r['id']:r for r in records if r['kind'] in ['control','source']}
 controls=json.loads((ROOT/'inputs/controls.json').read_text());manifest=json.loads((ROOT/'inputs/cohort-manifest.json').read_text());private=json.loads((ROOT/'sources/cohort-private.json').read_text());families={};cases=[];bundles={}
 for c in controls:
  key=f"{c['dimension']}-{c['simplex_dimension']}-{c['order']}"
  if c['map']=='identity':
   n=c['dimension'];cp=c['control_coordinates'];families[key]={'n':n,'s':c['simplex_dimension'],'p':c['order'],'nodes':[[cp[i+2*j] for j in range(n)] for i in range(0,len(cp),2*n)]}
  cases.append({'id':c['id'],'group':'control','family':key,'name':c['map'].replace('_',' '),'coordinates':c['control_coordinates'],'analytic_first_zero':c['analytic_first_zero'],'initial':outcomes[c['id']]['initial'],'reference':outcomes[c['id']]['reference']})
 mapping={(2,3):(2,1),(2,6):(2,2),(2,10):(2,3),(2,15):(2,4),(2,4):(1,1),(2,9):(1,2),(3,4):(3,1),(3,10):(3,2),(3,20):(3,3),(3,8):(1,1),(3,6):(2,1)}
 groups={}
 for f in manifest['files']:
  key=f['member'].removeprefix('meshes/').removesuffix('.hdf5').replace('/','-');groups[key]={**f,'key':key,'file':f'data/{key}.json'};bundles[key]={}
 for c in private:
  n=c['dimension'];s,p=mapping[n,c['nodes_per_element']];group=c['member'].removeprefix('meshes/').removesuffix('.hdf5').replace('/','-');r=outcomes[c['id']]
  cases.append({'id':c['id'],'group':group,'family':f'{n}-{s}-{p}','name':c['id'],'row':c['source_row_zero_based'],'block':c['block'],'coordinate_hash':c['binary64_hex_sha256'],'initial':r['initial'],'reference':r.get('reference')})
  bundles[group][c['id']]=c['control_coordinates']
 for key,value in bundles.items():groups[key]['runtime_sha256']=write(groups[key]['file'],value)
 summary=json.loads((ROOT/'results/summary.json').read_text());summary={**summary,'limits':['Authored batches of filtered released queries, not original simultaneous simulation timesteps.','Native x86_64 Linux with the original SIMD interval layer and explicit instrumentation/resource caps.','Reference replay reuses the same kernel; it is not an independent numerical proof.','Recorded kernel/feature/sort accounting is not end-to-end simulator wall time.','First summary environment label is corrected separately in FIRST_METADATA_CORRECTION.md.']}
 index={'scope':'Saved finite-source diagnostic. Numerical rendering does not certify positivity or global collision freedom. Bounds and termination statuses come from the recorded native checker.','summary':summary,'families':families,'groups':groups,'cases':cases,'native_run':48943482960,'native_head':'e3d0e1982133ef536853b1a8f08cd2850d9d1b01','source_commit':'56d8cf8ac14e27cd10a1621692bdfa8be9c4d878'}
 write('data/index.json',index)
 write('data/batches.json',[r for r in records if r['kind']=='batch'])
 print(len(cases),'cases,',len(bundles),'source bundles,',len([r for r in records if r['kind']=='batch']),'method batches')
