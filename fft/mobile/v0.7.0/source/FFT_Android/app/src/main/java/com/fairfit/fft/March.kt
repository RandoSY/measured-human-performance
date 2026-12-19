package com.fairfit.fft

enum class Phase { SETUP, ACTIVE, PAUSED, RECOVERY, DONE }

// All times are monotonic milliseconds. A delayed UI tick never replays missed prompts.
data class March(
    val demo: Boolean, val spm: Int = 60, val duration: Int = 30, val limit: Int = 0,
    val phase: Phase = Phase.SETUP, val activeMs: Long = 0, val last: Long = 0,
    val nextUs: Long = 0, val prompts: Int = 0, val baseline: Int = 0,
    val hr: Int? = null, val stamp: Long? = null, val peak: Int = 0,
    val end: Int? = null, val endedAt: Long = 0, val recovered: Int? = null,
    val reason: String = "", val plan: String = "", val load: Double = 0.0
) {
    val working get() = phase == Phase.ACTIVE || phase == Phase.PAUSED
    val inSession get() = working || phase == Phase.RECOVERY
    fun fresh(now: Long) = demo || (stamp != null && now-stamp in 0L..4999L)
    fun ready(now: Long) = demo || (fresh(now) && limit in 31..240 && (hr ?: 0) in 30 until limit)
    fun change(by: Int): March {
        if (phase != Phase.SETUP && !working) return this
        val pace = (spm+by).coerceIn(20,160)
        return if (pace == spm) this else copy(spm=pace,plan=if (working) "$plan · ${activeMs/1000}s HR ${hr ?: "—"} → $pace" else "")
    }
    fun start(now: Long): March {
        if (phase != Phase.SETUP || !ready(now)) return this
        val b = if (demo) 72 else hr ?: return this
        return copy(phase=Phase.ACTIVE,last=now,nextUs=now*1000,hr=b,baseline=b,peak=b,plan="0s $spm")
    }
    fun sample(value: Int, now: Long): March {
        if (demo || phase == Phase.DONE) return this
        if (inSession && stamp != null && now-stamp >= 8000) return abort("Signal lost")
        val m = copy(hr=value,stamp=now,peak=if (working) maxOf(peak,value) else peak)
        if (inSession && value >= limit) return m.abort("Heart rate reached limit")
        if (phase == Phase.RECOVERY && now-endedAt in 60000L..63000L)
            return m.copy(phase=Phase.DONE,recovered=value)
        return m
    }
    fun abort(why: String) = if (inSession) copy(phase=Phase.DONE,reason=why) else this
    fun recover(now: Long): March {
        if (!working) return this
        if (!fresh(now)) return abort("No fresh end reading")
        return copy(phase=Phase.RECOVERY,end=hr,endedAt=now)
    }
    fun pause(now: Long) = when (phase) {
        Phase.ACTIVE -> copy(phase=Phase.PAUSED,plan="$plan · ${activeMs/1000}s pause")
        Phase.PAUSED -> if (ready(now)) copy(phase=Phase.ACTIVE,last=now,nextUs=now*1000,plan="$plan · resume HR $hr") else this
        else -> this
    }
    fun tick(now: Long): March {
        if (!inSession) return this
        if (!demo && (stamp == null || now-stamp >= 8000)) return abort("Signal lost")
        if (phase == Phase.RECOVERY) {
            val t = now-endedAt
            if (!demo) return if (t>63000) abort("Recovery sample unavailable") else this
            val v = baseline+((end!!-baseline)*(60000-t.coerceAtMost(60000))/60000).toInt()
            return if (t>=60000) copy(hr=v,recovered=v,phase=Phase.DONE) else copy(hr=v)
        }
        if (phase != Phase.ACTIVE) return this
        val elapsed = (activeMs+now-last).coerceAtMost(duration*1000L)
        // Illustrative animation only. Never use synthetic values in Live.
        val x = load+(spm*0.4-load)*((elapsed-activeMs)/20000.0).coerceIn(0.0,1.0)
        val v = if (demo) baseline+x.toInt() else hr
        val m = copy(activeMs=elapsed,last=now,load=x,hr=v,peak=maxOf(peak,v ?: 0))
        if (elapsed >= duration*1000L) return m.recover(now)
        if (now*1000 < nextUs) return m
        val interval=60000000L/spm
        return m.copy(prompts=prompts+1,nextUs=if (now*1000-nextUs>interval/2) now*1000+interval else nextUs+interval)
    }
    fun observed(steps: Int?) = if (steps == null || steps<0 || activeMs<=0) null else steps*60000.0/activeMs
}
