"""Compile only the eleven source cohort families; do not execute any query."""
import subprocess,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'sources/portable-src';families=[(2,2,p) for p in range(1,5)]+[(2,1,p) for p in (1,2)]+[(3,3,p) for p in (1,2,3)]+[(3,1,1),(3,2,1)]
files=['numbers/Interval.cpp','numbers/Matrix.cpp','validity/Validator.cpp','validity/cornerIndices.cpp']
for n,s,p in families:
 for folder,prefix in [('lagvec','lagrangeVector'),('lagvecT','lagrangeVectorT'),('transmat','transMatrices'),('transmatT','transMatricesT')]:files.append(f'validity/{folder}/{prefix}_{n}_{s}_{p}.cpp')
command=['clang++','-std=c++20','-O2','-fno-fast-math','-frounding-math','-ffp-contract=off','-Wno-cpp','-Wno-deprecated-literal-operator','-I'+str(source),'-I/opt/homebrew/include','-L/opt/homebrew/lib',str(ROOT/'study/driver.cpp')]+[str(source/f) for f in files]+['-lgmpxx','-lgmp','-o',str(ROOT/'sources/driver')]
with (ROOT/'sources/all-family-build-stdout.txt').open('w') as out,(ROOT/'sources/all-family-build-stderr.txt').open('w') as err:subprocess.run(command,stdout=out,stderr=err,check=True)
(ROOT/'sources/build-proof.json').write_text(json.dumps({'families':families,'command':command,'binary_sha256':hashlib.sha256((ROOT/'sources/driver').read_bytes()).hexdigest(),'compiled_only_no_queries_executed':True},indent=2)+'\n')
print('Compiled',len(families),'families',flush=True)
