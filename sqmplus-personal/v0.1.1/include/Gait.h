#pragma once
#include <cmath>
#include <stdint.h>
#include <algorithm>
#include "AdaptiveStepDetector.h"
namespace sqm {
struct Sample { uint32_t t; float ax,ay,az,gx,gy,gz; }; // ms, g, degrees/s
struct Result { float velocity=0,cadence=0,stepLength=0,cv=0,bob=0,lurch=0,totter=0,quality=0,qgv=0; unsigned steps=0,intervals=0,gaps=0,n=0; bool timingOK=false,qualityOK=false; };
inline float clamp01(float x){return std::max(0.f,std::min(1.f,x));}
// r9 adaptive resultant detector, candidate events only. Forward axis selected in setup.
inline Result analyze(const Sample* s,unsigned n,float distance,uint32_t duration,int forward,const Sample* warm=nullptr,unsigned nwarm=0){
 Result r; r.n=n; if(duration<1000||duration>120000||distance<=0)return r;
 r.velocity=distance*1000.f/duration; r.timingOK=true; if(n<100)return r;
 float g[3]={0,0,0}; unsigned init=std::min(n,25u); for(unsigned i=0;i<init;i++){g[0]+=s[i].ax/init;g[1]+=s[i].ay/init;g[2]+=s[i].az/init;}
 sqm_research::AdaptiveStepDetector detector(0,.06f,.6f,340u);
 // Replay actual pre-GO samples using unsigned modular timestamps (negative offsets).
 // Archive includes them, so the same detector can be replayed deterministically.
 for(unsigned i=0;warm&&i<nwarm;++i)detector.update(warm[i].t,warm[i].ax,warm[i].ay,warm[i].az);
 detector.start(0); uint32_t last=0; double sum=0,sq=0,b2=0,l2=0,t2=0; unsigned motion=0;
 for(unsigned i=0;i<n;i++){
  if(i&&(s[i].t==s[i-1].t||s[i].t-s[i-1].t>35))r.gaps++;
  float a[3]={s[i].ax,s[i].ay,s[i].az}; float mag=std::sqrt(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]);
  uint32_t t=s[i].t;
  const bool detected=detector.update(t,a[0],a[1],a[2]);
  if(!sqm_research::isValidAccelerationMagnitude(mag)||!std::isfinite(s[i].gx)||!std::isfinite(s[i].gy)||!std::isfinite(s[i].gz)){r.gaps++;continue;}
  if(detected&&t+200<duration){
   // r9 event timestamp is the causal peak-confirmation sample.
   if(last){float dt=(t-last)*.001f;sum+=dt;sq+=dt*dt;r.intervals++;}last=t;r.steps++;
  }
  for(int j=0;j<3;j++)g[j]+=.018f*(a[j]-g[j]);
  float gn=std::sqrt(g[0]*g[0]+g[1]*g[1]+g[2]*g[2]); if(gn<.3f)continue;
  float u[3]={g[0]/gn,g[1]/gn,g[2]/gn},f[3]={0,0,0};f[forward==1?1:0]=1;
  float dot=f[0]*u[0]+f[1]*u[1]+f[2]*u[2];for(int j=0;j<3;j++)f[j]-=dot*u[j];
  float fn=std::sqrt(f[0]*f[0]+f[1]*f[1]+f[2]*f[2]);if(fn<.25f)continue;for(int j=0;j<3;j++)f[j]/=fn;
  float lat[3]={u[1]*f[2]-u[2]*f[1],u[2]*f[0]-u[0]*f[2],u[0]*f[1]-u[1]*f[0]};
  if(t<500||t+200>=duration)continue;
  float b=0,l=0,h=0;for(int j=0;j<3;j++){float d=a[j]-g[j];b+=d*u[j];l+=d*f[j];h+=d*lat[j];}b2+=b*b;l2+=l*l;t2+=h*h;motion++;
 }
 if(r.steps){r.cadence=r.steps*60000.f/duration;r.stepLength=distance/r.steps;}
 if(r.intervals>1&&sum>0){double m=sum/r.intervals;r.cv=std::sqrt(std::max(0.0,sq/r.intervals-m*m))/m;}
 if(motion){r.bob=std::sqrt(b2/motion);r.lurch=std::sqrt(l2/motion);r.totter=std::sqrt(t2/motion);}
 // Heuristic: regularity plus lateral and AP dynamic acceleration relative to vertical motion.
 // Arbitrary development weights/scales; no age norms, no clinical claims, no score for insufficient data.
 r.qualityOK=r.intervals>=8&&motion>=100&&r.bob>=.025f&&r.gaps==0&&n>=duration/25&&s[0].t<=60&&duration-s[n-1].t<=100;
 if(r.qualityOK){float reg=clamp01(1-r.cv/.30f),lat=clamp01(1-r.totter/(2.f*r.bob)),ap=clamp01(1-r.lurch/(3.f*r.bob));r.quality=.5f*reg+.3f*lat+.2f*ap;r.qgv=r.velocity*r.quality;}
 return r;
}
}
