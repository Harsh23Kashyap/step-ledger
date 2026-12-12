#include <validity/ContinuousValidator.hpp>
int main() {
 element_validity::ContinuousValidator<2,2,2> checker;
 checker.setPrecisionTarget(0.01);
 checker.setMaxSubdiv(7);
 return 0;
}
