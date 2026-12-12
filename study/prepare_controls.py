"""Authored analytic controls using the pinned implementation's node ordering."""
import ast,json,hashlib
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'sources/upstream/polyfem_indices.py'
module=ast.parse(path.read_text());assert all(isinstance(node,ast.FunctionDef) for node in module.body)
scope={};exec(compile(module,str(path),'exec'),scope)
families=[(2,2,p) for p in range(1,5)]+[(2,1,p) for p in (1,2)]+[(3,3,p) for p in (1,2,3)]+[(3,1,1),(3,2,1)]
controls=[]
for n,s,p in families:
 nodes=[[Fraction(x,p) for x in node] for node in scope['index_set_polyfem'](n,s,p)]
 maps=['identity','translation','single_flip','double_flip']
 if (n,s,p) in [(2,2,2),(2,2,4),(2,1,2)]:maps.append('curved_boundary')
 for name in maps:
  cp=[]
  for node in nodes:
   endpoint=list(node)
   if name=='translation':endpoint=[x+Fraction(1,4) for x in node]
   if name=='single_flip':endpoint[0]=-node[0]
   if name=='double_flip':endpoint[0]=-2*node[0];endpoint[1]=-node[1]/2
   if name=='curved_boundary':endpoint[0]=node[0]-node[0]*node[0]
   for before,after in zip(node,endpoint):cp.extend([float(before),float(after)])
  expected={'identity':1,'translation':1,'single_flip':.5,'double_flip':1/3,'curved_boundary':.5}[name]
  controls.append({'id':f'control:{n}-{s}-{p}:{name}','dimension':n,'simplex_dimension':s,'order':p,'control_coordinates':cp,'analytic_first_zero':expected,'expect_valid_throughout':name in ['identity','translation'],'map':name})
(ROOT/'inputs/controls.json').write_text(json.dumps(controls,indent=2)+'\n')
print(len(controls),'authored controls, no validator execution')
