"""Retain original SIMD interval implementation; expose/count/cap serial kernel only."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[1];source=ROOT/'sources/upstream/src';dest=ROOT/'sources/native-src'
if not dest.exists():shutil.copytree(source,dest)
validator=(source/'validity/Validator.hpp').read_text().replace('struct Validator::Info {\n','struct Validator::Info {\n\tunsigned long long visited = 0;\n').replace('maxDepth, noSplit','maxDepth, noSplit, budgetLimit')
(dest/'validity/Validator.hpp').write_text(validator)
continuous=(source/'validity/ContinuousValidator.hpp').read_text().replace('\tprivate:\n','\tpublic:\n',1)
continuous=continuous.replace('\t\tqueue.pop();','\t\tqueue.pop();\n\t\tif (info) ++info->visited;')
guard='\t\tif (queue.size() > 100000 || (info && info->visited >= 200000)) {\n\t\t\tif (info) info->status = Info::Status::budgetLimit;\n\t\t\tbreak;\n\t\t}\n'
continuous=continuous.replace('\t\t// Get box from top of the queue',guard+'\t\t// Get box from top of the queue')
(dest/'validity/ContinuousValidator.hpp').write_text(continuous)
static=(source/'validity/StaticValidator.hpp').read_text().replace('#pragma omp parallel num_threads(nThreads) {','#pragma omp parallel num_threads(nThreads)\n\t{')
static=static.replace('\t\tqueue.pop();','\t\tqueue.pop();\n\t\tif (info) ++info->visited;')
guard='\t\tif (queue.size() > 100000 || (info && info->visited >= 200000)) {\n\t\t\tgaveUp = true;\n\t\t\tif (info) info->status = Info::Status::budgetLimit;\n\t\t\tbreak;\n\t\t}\n'
static=static.replace('\t\t// Get box from top of the queue',guard+'\t\t// Get box from top of the queue')
(dest/'validity/StaticValidator.hpp').write_text(static)
assert (dest/'numbers/Interval.hpp').read_bytes()==(source/'numbers/Interval.hpp').read_bytes()
records={str(p.relative_to(dest)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.rglob('*')) if p.is_file()}
(ROOT/'sources/native-overlay-manifest.json').write_text(json.dumps(records,indent=2)+'\n')
print('Native overlay: original interval arithmetic unchanged; three instrumentation/access/cap files')
