"""First registered query-ordering run; saved outputs are never overwritten."""
import hashlib,json,math,selectors,subprocess,time,os
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FAMILIES={(2,3):(2,1),(2,6):(2,2),(2,10):(2,3),(2,15):(2,4),(2,4):(1,1),(2,9):(1,2),(3,4):(3,1),(3,10):(3,2),(3,20):(3,3),(3,8):(1,1),(3,6):(2,1)}

def family(case):
 n=case['dimension'];s,p=FAMILIES[n,case['nodes_per_element']];return n,s,p

class Driver:
 def __init__(self):
  self.error=(ROOT/'sources/driver-runtime-stderr.txt').open('a')
  self.process=subprocess.Popen([str(ROOT/'sources/driver')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.error,text=True,bufsize=1)
  self.selector=selectors.DefaultSelector();self.selector.register(self.process.stdout,selectors.EVENT_READ)
 def call(self,mode,signature,cp,cutoff=1.):
  self.process.stdin.write(' '.join(map(str,[mode,*signature,cutoff,*cp]))+'\n');self.process.stdin.flush()
  if not self.selector.select(timeout=60):raise TimeoutError('No driver response within 60 seconds')
  line=self.process.stdout.readline()
  if not line:raise RuntimeError('Driver exited before response; see saved stderr')
  values=line.split()
  if mode==3:return [float.fromhex(x) for x in values]
  if mode==0:
   assert len(values)==3;return {'validity':int(values[0]),'visited':int(values[1]),'status':int(values[2])}
  if mode==1:
   assert len(values)==7
   result={'lower':float(values[0]),'upper_or_sentinel':float(values[1]),'visited':int(values[2]),'status':int(values[3]),'space_depth':int(values[4]),'time_depth':int(values[5]),'kernel_ns':int(values[6])}
   assert all(math.isfinite(result[k]) for k in ['lower','upper_or_sentinel']);assert 0<=result['lower']<=1
   return result
  assert len(values)==4
  return {'constant':float(values[0]),'boundary':float(values[1]),'constant_feature_ns':int(values[2]),'boundary_extra_ns':int(values[3])}
 def close(self):
  self.process.stdin.close()
  try:self.process.wait(timeout=5)
  except subprocess.TimeoutExpired:self.process.terminate();self.process.wait(timeout=5)
  self.selector.close();self.error.close()

def check_freeze():
 for name,expected in json.loads((ROOT/('sources/NATIVE_EXECUTION.json' if os.getenv('STUDY_NATIVE_ENV')=='1' else 'EXECUTION_BINDING.json')).read_text())['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name
 for name,expected in json.loads((ROOT/'FREEZE.json').read_text()).items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name

if __name__=='__main__':
 check_freeze();out=ROOT/'results';out.mkdir(exist_ok=True)
 driver=Driver();started=time.perf_counter();references={};scores={};eligible={};groups=defaultdict(list)
 try:
  with (out/'first-outcomes.jsonl').open('x') as stream:
   def save(record):stream.write(json.dumps(record,separators=(',',':'))+'\n');stream.flush()
   for case in json.loads((ROOT/'inputs/controls.json').read_text()):
    signature=(case['dimension'],case['simplex_dimension'],case['order']);cp=case['control_coordinates']
    initial=driver.call(0,signature,cp);reference=driver.call(1,signature,cp)
    save({'kind':'control','id':case['id'],'initial':initial,'reference':reference})
    assert initial['validity']==0,case['id']
    if case['expect_valid_throughout']:assert reference['lower']==1,case['id']
    else:
     root=case['analytic_first_zero']
     assert reference['lower']<=root+1e-12,case['id']
     if reference['status'] in [1,2]:
      assert reference['upper_or_sentinel']>=root-1e-12 and reference['upper_or_sentinel']-reference['lower']<.01,case['id']
     else:assert reference['status'] in [4,5,6],case['id']
   for case in json.loads((ROOT/'sources/cohort-private.json').read_text()):
    signature=family(case);cp=case['control_coordinates'];assert driver.call(3,signature,cp)==cp,case['id'];initial=driver.call(0,signature,cp)
    record={'kind':'source','id':case['id'],'initial':initial}
    if initial['validity']==0:
     reference=driver.call(1,signature,cp);score=driver.call(2,signature,cp)
     assert math.isfinite(score['constant']) and math.isfinite(score['boundary'])
     record.update(reference=reference,scores=score);references[case['id']]=reference;scores[case['id']]=score;eligible[case['id']]=case;groups[(case['member'],case['block'])].append(case)
    else:record['disposition']='initial_validity_unconfirmed'
    save(record)
   print('Source collection complete; beginning fixed order comparisons',flush=True)
   for (member,block),cases in groups.items():
    for method in ['original','constant','boundary']:
     start=time.perf_counter_ns()
     order=sorted(cases,key=(lambda c:c['source_row_zero_based']) if method=='original' else (lambda c:(scores[c['id']][method],c['source_row_zero_based'])))
     sort_ns=time.perf_counter_ns()-start;cutoff=1.;queries=[]
     for case in order:
      result=driver.call(1,family(case),case['control_coordinates'],cutoff)
      queries.append({'id':case['id'],'cutoff_before':cutoff,**result});cutoff=min(cutoff,result['lower'])
     record={'kind':'batch','member':member,'block':block,'method':method,'size':len(cases),'global_lower':cutoff,'reference_lower':min(references[c['id']]['lower'] for c in cases),'visited':sum(q['visited'] for q in queries),'kernel_ns':sum(q['kernel_ns'] for q in queries),'sort_ns':sort_ns,'feature_ns':sum(scores[c['id']]['constant_feature_ns']+(scores[c['id']]['boundary_extra_ns'] if method=='boundary' else 0) for c in cases) if method!='original' else 0,'queries':queries}
     save(record);assert cutoff==record['reference_lower'],(member,block,method)
    print(member,block,flush=True)
   save({'kind':'terminal','elapsed_seconds':time.perf_counter()-started,'source_records':3584,'controls':47,'eligible':len(eligible),'batches':len(groups)})
 finally:driver.close()
