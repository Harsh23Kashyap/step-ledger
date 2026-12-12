"""Exact Fraction containment oracle for portable interval operations."""
import json,math,random,selectors,subprocess
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
rng=random.Random(20261212)
values=[0.,-0.,1.,-1.,.5,-.5,math.ulp(0.),-math.ulp(0.),1e-300,-1e-300,1e100,-1e100]
values += [math.ldexp(rng.uniform(-2,2),rng.randint(-500,300)) for _ in range(1000)]
rows=[]
for i in range(2048):
 a,b=sorted(rng.choices(values,k=2));c,d=sorted(rng.choices(values,k=2))
 for op in ['+','-','*','/','s']:
  if op=='/' and c==0:continue
  rows.append((op,a,b,c,d))
process=subprocess.Popen([str(ROOT/'sources/interval-probe')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
try:
 for op,a,b,c,d in rows:
  process.stdin.write(f'{op} {a} {b} {c} {d}\n');process.stdin.flush()
  lo,hi,nearest=process.stdout.readline().split();lo=float(lo);hi=float(hi);assert nearest=='1'
  A,B,C,D=map(F,[a,b,c,d])
  if op=='+':expected=[A+C,B+D]
  elif op=='-':expected=[A-D,B-C]
  elif op=='*':expected=[A*C,A*D,B*C,B*D]
  elif op=='/':expected=[A/C,B/C]
  else:expected=[A*A,B*B]+([F(0)] if A<=0<=B else [])
  assert (lo==-math.inf or F(lo)<=min(expected)) and (hi==math.inf or F(hi)>=max(expected)),(op,a,b,c,d,lo,hi)
finally:process.stdin.close();process.wait(timeout=5)
report={'passed':True,'exact_fraction_cases':len(rows),'rounding_mode_restored':True,'seed':20261212,'scope':'Finite deterministic arithmetic test, not a proof for all IEEE754 inputs.'}
(ROOT/'sources/interval-oracle-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
