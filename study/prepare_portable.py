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
(dest/'validity/Validator.hpp').write_text(validator.replace(point,point+'\tunsigned long long visited = 0;\n'))
continuous=(upstream/'validity/ContinuousValidator.hpp').read_text().replace('\tprivate:\n','\tpublic:\n',1)
point='\t\tqueue.pop();';assert continuous.count(point)==1
continuous=continuous.replace(point,point+'\n\t\tif (info) ++info->visited;')
(dest/'validity/ContinuousValidator.hpp').write_text(continuous)
changed=['numbers/Interval.hpp','validity/Validator.hpp','validity/ContinuousValidator.hpp']
(ROOT/'sources/portable-overlay-hashes.json').write_text(json.dumps({p:{'original':hashlib.sha256((upstream/p).read_bytes()).hexdigest(),'overlay':hashlib.sha256((dest/p).read_bytes()).hexdigest()} for p in changed},indent=2)+'\n')
print('Prepared three explicit portability/instrumentation overlays; no source query execution')
