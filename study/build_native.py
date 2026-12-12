import hashlib,json,platform,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];source=ROOT/'sources/native-src'
assert platform.machine() in ['x86_64','AMD64']
families=[(2,2,p) for p in range(1,5)]+[(2,1,p) for p in (1,2)]+[(3,3,p) for p in (1,2,3)]+[(3,1,1),(3,2,1)]
files=['numbers/Interval.cpp','numbers/Matrix.cpp','validity/Validator.cpp','validity/cornerIndices.cpp']
for n,s,p in families:
 for folder,prefix in [('lagvec','lagrangeVector'),('lagvecT','lagrangeVectorT'),('transmat','transMatrices'),('transmatT','transMatricesT')]:files.append(f'validity/{folder}/{prefix}_{n}_{s}_{p}.cpp')
command=['g++','-std=c++20','-O2','-fno-fast-math','-frounding-math','-ffp-contract=off','-msse2','-mavx2','-mfma','-DIPRED_ARITHMETIC','-I'+str(source),'-I'+str(ROOT/'sources/indirect/include'),str(ROOT/'study/driver.cpp')]+[str(source/f) for f in files]+['-lgmpxx','-lgmp','-o',str(ROOT/'sources/driver')]
subprocess.run(command,check=True)
assert hashlib.sha256((ROOT/'sources/cohort-private.json').read_bytes()).hexdigest()==json.loads((ROOT/'EXECUTION_BINDING.json').read_text())['files']['sources/cohort-private.json']
binding={'files':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['sources/driver','sources/cohort-private.json','sources/native-overlay-manifest.json']},'platform':platform.platform(),'machine':platform.machine(),'python':platform.python_version(),'compiler':subprocess.check_output(['g++','--version'],text=True),'command':command,'families':families,'original_interval_source_unchanged':True,'before_source_execution':True}
(ROOT/'sources/NATIVE_EXECUTION.json').write_text(json.dumps(binding,indent=2)+'\n')
print('Native execution binding prepared before queries',binding['files']['sources/driver'],flush=True)
