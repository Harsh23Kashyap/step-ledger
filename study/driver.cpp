#include <validity/ContinuousValidator.hpp>
#include <validity/StaticValidator.hpp>
#include <cmath>
#include <string>
#include <chrono>
#include <cfenv>
using namespace element_validity;

template<uint n,uint s,uint p>
void process(int mode, double cutoff, const std::vector<double>& cp) {
 struct ReviewValidator:ContinuousValidator<n,s,p>{void bezier(const std::vector<Interval>& lag,std::vector<Interval>& b){this->matL2B.mult(lag,b);}};
 static ReviewValidator dynamic;
 static StaticValidator<n,s,p> fixed;
 dynamic.setPrecisionTarget(.01);dynamic.setMaxSubdiv(7);fixed.setMaxSubdiv(7);
 Validator::Info info;info.status=Validator::Info::Status::unknown;
 if(mode==0){
  auto valid=fixed.isValidAtTime(cp,0,nullptr,nullptr,nullptr,true,&info);
  std::cout << static_cast<int>(valid) << ' ' << info.visited << ' ' << static_cast<int>(info.status) << std::endl;return;
 }
 if(mode==1){
  double upper=2.;std::vector<uint> hierarchy;
  auto start=std::chrono::steady_clock::now();
  double lower=dynamic.maxTimeStepElement(cp,&hierarchy,&upper,cutoff,&info);
  std::cout << lower << ' ' << upper << ' ' << info.visited << ' ' << static_cast<int>(info.status) << ' ' << info.spaceDepth << ' ' << info.timeDepth << ' ' << std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now()-start).count() << std::endl;return;
 }
 if(mode==3){
  std::cout<<std::hexfloat;for(double x:cp)std::cout<<x<<' ';std::cout<<std::defaultfloat<<std::endl;return;
 }
 if(mode==2){
  std::vector<Interval> lag(nControlJacobian(n,s,p,true)),b;
  auto start=std::chrono::steady_clock::now();
  lagrangeVectorT<n,s,p>(cp,lag);
  auto constantEnd=std::chrono::steady_clock::now();
  dynamic.bezier(lag,b);
  std::vector<uint> corners;cornerIndicesT<n,s,p>(corners);
  double score=std::numeric_limits<double>::max();
  for(uint index:corners){
   Interval midpoint(0.);for(uint j=0;j<=n;++j)midpoint+=b[index-n+j]*(double(binom(n,j))/double(1U<<n));
   double denominator=std::max(std::abs(b[index-n].middle()),1e-30);
   score=std::min({score,midpoint.middle()/denominator,b[index].middle()/denominator});
  }
  std::cout << lag[0].middle() << ' ' << score << ' ' << std::chrono::duration_cast<std::chrono::nanoseconds>(constantEnd-start).count() << ' ' << std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now()-constantEnd).count() << std::endl;return;
 }
 throw std::runtime_error("Unknown mode");
}
int main(){
 std::cout<<std::setprecision(17);
 int mode;uint n,s,p;double cutoff;
 while(true){
  const int previous=std::fegetround();std::fesetround(FE_TONEAREST);
  if(!(std::cin>>mode>>n>>s>>p>>cutoff)){std::fesetround(previous);break;}
  const uint width=2*n*nControlGeoMap(n,s,p);std::vector<double> cp(width);
  for(double& x:cp){if(!(std::cin>>x)||!std::isfinite(x))return 2;}
  std::fesetround(previous);
  #define HANDLE(N,S,P) if(n==N&&s==S&&p==P)process<N,S,P>(mode,cutoff,cp)
  HANDLE(2,2,1);else HANDLE(2,2,2);else HANDLE(2,2,3);else HANDLE(2,2,4);
  else HANDLE(2,1,1);else HANDLE(2,1,2);
  else HANDLE(3,3,1);else HANDLE(3,3,2);else HANDLE(3,3,3);
  else HANDLE(3,1,1);else HANDLE(3,2,1);else return 3;
  #undef HANDLE
 }
}
