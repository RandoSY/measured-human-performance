#pragma once
#ifndef SQM_RESULTANT_STEP_DETECTOR_H
#define SQM_RESULTANT_STEP_DETECTOR_H
// Shared implementation for offline research and the explicit firmware upgrade.
//
// What we are testing:
// 1. Acceleration magnitude sqrt(ax^2+ay^2+az^2) does not change when a
//    stationary device is rotated mathematically. It avoids estimating a
//    gravity direction just to form a step signal. Actual hand rotation still
//    causes acceleration, so this is not a guarantee that a peak is a footfall.
// 2. A slow running baseline removes gravity/DC; a faster smoother suppresses
//    small spikes. Keep the SIGNED signal: clipping negative troughs would
//    discard useful information about when one motion cycle has ended.
// 3. Accept local maxima rather than the first sample crossing a threshold.
//    The decision is causal: the next sample confirms that a peak has passed.
// 4. A recent amplitude envelope makes the threshold follow signal strength.
//    An absolute floor still rejects small stationary sensor noise.
//
// The constants below are intentionally visible and benchmarked, not magic.
// They are designed for 50 Hz input. The replay converts SIMUL's 80 Hz data
// BEFORE calling this class, just as it does for the unchanged SQM+ baseline.
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace sqm_research {
// The acceleration magnitude can dip well below 0.25 g during hand motion.
// In a saved hallway trial, repeated 0.148–0.249 g troughs were followed by
// ordinary walking peaks. Treating each trough as a fault reset the filter
// and disabled counting for another 500 ms. Keep a guard for near-zero,
// non-finite and excessively large readings. This is a plausibility check.
inline bool isValidAccelerationMagnitude(float norm) {
  return std::isfinite(norm) && norm >= .10f && norm <= 4.f;
}

class AdaptiveStepDetector {
 public:
  // source=0: orientation-independent acceleration norm.
  // source=1: magnitude of acceleration minus estimated gravity vector,
  //           then a signed running-baseline subtraction (comparison only).
  AdaptiveStepDetector(int source, float floorG, float envelopeScale,
                       uint32_t refractoryMs)
      : source_(source), floor_(floorG), scale_(envelopeScale),
        refractory_(refractoryMs) {}

  // Firmware's existing threshold setting becomes the ABSOLUTE FLOOR of
  // the adaptive threshold. Keep its established 0.06..0.50 g UI range.
  void setFloorG(float g) {
    floor_ = !std::isfinite(g) ? .06f : std::max(.06f, std::min(.5f, g));
  }
  float floorG() const { return floor_; }
  // Inhibition gates event emission without resetting the filter or peak
  // state. This preserves parity with the benchmarked start behavior.
  void inhibitStepsUntil(uint32_t t) { inhibitUntil_=t; }

  void start(uint32_t t) {
    active_ = true;
    inhibitUntil_ = t + 500u;  // match firmware's button-artifact exclusion
    lastStep_ = 0;
    haveStep_ = false;
    armed_ = true;
    // Keep filters warm across activity boundaries. Resetting their gravity
    // estimate at GO would itself create a movement-shaped transient.
  }
  void stop() { active_ = false; }

  bool update(uint32_t t, float ax, float ay, float az) {
    // A local maximum needs adjacent samples. Never connect a rising edge
    // before missing data to a falling edge many seconds later. At 50 Hz,
    // >35 ms means continuity is uncertain. Re-seed from measured gravity
    // and allow 500 ms to settle; preserve the caller's accumulated count.
    if (haveSample_ && (t == lastSample_ || t-lastSample_ > 35u)) recover(t);
    lastSample_=t;haveSample_=true;
    const float norm = std::sqrt(ax*ax + ay*ay + az*az);
    if (!isValidAccelerationMagnitude(norm)) {recover(t);return false;}
    const float a[3] = {ax, ay, az};
    if (!initialized_) {
      for (int k=0; k<3; ++k) gravity_[k] = a[k];
      baseline_ = source_ == 0 ? norm : 0.f;
      initialized_ = true;
    }
    float dynamic2 = 0;
    for (int k=0; k<3; ++k) {
      gravity_[k] += .025f * (a[k] - gravity_[k]);
      const float d = a[k] - gravity_[k];
      dynamic2 += d*d;
    }
    const float input = source_ == 0 ? norm : std::sqrt(dynamic2);
    // At 50 Hz, alpha=.025 means a time constant near 0.79 s. This tracks
    // gravity/DC slowly enough to retain most walking-related variation.
    baseline_ += .025f * (input - baseline_);
    const float old = signal_;
    // Faster smoother: alpha=.35, time constant near 0.046 s. It reduces
    // small spikes without using future samples or adding a long delay.
    signal_ += .35f * (input - baseline_ - signal_);
    // Typical recent amplitude: alpha=.04, time constant near 0.49 s.
    // Threshold = max(absolute floor, scale * this amplitude estimate).
    envelope_ += .04f * (std::fabs(signal_) - envelope_);
    threshold_ = std::max(floor_, scale_ * envelope_);
    // Hysteresis: require a trough before counting a fresh peak. This avoids
    // counting ripples on a single broad pulse as separate footsteps.
    if (signal_ < .25f * threshold_) armed_ = true;
    const bool peak = old > previous_ && old >= signal_;
    previous_ = old;
    if (!active_ || static_cast<int32_t>(t - inhibitUntil_) < 0) return false;
    // At the selected 340 ms spacing, the maximum accepted rate is about
    // 176 events/min. This proposal targets walking, not running cadence.
    if (armed_ && peak && old >= threshold_ &&
        (!haveStep_ || t - lastStep_ >= refractory_)) {
      lastStep_ = t;
      haveStep_ = true;
      armed_ = false;
      return true;
    }
    return false;
  }
  float signal() const { return signal_; }
  float threshold() const { return threshold_; }

 private:
  void recover(uint32_t t) {
    initialized_=false;baseline_=signal_=previous_=envelope_=0;
    threshold_=floor_;armed_=false;haveStep_=false;inhibitUntil_=t+500u;
  }
  bool haveSample_=false;
  uint32_t lastSample_=0;
  int source_;
  float floor_, scale_;
  uint32_t refractory_;
  float gravity_[3]{}, baseline_=0, signal_=0, previous_=0, envelope_=0,
        threshold_=0;
  bool initialized_=false, active_=false, armed_=true, haveStep_=false;
  uint32_t inhibitUntil_=0, lastStep_=0;
};

// Shared arm-cycle DIAGNOSTIC, used by firmware and the Python viewer through
// the same native C++ replay. This never adds steps. A cycle requires rotation
// below -8 deg/s between +35 deg/s crossings on one stable dominant axis.
// Gaps, pauses and axis changes break a cycle; none may be bridged as motion.
// The axis follows past energy only, so offline plots do not use future data.
class ArmCycleDetector {
 public:
  void start(){count_=0;boundary();}
  void boundary(){armed_=false;havePeak_=false;period_=0;}
  bool update(uint32_t t,float x,float y,float z,bool active=true){
    const float g[3]={x,y,z};
    if(haveSample_ && (t==lastSample_ || t-lastSample_>35u)){
      boundary();for(int k=0;k<3;++k){smooth_[k]=0;energy_[k]=0;}
    }
    haveSample_=true;lastSample_=t;
    for(int k=0;k<3;++k)if(!std::isfinite(g[k])){boundary();return false;}
    for(int k=0;k<3;++k){smooth_[k]+=.2f*(g[k]-smooth_[k]);energy_[k]+=.015f*(smooth_[k]*smooth_[k]-energy_[k]);}
    const int prior=axis_;
    for(int k=0;k<3;++k)if(energy_[k]>energy_[axis_]*1.5f+25.f)axis_=k;
    if(axis_!=prior)boundary();
    if(!active){boundary();return false;}
    if(smooth_[axis_]<-8.f)armed_=true;
    if(!armed_ || smooth_[axis_]<=35.f)return false;
    armed_=false;
    const uint32_t duration=t-lastPeak_;
    const bool cycle=havePeak_ && duration>=650u && duration<=2200u;
    cycleStart_=lastPeak_;lastPeak_=t;havePeak_=true;
    if(cycle){period_=duration;++count_;}
    return cycle;
  }
  int axis()const{return axis_;}
  float signal()const{return smooth_[axis_];}
  uint32_t count()const{return count_;}
  uint32_t period()const{return period_;}
  uint32_t cycleStart()const{return cycleStart_;}
 private:
  float smooth_[3]{},energy_[3]{};
  int axis_=0;
  bool armed_=false,havePeak_=false,haveSample_=false;
  uint32_t count_=0,period_=0,lastPeak_=0,cycleStart_=0,lastSample_=0;
};
}  // namespace sqm_research
#endif  // SQM_RESULTANT_STEP_DETECTOR_H
