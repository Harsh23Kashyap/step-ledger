// Portable directed arithmetic for the adapted serial validator.
// The original HOCGV API is retained; this scalar implementation is our adaptation.
class RobustInterval {
    fp_t lo, hi;
    static fp_t operation(fp_t a, fp_t b, char op, int mode) {
        const int previous = std::fegetround();
        if (std::fesetround(mode)) throw std::runtime_error("Rounding mode unavailable");
        volatile fp_t left=a, right=b, value=0;
        switch(op) {
            case '+': value=left+right; break;
            case '-': value=left-right; break;
            case '*': value=left*right; break;
            case '/': value=left/right; break;
        }
        const fp_t answer=value;
        if (std::fesetround(previous)) throw std::runtime_error("Rounding mode restore failed");
        return answer;
    }
    static fp_t down(fp_t a,fp_t b,char op){return operation(a,b,op,FE_DOWNWARD);}
    static fp_t up(fp_t a,fp_t b,char op){return operation(a,b,op,FE_UPWARD);}
public:
    static void init(){}
    RobustInterval():lo(0),hi(0){}
    RobustInterval(fp_t value):lo(value),hi(value){}
    RobustInterval(fp_t lower,fp_t upper):lo(lower),hi(upper){if(!(lo<=hi))throw std::runtime_error("Invalid interval");}
    RobustInterval(const RobustInterval&)=default;
    RobustInterval& operator=(const RobustInterval&)=default;
    RobustInterval(const Rational& r):RobustInterval(fromRational(r)){}
    RobustInterval fromRational(const Rational&);
    fp_t lower()const{return lo;}
    fp_t upper()const{return hi;}
    RobustInterval operator-()const{return {-hi,-lo};}
    RobustInterval operator+(const RobustInterval& r)const{return {down(lo,r.lo,'+'),up(hi,r.hi,'+')};}
    RobustInterval operator-(const RobustInterval& r)const{return {down(lo,r.hi,'-'),up(hi,r.lo,'-')};}
    RobustInterval operator*(const RobustInterval& r)const{
        return {std::min({down(lo,r.lo,'*'),down(lo,r.hi,'*'),down(hi,r.lo,'*'),down(hi,r.hi,'*')}),std::max({up(lo,r.lo,'*'),up(lo,r.hi,'*'),up(hi,r.lo,'*'),up(hi,r.hi,'*')})};
    }
    RobustInterval operator+(fp_t x)const{return *this+RobustInterval(x);}
    RobustInterval operator-(fp_t x)const{return *this-RobustInterval(x);}
    RobustInterval operator*(fp_t x)const{return *this*RobustInterval(x);}
    RobustInterval operator/(fp_t x)const{
        if(x==0)throw std::runtime_error("Division by zero");
        if(x>0)return {down(lo,x,'/'),up(hi,x,'/')};
        return {down(hi,x,'/'),up(lo,x,'/')};
    }
    friend RobustInterval operator+(fp_t x,const RobustInterval& r){return r+x;}
    friend RobustInterval operator-(fp_t x,const RobustInterval& r){return RobustInterval(x)-r;}
    friend RobustInterval operator*(fp_t x,const RobustInterval& r){return r*x;}
    RobustInterval& operator+=(const RobustInterval& r){return *this=*this+r;}
    RobustInterval& operator-=(const RobustInterval& r){return *this=*this-r;}
    RobustInterval& operator*=(const RobustInterval& r){return *this=*this*r;}
    RobustInterval& operator+=(fp_t x){return *this=*this+x;}
    RobustInterval& operator-=(fp_t x){return *this=*this-x;}
    RobustInterval& operator*=(fp_t x){return *this=*this*x;}
    RobustInterval& operator/=(fp_t x){return *this=*this/x;}
    RobustInterval abs()const{return lo>=0?*this:hi<=0?-*this:RobustInterval(0,std::max(-lo,hi));}
    RobustInterval sqr()const{
        const fp_t upper=std::max(up(lo,lo,'*'),up(hi,hi,'*'));
        return {lo<=0&&hi>=0?0:std::min(down(lo,lo,'*'),down(hi,hi,'*')),upper};
    }
    RobustInterval pow(unsigned int)const;
    bool contains(fp_t x)const{return lo<=x&&x<=hi;}
    bool contains(const RobustInterval& r)const{return lo<=r.lo&&r.hi<=hi;}
    bool operator<(fp_t x)const{return hi<x;} bool operator<=(fp_t x)const{return hi<=x;}
    bool operator>(fp_t x)const{return lo>x;} bool operator>=(fp_t x)const{return lo>=x;}
    bool operator==(fp_t x)const{return lo==x&&hi==x;} bool operator!=(fp_t x)const{return !contains(x);}
    bool operator<(const RobustInterval& r)const{return hi<r.lo;} bool operator<=(const RobustInterval& r)const{return hi<=r.lo;}
    bool operator>(const RobustInterval& r)const{return lo>r.hi;} bool operator>=(const RobustInterval& r)const{return lo>=r.hi;}
    bool operator==(const RobustInterval& r)const{return lo==hi&&lo==r.lo&&hi==r.hi;}
    bool operator!=(const RobustInterval& r)const{return *this<r||*this>r;}
    friend RobustInterval min(const RobustInterval& a,const RobustInterval& b){return {std::min(a.lo,b.lo),std::min(a.hi,b.hi)};}
    friend RobustInterval max(const RobustInterval& a,const RobustInterval& b){return {std::max(a.lo,b.lo),std::max(a.hi,b.hi)};}
    fp_t width()const{return hi-lo;} fp_t middle()const{return lo+(hi-lo)/2;}
    explicit operator fp_t()const{return middle();}
    explicit operator std::string()const;
    friend std::ostream& operator<<(std::ostream&,const RobustInterval&);
private:
    static const fp_t POSINF,NEGINF;
    static fp_t roundUp(fp_t x){return std::nextafter(x,POSINF);}
    static fp_t roundDn(fp_t x){return std::nextafter(x,NEGINF);}
};
