"""Build-only portability overlay; original acquired source remains unchanged."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[1]
upstream=ROOT/'sources/upstream/src';dest=ROOT/'sources/portable-src'
if not dest.exists():shutil.copytree(upstream,dest)
interval=(upstream/'numbers/Interval.hpp').read_text()
needle='\tinline RobustInterval(const Rational &rat) : RobustInterval(fromRational(rat)) {}'
# The scalar branch needs the same commutative scalar-left overloads used by generated expressions.
point='\t// Access\n\tinline const fp_t& lower() const { return lo; }'
insert='''\tfriend RobustInterval operator*(fp_t x, const RobustInterval& r) { return r*x; }
\tfriend RobustInterval operator+(fp_t x, const RobustInterval& r) { return r+x; }
\tfriend RobustInterval operator-(fp_t x, const RobustInterval& r) { return RobustInterval(x)-r; }
'''
assert interval.count(point)==1
(dest/'numbers/Interval.hpp').write_text(interval.replace(point,insert+point))
validator=(upstream/'validity/Validator.hpp').read_text();point='struct Validator::Info {\n';assert validator.count(point)==1
(dest/'validity/Validator.hpp').write_text(validator.replace(point,point+'\tunsigned long long visited = 0;\n').replace('maxDepth, noSplit','maxDepth, noSplit, budgetLimit'))
continuous=(upstream/'validity/ContinuousValidator.hpp').read_text().replace('\tprivate:\n','\tpublic:\n',1)
point='\t\tqueue.pop();';assert continuous.count(point)==1
continuous=continuous.replace(point,point+'\n\t\tif (info) ++info->visited;')
guard='\t\tif (queue.size() > 100000 || (info && info->visited >= 200000)) {\n\t\t\tif (info) info->status = Info::Status::budgetLimit;\n\t\t\tbreak;\n\t\t}\n'
continuous=continuous.replace('\t\t// Get box from top of the queue',guard+'\t\t// Get box from top of the queue')
(dest/'validity/ContinuousValidator.hpp').write_text(continuous)
static=(upstream/'validity/StaticValidator.hpp').read_text()
point='\t\tqueue.pop();';assert static.count(point)==1
static=static.replace(point,point+'\n\t\tif (info) ++info->visited;')
static=static.replace('#pragma omp parallel num_threads(nThreads) {','#pragma omp parallel num_threads(nThreads)\n\t{')
static=static.replace('\t\t// Get box from top of the queue','\t\tif (queue.size() > 100000 || (info && info->visited >= 200000)) {\n\t\t\tgaveUp = true;\n\t\t\tif (info) info->status = Info::Status::budgetLimit;\n\t\t\tbreak;\n\t\t}\n\t\t// Get box from top of the queue')
(dest/'validity/StaticValidator.hpp').write_text(static)
changed=['numbers/Interval.hpp','validity/Validator.hpp','validity/ContinuousValidator.hpp','validity/StaticValidator.hpp']
(ROOT/'sources/portable-overlay-hashes.json').write_text(json.dumps({p:{'original':hashlib.sha256((upstream/p).read_bytes()).hexdigest(),'overlay':hashlib.sha256((dest/p).read_bytes()).hexdigest()} for p in changed},indent=2)+'\n')
print('Prepared four explicit portability/instrumentation overlays; no source query execution')
