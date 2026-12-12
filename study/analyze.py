"""Registered finite-sample work and timing accounting."""
import collections,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 records=[json.loads(line) for line in (ROOT/'results/first-outcomes.jsonl').read_text().splitlines()];assert records[-1]['kind']=='terminal'
 batches=[r for r in records if r['kind']=='batch'];paired=collections.defaultdict(dict)
 for b in batches:paired[b['member'],b['block']][b['method']]=b
 methods=['original','constant','boundary'];totals={m:{key:sum(b[key] for b in batches if b['method']==m) for key in ['visited','kernel_ns','feature_ns','sort_ns']} for m in methods}
 for total in totals.values():total['accounted_ns']=sum(total[k] for k in ['kernel_ns','feature_ns','sort_ns'])
 byfile={}
 for member in sorted({b['member'] for b in batches}):byfile[member]={m:sum(b['visited'] for b in batches if b['member']==member and b['method']==m) for m in methods}
 differences=[p['boundary']['visited']-p['constant']['visited'] for p in paired.values()]
 source=[r for r in records if r['kind']=='source'];eligible=[r for r in source if 'reference' in r]
 result={'source_count':len(source),'initial_confirmed':len(eligible),'initial_unconfirmed':len(source)-len(eligible),'planned_batches':224,'eligible_batches':len(paired),'empty_batches':224-len(paired),'methods':totals,'primary_relative_work_change':(totals['boundary']['visited']-totals['constant']['visited'])/totals['constant']['visited'],'paired_boundary_wins':sum(d<0 for d in differences),'paired_boundary_losses':sum(d>0 for d in differences),'paired_ties':sum(d==0 for d in differences),'control_status_counts':dict(collections.Counter(r['reference']['status'] for r in records if r['kind']=='control')),'zero_global_cutoff_batches':sum(p['constant']['global_lower']==0 for p in paired.values()),'reference_status_counts':dict(collections.Counter(r['reference']['status'] for r in eligible)),'by_file_queue_pops':byfile,'limits':['Authored batches of filtered released queries, not original simultaneous simulation timesteps.','Scalar ARM adaptation; reference replay reuses this kernel.','No full simulator or original hardware timing reproduction.','Queue-work and feature/kernel/sort accounting are not end-to-end wall time.','No independent population inference or tuned ranking.']}
 (ROOT/'results/summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
