#include <numbers/Interval.hpp>
#include <cstdlib>
using namespace element_validity;
int main(){
 char op;double al,ah,bl,bh;std::string as,bs,cs,ds;
 std::cout<<std::setprecision(17);
 while(std::cin>>op>>as>>bs>>cs>>ds){
  al=std::strtod(as.c_str(),nullptr);ah=std::strtod(bs.c_str(),nullptr);bl=std::strtod(cs.c_str(),nullptr);bh=std::strtod(ds.c_str(),nullptr);
  Interval a(al,ah),b(bl,bh),r;
  if(op=='+')r=a+b;else if(op=='-')r=a-b;else if(op=='*')r=a*b;else if(op=='/')r=a/bl;else r=a.sqr();
  std::cout<<r.lower()<<' '<<r.upper()<<' '<<(std::fegetround()==FE_TONEAREST)<<std::endl;
 }
}
