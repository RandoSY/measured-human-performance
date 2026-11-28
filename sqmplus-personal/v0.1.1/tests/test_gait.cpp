#include "Gait.h"
#include <cassert>
#include <vector>
#include <iostream>
using namespace sqm;
int main(){std::vector<Sample> s;for(unsigned i=0;i<700;i++){float t=i*.02f,w=6.2831853f*1.7f*t;s.push_back({i*20,.04f*std::sin(w),.025f*std::sin(w*.5f),1+.16f*std::sin(w),0,0,0});}std::vector<Sample> warm;
for(int t=-2900;t<0;t+=20)warm.push_back({static_cast<uint32_t>(t),0,0,1,0,0,0});
auto r=analyze(s.data(),s.size(),11,14000,0,warm.data(),warm.size());
// Confirm integration uses precisely the upstream causal detector, not a parallel estimator.
sqm_research::AdaptiveStepDetector d(0,.06f,.6f,340u);
for(const auto& x:warm)d.update(x.t,x.ax,x.ay,x.az);
d.start(0);unsigned expected=0;for(const auto& x:s)if(d.update(x.t,x.ax,x.ay,x.az)&&x.t+200<14000)++expected;
assert(r.steps==expected);
// The magnitude detector is rotation-invariant for this synthetic stream.
auto rotated=s;auto wr=warm;for(auto& x:rotated)std::swap(x.ax,x.az);for(auto& x:wr)std::swap(x.ax,x.az);
assert(analyze(rotated.data(),rotated.size(),11,14000,1,wr.data(),wr.size()).steps==r.steps);
// A single missing 20ms sample produces a 40ms gap: reject quality.
auto dropped=s;dropped.erase(dropped.begin()+200);auto gap=analyze(dropped.data(),dropped.size(),11,14000,0,warm.data(),warm.size());assert(gap.gaps==1&&!gap.qualityOK);
std::cout<<r.velocity<<" "<<r.steps<<" "<<r.quality<<" "<<r.qgv<<"\n";assert(r.timingOK&&r.qualityOK&&r.steps>=20&&r.steps<=25);assert(std::abs(r.velocity-11.f/14)<.001);assert(r.qgv<=r.velocity&&r.qgv>=0);s[200].t+=100;assert(!analyze(s.data(),s.size(),11,14000,0).qualityOK);assert(!analyze(s.data(),20,11,14000,0).qualityOK);for(auto& x:s){x.ax=x.ay=0;x.az=1;}assert(!analyze(s.data(),s.size(),11,14000,0).qualityOK);assert(!analyze(s.data(),s.size(),11,0,0).timingOK);std::cout<<"PASS\n";}
