#!/usr/bin/env python3
"""
Huawei Fitness Analytics Engine
================================
Comprehensive health & fitness analytics computed from a Gadgetbridge SQLite
database containing Huawei wearable data.

Computes 10 sections of metrics:
  1. Cardiac Analysis          2. HRV & ANS
  3. Respiratory & SpO2        4. Stress Analysis
  5. Sleep Architecture        6. Workout & Strain
  7. Daily Activity            8. Body Composition
  9. Composite Intelligence   10. Chart Data Series

Usage:
    result = compute_all_metrics("/path/to/gadgetbridge.db")
"""

import sqlite3
import math
import statistics
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

# ─── Constants ──────────────────────────────────────────────────────────────────
NO_DATA = -1
MAX_HR_ASSUMED = 185          # Fallback max HR if user age unknown
DEFAULT_AGE = 25
ZONE_THRESHOLDS_PCT = [0.50, 0.60, 0.70, 0.80, 0.90, 1.00]
ZONE_TRIMP_WEIGHTS = [1.0, 1.5, 2.5, 4.0, 6.0, 10.0]
ZONE_COLORS = [
    "#B0BEC5",   # Zone 0 – Recovery (grey)
    "#42A5F5",   # Zone 1 – Fat Burn (blue)
    "#66BB6A",   # Zone 2 – Aerobic (green)
    "#FFA726",   # Zone 3 – Tempo (orange)
    "#EF5350",   # Zone 4 – Threshold (red)
    "#AB47BC",   # Zone 5 – VO2max (purple)
]
SLEEP_STAGE_NAMES = {1: "Light", 2: "Deep", 3: "REM", 4: "Awake"}
SLEEP_STAGE_COLORS = {
    "Light": "#64B5F6",
    "Deep": "#1565C0",
    "REM": "#AB47BC",
    "Awake": "#EF5350",
}


# ─── Database helpers ───────────────────────────────────────────────────────────

def _open_db(db_path: str) -> sqlite3.Connection:
    """Open database in read-only mode."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _query(conn: sqlite3.Connection, sql: str) -> List[sqlite3.Row]:
    return conn.execute(sql).fetchall()


def _ts_to_dt(ts_seconds: int) -> datetime:
    """Unix timestamp (seconds) → datetime (UTC)."""
    return datetime.fromtimestamp(ts_seconds, tz=timezone.utc)


def _ms_to_dt(ts_ms: int) -> datetime:
    """Unix timestamp (milliseconds) → datetime (UTC)."""
    return datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc)


def _fmt_time(dt: datetime) -> str:
    return dt.strftime("%H:%M")


def _safe_stdev(values: List[float]) -> float:
    if len(values) < 2:
        return 0.0
    return statistics.stdev(values)


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


# ─── Data loaders ───────────────────────────────────────────────────────────────

def _load_activity(conn) -> List[dict]:
    """Load HUAWEI_ACTIVITY_SAMPLE rows, filtering out -1 where appropriate."""
    rows = _query(conn, "SELECT * FROM HUAWEI_ACTIVITY_SAMPLE ORDER BY TIMESTAMP")
    out = []
    for r in rows:
        out.append({
            "ts": r["TIMESTAMP"],
            "dt": _ts_to_dt(r["TIMESTAMP"]),
            "hr": r["HEART_RATE"] if r["HEART_RATE"] != NO_DATA else None,
            "steps": r["STEPS"] if r["STEPS"] != NO_DATA else None,
            "calories": r["CALORIES"] if r["CALORIES"] != NO_DATA else None,
            "distance": r["DISTANCE"] if r["DISTANCE"] != NO_DATA else None,
            "spo2": r["SPO"] if r["SPO"] != NO_DATA else None,
            "rhr": r["RESTING_HEART_RATE"] if r["RESTING_HEART_RATE"] != NO_DATA else None,
            "intensity": r["RAW_INTENSITY"] if r["RAW_INTENSITY"] != NO_DATA else None,
        })
    return out


def _load_sleep_stages(conn) -> List[dict]:
    rows = _query(conn, "SELECT * FROM HUAWEI_SLEEP_STAGE_SAMPLE ORDER BY TIMESTAMP")
    out = []
    for r in rows:
        dt = _ms_to_dt(r["TIMESTAMP"])
        out.append({
            "ts_ms": r["TIMESTAMP"],
            "ts": r["TIMESTAMP"] / 1000.0,
            "dt": dt,
            "stage": r["STAGE"],
        })
    return out


def _load_sleep_stats(conn) -> Optional[dict]:
    rows = _query(conn, "SELECT * FROM HUAWEI_SLEEP_STATS_SAMPLE LIMIT 1")
    if not rows:
        return None
    r = rows[0]
    cols = r.keys()
    d = {}
    for c in cols:
        d[c] = r[c]
    return d


def _load_stress(conn) -> List[dict]:
    rows = _query(conn, "SELECT * FROM HUAWEI_STRESS_SAMPLE ORDER BY TIMESTAMP")
    out = []
    for r in rows:
        dt = _ms_to_dt(r["TIMESTAMP"])
        out.append({
            "ts_ms": r["TIMESTAMP"],
            "ts": r["TIMESTAMP"] / 1000.0,
            "dt": dt,
            "stress": r["STRESS"],
        })
    return out


def _load_workout_summary(conn) -> Optional[dict]:
    rows = _query(conn, "SELECT * FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE LIMIT 1")
    if not rows:
        return None
    r = rows[0]
    d = {}
    for c in r.keys():
        d[c] = r[c]
    return d


def _load_workout_data(conn) -> List[dict]:
    rows = _query(conn,
                  "SELECT * FROM HUAWEI_WORKOUT_DATA_SAMPLE ORDER BY TIMESTAMP")
    out = []
    for r in rows:
        hr = r["HEART_RATE"] if r["HEART_RATE"] != NO_DATA else None
        out.append({
            "ts": r["TIMESTAMP"],
            "dt": _ts_to_dt(r["TIMESTAMP"]),
            "hr": hr,
        })
    return out


def _load_user_attributes(conn) -> dict:
    rows = _query(conn, "SELECT * FROM USER_ATTRIBUTES LIMIT 1")
    if not rows:
        return {"height": 175, "weight": 70, "age": DEFAULT_AGE}
    r = rows[0]
    cols = r.keys()
    height = r["HEIGHT_CM"] if "HEIGHT_CM" in cols else 175
    weight = r["WEIGHT_KG"] if "WEIGHT_KG" in cols else 70
    # Try to get age from BIRTHDAY or similar
    age = DEFAULT_AGE
    if "BIRTHDAY" in cols and r["BIRTHDAY"]:
        try:
            bday = datetime.strptime(str(r["BIRTHDAY"]), "%Y-%m-%d")
            age = int((datetime.now() - bday).days / 365.25)
        except Exception:
            pass
    return {"height": height, "weight": weight, "age": age}


# ─── Subsample helper ──────────────────────────────────────────────────────────

def _subsample(lst: list, n: int) -> list:
    """Evenly subsample a list down to ~n items."""
    if len(lst) <= n:
        return lst
    step = len(lst) / n
    return [lst[int(i * step)] for i in range(n)]


# ─── HR zone helper ────────────────────────────────────────────────────────────

def _hr_zone(hr: int, max_hr: int) -> int:
    """Return zone 0-5 for a given HR value."""
    pct = hr / max_hr
    for z, thresh in enumerate(ZONE_THRESHOLDS_PCT):
        if pct < thresh:
            return z
    return 5


# ─── Section 1: Cardiac Analysis ───────────────────────────────────────────────

def _compute_cardiac(activity: List[dict], workout_data: List[dict],
                     workout_summary: Optional[dict],
                     max_hr: int) -> dict:
    out = {}

    # All valid HR readings from activity
    all_hr = [a["hr"] for a in activity if a["hr"] is not None and a["hr"] > 0]
    workout_hrs = [w["hr"] for w in workout_data if w["hr"] is not None and w["hr"] > 0]

    # Night HR (00:00 – 06:00) for RHR
    night_hr = [a["hr"] for a in activity
                if a["hr"] is not None and a["hr"] > 0
                and 0 <= a["dt"].hour < 6]
    if night_hr:
        # 10th percentile
        night_hr_sorted = sorted(night_hr)
        idx = max(0, int(len(night_hr_sorted) * 0.10) - 1)
        out["rhr"] = night_hr_sorted[idx]
    else:
        # Fallback: use lowest 10th percentile of all HR
        if all_hr:
            s = sorted(all_hr)
            out["rhr"] = s[max(0, int(len(s) * 0.10) - 1)]
        else:
            out["rhr"] = 60  # absolute fallback

    # Max HR observed (workout)
    if workout_hrs:
        out["max_hr_observed"] = max(workout_hrs)
    elif all_hr:
        out["max_hr_observed"] = max(all_hr)
    else:
        out["max_hr_observed"] = max_hr

    out["hr_reserve"] = out["max_hr_observed"] - out["rhr"]

    # Avg daily HR
    out["avg_daily_hr"] = round(statistics.mean(all_hr), 1) if all_hr else None

    # Circadian HR profile (hourly averages)
    hr_by_hour: Dict[int, List[int]] = {h: [] for h in range(24)}
    for a in activity:
        if a["hr"] is not None and a["hr"] > 0:
            hr_by_hour[a["dt"].hour].append(a["hr"])
    out["hr_circadian"] = {
        h: round(statistics.mean(vals), 1) if vals else None
        for h, vals in hr_by_hour.items()
    }

    # Cardiac zone time (minutes) — combine activity + workout data
    # Each activity sample ~= 1 minute, each workout sample ~= 5 seconds
    zone_seconds = {z: 0.0 for z in range(6)}
    for a in activity:
        if a["hr"] is not None and a["hr"] > 0:
            z = _hr_zone(a["hr"], max_hr)
            zone_seconds[z] += 60  # each activity sample ≈ 1 minute
    for w in workout_data:
        if w["hr"] is not None and w["hr"] > 0:
            z = _hr_zone(w["hr"], max_hr)
            zone_seconds[z] += 5  # each workout sample ≈ 5 seconds

    out["cardiac_zones_time"] = {
        f"zone_{z}": round(s / 60.0, 1) for z, s in zone_seconds.items()
    }

    # Ectopic beat estimate: minute-to-minute HR jumps > 15 bpm
    ectopic = 0
    for i in range(1, len(activity)):
        h1 = activity[i - 1]["hr"]
        h2 = activity[i]["hr"]
        if h1 is not None and h2 is not None and h1 > 0 and h2 > 0:
            if abs(h2 - h1) > 15:
                ectopic += 1
    out["ectopic_beat_estimate"] = ectopic

    # Bradycardia / tachycardia
    out["bradycardia_episodes"] = sum(1 for h in all_hr if h < 50)

    # Tachycardia: above 100 bpm OUTSIDE workout
    if workout_summary:
        ws = workout_summary.get("START_TIMESTAMP", 0)
        we = workout_summary.get("END_TIMESTAMP", 0)
    else:
        ws = we = 0
    tachy = 0
    for a in activity:
        if a["hr"] is not None and a["hr"] > 100:
            if not (ws <= a["ts"] <= we):
                tachy += 1
    out["tachycardia_episodes"] = tachy

    # HR Recovery 1 min post-workout
    out["hr_recovery_1min"] = None
    if workout_summary and workout_data:
        end_ts = workout_summary.get("END_TIMESTAMP", 0)
        # Find HR at workout end
        end_hrs = [w["hr"] for w in workout_data
                   if w["hr"] is not None and abs(w["ts"] - end_ts) <= 10]
        # Find HR ~60s after workout end from activity samples
        post_hrs = [a["hr"] for a in activity
                    if a["hr"] is not None and a["hr"] > 0
                    and 30 <= (a["ts"] - end_ts) <= 90]
        if end_hrs and post_hrs:
            out["hr_recovery_1min"] = end_hrs[-1] - post_hrs[0]
        elif end_hrs:
            # Try from workout data itself (may extend past end)
            post_w = [w["hr"] for w in workout_data
                      if w["hr"] is not None and 50 <= (w["ts"] - end_ts) <= 70]
            if post_w:
                out["hr_recovery_1min"] = end_hrs[-1] - post_w[0]

    # Cardiac drift
    out["cardiac_drift"] = None
    if workout_hrs and len(workout_hrs) >= 9:
        third = len(workout_hrs) // 3
        first_third_avg = statistics.mean(workout_hrs[:third])
        last_third_avg = statistics.mean(workout_hrs[-third:])
        drift_pct = (last_third_avg - first_third_avg) / first_third_avg * 100
        out["cardiac_drift"] = drift_pct > 5.0

    # Cardiac efficiency index
    out["cardiac_efficiency_index"] = None
    if workout_summary and workout_hrs:
        cal = workout_summary.get("CALORIES", 0)
        if cal and cal != NO_DATA:
            avg_elevation = statistics.mean(workout_hrs) - out["rhr"]
            if avg_elevation > 0:
                out["cardiac_efficiency_index"] = round(cal / avg_elevation, 2)

    return out


# ─── Section 2: HRV & ANS ──────────────────────────────────────────────────────

def _compute_hrv_ans(sleep_stats: Optional[dict], rhr: int,
                     sleep_performance: float) -> dict:
    out = {}
    hrv_rmssd = 77.0  # default
    if sleep_stats:
        v = sleep_stats.get("AVG_HRV", NO_DATA)
        if v is not None and v != NO_DATA:
            hrv_rmssd = float(v)

    out["hrv_rmssd"] = hrv_rmssd
    out["hrv_ln_rmssd"] = round(math.log(hrv_rmssd), 2) if hrv_rmssd > 0 else 0

    # HRV status vs population reference for athletic male (60-80 ms)
    if hrv_rmssd >= 80:
        out["hrv_status"] = "Above Baseline (Excellent)"
    elif hrv_rmssd >= 60:
        out["hrv_status"] = "Within Baseline (Normal)"
    elif hrv_rmssd >= 40:
        out["hrv_status"] = "Below Baseline (Low)"
    else:
        out["hrv_status"] = "Significantly Below Baseline (Very Low)"

    # ANS balance
    # High HRV + low RHR → parasympathetic dominant
    if hrv_rmssd >= 70 and rhr <= 55:
        out["ans_balance"] = "Parasympathetic Dominant"
    elif hrv_rmssd < 50 or rhr >= 75:
        out["ans_balance"] = "Sympathetic Dominant"
    else:
        out["ans_balance"] = "Balanced"

    # Sympathovagal index: higher = more parasympathetic
    # Normalize: HRV contribution + inverse RHR contribution
    hrv_norm = _clamp(hrv_rmssd / 100.0, 0, 2)        # 0-2 range
    rhr_norm = _clamp((80 - rhr) / 30.0, -0.5, 1.5)   # lower RHR = higher score
    out["sympathovagal_index"] = round(hrv_norm * 0.6 + rhr_norm * 0.4 + 1.0, 2)

    # Recovery score: 0-100 from weighted z-scores
    # HRV z-score (mean=60, sd=15 for population)
    hrv_z = (hrv_rmssd - 60) / 15.0
    # RHR z-score (mean=65, sd=10 — lower is better, so invert)
    rhr_z = (65 - rhr) / 10.0
    # Sleep performance z-score (mean=75, sd=15)
    sleep_z = (sleep_performance - 75) / 15.0

    raw_score = hrv_z * 0.50 + rhr_z * 0.30 + sleep_z * 0.20
    # Map z-score (-3..+3) to 0-100
    recovery = _clamp(50 + raw_score * 16.67, 0, 100)
    out["recovery_score"] = round(recovery, 1)

    return out


# ─── Section 3: Respiratory & SpO2 ─────────────────────────────────────────────

def _compute_respiratory(activity: List[dict],
                         sleep_stats: Optional[dict]) -> dict:
    out = {}

    # Breath rate from sleep stats
    br = 14.0
    if sleep_stats:
        v = sleep_stats.get("AVG_BREATH_RATE", NO_DATA)
        if v is not None and v != NO_DATA:
            br = float(v)
    out["avg_breath_rate"] = br
    if br < 12:
        out["breath_rate_status"] = "Low"
    elif br <= 20:
        out["breath_rate_status"] = "Normal"
    else:
        out["breath_rate_status"] = "High"

    # SpO2 from activity samples
    spo2_vals = [(a["dt"], a["spo2"]) for a in activity
                 if a["spo2"] is not None and a["spo2"] > 0]
    spo2_numbers = [v for _, v in spo2_vals]

    if spo2_numbers:
        out["spo2_avg"] = round(statistics.mean(spo2_numbers), 1)
        out["spo2_min"] = min(spo2_numbers)
        out["spo2_max"] = max(spo2_numbers)
        out["spo2_std"] = round(_safe_stdev(spo2_numbers), 2)
        out["desaturation_events"] = sum(1 for v in spo2_numbers if v < 95)

        # Recording span in hours
        if len(spo2_vals) >= 2:
            span_h = (spo2_vals[-1][0] - spo2_vals[0][0]).total_seconds() / 3600.0
        else:
            span_h = 1.0
        span_h = max(span_h, 0.1)
        out["desaturation_index"] = round(out["desaturation_events"] / span_h, 2)

        # Timeline subsampled
        sub = _subsample(spo2_vals, 50)
        out["spo2_timeline"] = [
            {"t": _fmt_time(dt), "v": v} for dt, v in sub
        ]

        di = out["desaturation_index"]
        if di < 5:
            out["hypoxia_risk"] = "None"
        elif di < 15:
            out["hypoxia_risk"] = "Mild"
        else:
            out["hypoxia_risk"] = "Moderate"
    else:
        out["spo2_avg"] = None
        out["spo2_min"] = None
        out["spo2_max"] = None
        out["spo2_std"] = None
        out["desaturation_events"] = 0
        out["desaturation_index"] = 0.0
        out["spo2_timeline"] = []
        out["hypoxia_risk"] = "None"

    return out


# ─── Section 4: Stress Analysis ────────────────────────────────────────────────

def _compute_stress(stress_data: List[dict]) -> dict:
    out = {}
    if not stress_data:
        out.update({
            "avg_stress": None, "max_stress": None, "min_stress": None,
            "stress_variability": None, "time_low_stress": 0,
            "time_med_stress": 0, "time_high_stress": 0,
            "stress_resilience_score": 50, "recovery_to_stress_ratio": None,
            "stress_timeline_whoop": [], "current_stress_whoop": None,
            "stress_zone_label": "MEDIUM",
        })
        return out

    vals = [s["stress"] for s in stress_data]
    out["avg_stress"] = round(statistics.mean(vals), 1)
    out["max_stress"] = max(vals)
    out["min_stress"] = min(vals)
    out["stress_variability"] = round(_safe_stdev(vals), 1)

    # Estimate time in each band
    # Stress samples are spaced irregularly; estimate minutes per reading
    # Average interval between readings
    if len(stress_data) >= 2:
        total_span_min = (stress_data[-1]["ts"] - stress_data[0]["ts"]) / 60.0
        interval_min = total_span_min / (len(stress_data) - 1)
    else:
        interval_min = 5.0  # guess 5 min

    low = sum(interval_min for v in vals if v < 30)
    med = sum(interval_min for v in vals if 30 <= v <= 60)
    high = sum(interval_min for v in vals if v > 60)
    out["time_low_stress"] = round(low, 1)
    out["time_med_stress"] = round(med, 1)
    out["time_high_stress"] = round(high, 1)

    total_stress_time = low + med + high
    if total_stress_time > 0:
        out["stress_resilience_score"] = round(
            _clamp(low / total_stress_time * 100, 0, 100), 1)
    else:
        out["stress_resilience_score"] = 50

    out["recovery_to_stress_ratio"] = (
        round(low / high, 2) if high > 0 else float("inf") if low > 0 else 1.0
    )

    # Whoop-style stress timeline (0-3 scale)
    out["stress_timeline_whoop"] = [
        {"t": _fmt_time(s["dt"]), "v": round(s["stress"] / 33.3, 2)}
        for s in stress_data
    ]

    latest = vals[-1]
    out["current_stress_whoop"] = round(latest / 33.3, 2)

    if latest < 30:
        out["stress_zone_label"] = "LOW"
    elif latest <= 60:
        out["stress_zone_label"] = "MEDIUM"
    else:
        out["stress_zone_label"] = "HIGH"

    return out


# ─── Section 5: Sleep Architecture ─────────────────────────────────────────────

def _compute_sleep(sleep_stages: List[dict], sleep_stats: Optional[dict],
                   day_strain: float) -> dict:
    out = {}

    # From stats
    if sleep_stats:
        out["sleep_score"] = sleep_stats.get("SLEEP_SCORE", None)
        bt_ms = sleep_stats.get("BED_TIME", None)
        rt_ms = sleep_stats.get("RISING_TIME", None)
        if bt_ms and bt_ms != NO_DATA:
            out["bed_time"] = _fmt_time(_ms_to_dt(bt_ms))
            bed_dt = _ms_to_dt(bt_ms)
        else:
            out["bed_time"] = None
            bed_dt = None
        if rt_ms and rt_ms != NO_DATA:
            out["rise_time"] = _fmt_time(_ms_to_dt(rt_ms))
            rise_dt = _ms_to_dt(rt_ms)
        else:
            out["rise_time"] = None
            rise_dt = None

        eff = sleep_stats.get("SLEEP_EFFICIENCY", None)
        out["sleep_efficiency"] = eff if eff != NO_DATA else None

        lat = sleep_stats.get("SLEEP_LATENCY", None)
        out["sleep_latency"] = lat if lat != NO_DATA else None
    else:
        out["sleep_score"] = None
        out["bed_time"] = None
        out["rise_time"] = None
        out["sleep_efficiency"] = None
        out["sleep_latency"] = None
        bed_dt = None
        rise_dt = None

    # Stage durations from stage samples
    stage_minutes = {1: 0, 2: 0, 3: 0, 4: 0}
    if sleep_stages and len(sleep_stages) >= 2:
        for i in range(len(sleep_stages) - 1):
            cur = sleep_stages[i]
            nxt = sleep_stages[i + 1]
            dur_min = (nxt["ts"] - cur["ts"]) / 60.0
            # Sanity check: cap at 120 min per segment
            dur_min = min(dur_min, 120.0)
            if cur["stage"] in stage_minutes:
                stage_minutes[cur["stage"]] += dur_min
        # Last segment: assume same duration as previous segment average
        if len(sleep_stages) >= 2:
            avg_seg = sum(stage_minutes.values()) / max(len(sleep_stages) - 1, 1)
            last_stage = sleep_stages[-1]["stage"]
            if last_stage in stage_minutes:
                stage_minutes[last_stage] += min(avg_seg, 5.0)

    out["light_min"] = round(stage_minutes.get(1, 0), 1)
    out["deep_min"] = round(stage_minutes.get(2, 0), 1)
    out["rem_min"] = round(stage_minutes.get(3, 0), 1)
    out["awake_min"] = round(stage_minutes.get(4, 0), 1)

    total_sleep = out["light_min"] + out["deep_min"] + out["rem_min"]
    total_in_bed = total_sleep + out["awake_min"]
    out["total_sleep_min"] = round(total_sleep, 1)

    out["restorative_sleep_min"] = round(out["deep_min"] + out["rem_min"], 1)
    out["restorative_sleep_pct"] = (
        round(out["restorative_sleep_min"] / total_sleep * 100, 1)
        if total_sleep > 0 else 0
    )

    # Sleep cycles: count transitions through light → deep that constitute cycles
    # Heuristic: count sequences where stage goes to 2 (deep) after being 1 (light)
    cycles = 0
    if sleep_stages:
        in_deep = False
        for s in sleep_stages:
            if s["stage"] == 2 and not in_deep:
                cycles += 1
                in_deep = True
            elif s["stage"] != 2:
                in_deep = False
    out["sleep_cycles_count"] = max(cycles, 1)
    out["avg_cycle_duration_min"] = (
        round(total_in_bed / out["sleep_cycles_count"], 1)
        if out["sleep_cycles_count"] > 0 else None
    )

    # Growth hormone window: deep sleep in first 3h after bed_time
    gh_min = 0.0
    if bed_dt and len(sleep_stages) >= 2:
        cutoff_ts = bed_dt.timestamp() + 3 * 3600  # 3 hours after bed
        for i in range(len(sleep_stages) - 1):
            cur = sleep_stages[i]
            nxt = sleep_stages[i + 1]
            if cur["stage"] == 2 and cur["ts"] < cutoff_ts:
                seg_end = min(nxt["ts"], cutoff_ts)
                dur = (seg_end - cur["ts"]) / 60.0
                gh_min += max(0, min(dur, 120))
    out["growth_hormone_window_min"] = round(gh_min, 1)

    # Sleep fragmentation index: awakenings per hour
    total_hours = total_in_bed / 60.0 if total_in_bed > 0 else 1
    out["sleep_fragmentation_index"] = round(out["awake_min"] / total_hours, 2)

    # Circadian alignment: 22:00 – 00:00 optimal
    if bed_dt:
        bed_hour = bed_dt.hour + bed_dt.minute / 60.0
        # Optimal center = 23:00. Score decreases the further away.
        if bed_hour < 12:
            bed_hour += 24  # handle after-midnight
        optimal_center = 23.0
        deviation = abs(bed_hour - optimal_center)
        alignment = _clamp(100 - deviation * 25, 0, 100)
        out["circadian_alignment_score"] = round(alignment, 1)
    else:
        out["circadian_alignment_score"] = None

    # Sleep regularity: needs multi-day data
    out["sleep_regularity_index"] = None  # Requires multiple nights of data

    # Sleep need
    baseline_need = 460  # minutes
    strain_debt = day_strain * 2.2
    prior_debt = 18
    out["sleep_need_total_min"] = round(baseline_need + strain_debt + prior_debt, 1)

    # Sleep performance
    if out["sleep_need_total_min"] > 0:
        out["sleep_performance_pct"] = round(
            total_sleep / out["sleep_need_total_min"] * 100, 1)
    else:
        out["sleep_performance_pct"] = None

    # Sleep debt
    debt = out["sleep_need_total_min"] - total_sleep
    out["sleep_debt_min"] = round(debt, 1) if debt > 0 else 0

    # Hypnogram data
    sub_stages = _subsample(sleep_stages, 120)
    out["hypnogram"] = [
        {
            "t": _fmt_time(s["dt"]),
            "lvl": s["stage"],
            "name": SLEEP_STAGE_NAMES.get(s["stage"], "Unknown"),
        }
        for s in sub_stages
    ]

    return out


# ─── Section 6: Workout & Strain ───────────────────────────────────────────────

def _compute_workout(workout_summary: Optional[dict],
                     workout_data: List[dict],
                     rhr: int, max_hr: int,
                     recovery_score: float) -> dict:
    out = {}
    if not workout_summary:
        out.update({
            "workout_start": None, "workout_end": None,
            "workout_duration_min": 0, "workout_calories": 0,
            "workout_avg_hr": None, "workout_max_hr": None,
            "workout_min_hr": None, "workout_hr_curve": [],
            "strain_cardio": 0, "strain_muscular": 0,
            "strain_combined": 0,
            "strain_target_range": "N/A",
            "training_impulse_trimp": 0, "epoc_estimate_ml": 0,
            "met_hours": 0, "workout_hr_zones_min": {},
        })
        return out

    ws_ts = workout_summary.get("START_TIMESTAMP", 0)
    we_ts = workout_summary.get("END_TIMESTAMP", 0)
    out["workout_start"] = _fmt_time(_ts_to_dt(ws_ts))
    out["workout_end"] = _fmt_time(_ts_to_dt(we_ts))

    dur_s = workout_summary.get("DURATION", we_ts - ws_ts)
    if dur_s == NO_DATA:
        dur_s = we_ts - ws_ts
    out["workout_duration_min"] = round(dur_s / 60.0, 1)

    cal = workout_summary.get("CALORIES", 0)
    out["workout_calories"] = cal if cal != NO_DATA else 0

    w_hrs = [w["hr"] for w in workout_data if w["hr"] is not None and w["hr"] > 0]
    if w_hrs:
        out["workout_avg_hr"] = round(statistics.mean(w_hrs), 1)
        out["workout_max_hr"] = max(w_hrs)
        out["workout_min_hr"] = min(w_hrs)
    else:
        out["workout_avg_hr"] = None
        out["workout_max_hr"] = None
        out["workout_min_hr"] = None

    # HR curve subsampled
    sub = _subsample(workout_data, 100)
    out["workout_hr_curve"] = [
        {"t": _fmt_time(w["dt"]), "hr": w["hr"]}
        for w in sub if w["hr"] is not None
    ]

    # ── TRIMP & Strain ──
    # Zone minutes during workout
    zone_seconds = {z: 0.0 for z in range(6)}
    for w in workout_data:
        if w["hr"] is not None and w["hr"] > 0:
            z = _hr_zone(w["hr"], max_hr)
            zone_seconds[z] += 5  # ~5 second intervals

    zone_min = {z: s / 60.0 for z, s in zone_seconds.items()}
    out["workout_hr_zones_min"] = {
        f"zone_{z}": round(m, 1) for z, m in zone_min.items()
    }

    # Banister TRIMP
    trimp = sum(zone_min[z] * ZONE_TRIMP_WEIGHTS[z] for z in range(6))
    out["training_impulse_trimp"] = round(trimp, 1)

    # Cardio strain: log-scale 0-21
    # Map TRIMP to 0-21. Typical high TRIMP ~500 for elite.
    if trimp > 0:
        strain_cardio = min(21.0, math.log(trimp + 1) / math.log(500) * 21.0)
    else:
        strain_cardio = 0
    out["strain_cardio"] = round(strain_cardio, 1)

    # Muscular strain: HR variability during workout as proxy (set/rest pattern)
    if len(w_hrs) > 10:
        # Compute rolling stdev in windows of 12 samples (~1 min)
        window = 12
        local_stdevs = []
        for i in range(0, len(w_hrs) - window, window):
            chunk = w_hrs[i:i + window]
            if len(chunk) >= 2:
                local_stdevs.append(statistics.stdev(chunk))
        if local_stdevs:
            avg_var = statistics.mean(local_stdevs)
            # High variability (>8 bpm stdev) suggests interval/set-based work
            strain_muscular = min(10.0, avg_var / 8.0 * 6.0)
        else:
            strain_muscular = 3.0
    else:
        strain_muscular = 3.0
    out["strain_muscular"] = round(strain_muscular, 1)

    out["strain_combined"] = round(
        min(21.0, math.sqrt(strain_cardio ** 2 + (strain_muscular * 1.3) ** 2)),
        1,
    )

    # Strain target based on recovery
    if recovery_score >= 80:
        out["strain_target_range"] = "14.0 – 21.0 (Peak)"
    elif recovery_score >= 60:
        out["strain_target_range"] = "10.0 – 14.0 (Optimal)"
    elif recovery_score >= 40:
        out["strain_target_range"] = "6.0 – 10.0 (Moderate)"
    else:
        out["strain_target_range"] = "0.0 – 6.0 (Recovery)"

    # EPOC estimate
    if w_hrs and dur_s > 0:
        avg_hr_elev = max(0, statistics.mean(w_hrs) - rhr)
        out["epoc_estimate_ml"] = round(dur_s / 60.0 * avg_hr_elev * 0.2, 1)
    else:
        out["epoc_estimate_ml"] = 0

    # MET hours
    # Approximate MET from avg HR: MET ≈ 6 * (avgHR / maxHR)
    if w_hrs and dur_s > 0:
        avg_pct = statistics.mean(w_hrs) / max_hr
        met = 6.0 * avg_pct / 0.5   # scale: at 50% → MET~6
        met = max(1.0, min(met, 20.0))
        hours = dur_s / 3600.0
        out["met_hours"] = round(met * hours, 2)
    else:
        out["met_hours"] = 0

    return out


# ─── Section 7: Daily Activity & Metabolism ─────────────────────────────────────

def _compute_activity(activity: List[dict], user: dict) -> dict:
    out = {}

    steps_vals = [a["steps"] for a in activity if a["steps"] is not None and a["steps"] >= 0]
    dist_vals = [a["distance"] for a in activity if a["distance"] is not None and a["distance"] >= 0]
    cal_vals = [a["calories"] for a in activity if a["calories"] is not None and a["calories"] >= 0]

    out["total_steps"] = sum(steps_vals) if steps_vals else 0
    out["total_distance_m"] = sum(dist_vals) if dist_vals else 0
    out["total_active_calories"] = sum(cal_vals) if cal_vals else 0

    # BMR: Mifflin-St Jeor (male)
    w = user["weight"]
    h = user["height"]
    age = user["age"]
    bmr = 10 * w + 6.25 * h - 5 * age + 5
    out["bmr_estimate"] = round(bmr, 1)

    # NEAT
    out["neat_estimate_kcal"] = round(out["total_steps"] * 0.04, 1)

    # TDEE
    out["tdee_estimate"] = round(bmr + out["total_active_calories"] + out["neat_estimate_kcal"], 1)

    # Activity minutes: steps > 0 or intensity > 1
    active_min = sum(
        1 for a in activity
        if (a["steps"] is not None and a["steps"] > 0)
        or (a["intensity"] is not None and a["intensity"] > 1)
    )
    out["activity_minutes"] = active_min

    # Waking hours estimate: ~16h = 960 min
    waking_min = 960
    out["sedentary_minutes"] = max(0, waking_min - active_min)

    if out["sedentary_minutes"] > 0:
        out["active_to_sedentary_ratio"] = round(
            active_min / out["sedentary_minutes"], 3)
    else:
        out["active_to_sedentary_ratio"] = float("inf")

    waking_hours = 16.0
    out["steps_per_hour"] = round(out["total_steps"] / waking_hours, 1)

    # Movement consistency: coefficient of variation of hourly steps
    steps_by_hour: Dict[int, int] = {h: 0 for h in range(7, 23)}  # 7 AM – 11 PM
    for a in activity:
        hr_of_day = a["dt"].hour
        if 7 <= hr_of_day < 23 and a["steps"] is not None and a["steps"] > 0:
            steps_by_hour[hr_of_day] += a["steps"]

    hourly_vals = list(steps_by_hour.values())
    if hourly_vals and statistics.mean(hourly_vals) > 0:
        cv = _safe_stdev(hourly_vals) / statistics.mean(hourly_vals)
        # Lower CV = more consistent = higher score
        # CV of 0 → 100, CV of 2+ → 0
        consistency = _clamp(100 * (1 - cv / 2.0), 0, 100)
    else:
        consistency = 0
    out["movement_consistency_score"] = round(consistency, 1)

    return out


# ─── Section 8: Body Composition & Fitness ──────────────────────────────────────

def _compute_fitness(rhr: int, max_hr_observed: int, user: dict,
                     recovery_score: float, sleep_perf: float,
                     avg_stress: float) -> dict:
    out = {}
    age = user["age"]

    # VO2max: 15.3 * (max_hr / rhr)
    if rhr > 0:
        vo2max = 15.3 * (max_hr_observed / rhr)
    else:
        vo2max = 40.0
    out["vo2max_estimate"] = round(vo2max, 1)

    # Category for ~25-year-old male
    if vo2max >= 55:
        out["vo2max_category"] = "Superior"
    elif vo2max >= 48:
        out["vo2max_category"] = "Excellent"
    elif vo2max >= 42:
        out["vo2max_category"] = "Good"
    elif vo2max >= 36:
        out["vo2max_category"] = "Fair"
    else:
        out["vo2max_category"] = "Poor"

    # Fitness age
    # Superior VO2max for 20-yr-old male ≈ 55+
    # Approximate: fitness_age = 80 - vo2max * 0.8
    fitness_age = max(18, min(80, round(80 - vo2max * 0.8)))
    out["fitness_age_estimate"] = fitness_age

    # Body battery
    stress_inv = 100 - (avg_stress if avg_stress else 50)
    bb = recovery_score * 0.4 + sleep_perf * 0.3 + stress_inv * 0.3
    out["body_battery_estimate"] = round(_clamp(bb, 0, 100), 1)

    # Theoretical max HR
    out["max_hr_theoretical"] = 220 - age

    # Training zones
    mx = out["max_hr_theoretical"]
    out["hr_training_zones"] = {
        "zone_1_warmup": f"{round(mx * 0.50)}-{round(mx * 0.60)} bpm",
        "zone_2_fat_burn": f"{round(mx * 0.60)}-{round(mx * 0.70)} bpm",
        "zone_3_aerobic": f"{round(mx * 0.70)}-{round(mx * 0.80)} bpm",
        "zone_4_threshold": f"{round(mx * 0.80)}-{round(mx * 0.90)} bpm",
        "zone_5_vo2max": f"{round(mx * 0.90)}-{mx} bpm",
    }

    # Cardiac output index
    # SV proxy = vo2max / rhr * 5
    if rhr > 0:
        sv_proxy = vo2max / rhr * 5
        out["cardiac_output_index"] = round(rhr * sv_proxy / 100, 2)
    else:
        out["cardiac_output_index"] = None

    return out


# ─── Section 9: Composite Intelligence ─────────────────────────────────────────

def _compute_composites(recovery_score: float, sleep_perf: float,
                        stress_resilience: float, rhr: int,
                        hrv_rmssd: float, breath_rate: float,
                        deep_min: float, avg_stress: float,
                        vo2max: float, sleep_score,
                        user: dict, workout_summary: Optional[dict]) -> dict:
    out = {}
    age = user["age"]

    # Readiness: recovery 40%, sleep_perf 25%, stress_resilience 20%, rhr_status 15%
    # RHR status: lower is better, 50 bpm → 100, 80 bpm → 0
    rhr_status = _clamp((80 - rhr) / 30.0 * 100, 0, 100)
    readiness = (recovery_score * 0.40 + sleep_perf * 0.25 +
                 stress_resilience * 0.20 + rhr_status * 0.15)
    out["readiness_score"] = round(_clamp(readiness, 0, 100), 1)

    # Overtraining risk
    rhr_elevated = rhr > 70
    hrv_depressed = hrv_rmssd < 50
    sleep_poor = (sleep_score is not None and sleep_score < 60) or sleep_perf < 60
    risk_factors = sum([rhr_elevated, hrv_depressed, sleep_poor])
    if risk_factors >= 2:
        out["overtraining_risk"] = "High"
    elif risk_factors == 1:
        out["overtraining_risk"] = "Moderate"
    else:
        out["overtraining_risk"] = "Low"

    # Immune function
    breath_abnormal = breath_rate < 12 or breath_rate > 20
    hrv_low = hrv_rmssd < 40
    if hrv_low and breath_abnormal:
        out["immune_function_indicator"] = "Weakened"
    elif hrv_low or breath_abnormal:
        out["immune_function_indicator"] = "Normal"
    else:
        out["immune_function_indicator"] = "Strong"

    # Hydration
    if rhr > 75 and hrv_rmssd < 50:
        out["hydration_indicator"] = "Poor"
    elif rhr > 68 or hrv_rmssd < 55:
        out["hydration_indicator"] = "Fair"
    else:
        out["hydration_indicator"] = "Good"

    # MPS window: 24-48h post workout
    if workout_summary:
        end_ts = workout_summary.get("END_TIMESTAMP", 0)
        now = datetime.now(tz=timezone.utc).timestamp()
        hours_since = (now - end_ts) / 3600.0
        mps_remaining = max(0, 48.0 - hours_since)
        out["muscle_protein_synthesis_window"] = round(mps_remaining, 1)
    else:
        out["muscle_protein_synthesis_window"] = None

    # Anabolic hormone status
    # Deep sleep > 60 min + low stress = optimal
    if deep_min >= 60 and avg_stress < 40:
        out["anabolic_hormone_status"] = "Optimal"
    else:
        out["anabolic_hormone_status"] = "Suboptimal"

    # Biological age
    # Start with calendar age, adjust by:
    #   VO2max contribution: each point above 45 → -0.5 year
    #   RHR contribution: each bpm below 60 → -0.3 year
    #   HRV contribution: each ms above 60 → -0.2 year
    #   Sleep quality: high score → -1 year
    bio_age = float(age)
    bio_age -= (vo2max - 45) * 0.5
    bio_age -= (60 - rhr) * 0.3
    bio_age -= (hrv_rmssd - 60) * 0.2
    if sleep_score and sleep_score > 80:
        bio_age -= 1.0
    bio_age = max(16, bio_age)
    out["biological_age_estimate"] = round(bio_age, 1)

    # Pace of aging
    if age > 0:
        out["pace_of_aging"] = round(bio_age / age, 2)
    else:
        out["pace_of_aging"] = 1.0

    return out


# ─── Section 10: Chart Data ────────────────────────────────────────────────────

def _build_charts(activity: List[dict], workout_data: List[dict],
                  sleep_stages: List[dict], spo2_timeline: list,
                  stress_whoop: list, cardiac_zones: dict,
                  sleep_section: dict) -> dict:
    out = {}

    # chart_24h_hr
    hr_points = [(a["dt"], a["hr"]) for a in activity
                 if a["hr"] is not None and a["hr"] > 0]
    sub = _subsample(hr_points, 200)
    out["chart_24h_hr"] = [{"t": _fmt_time(dt), "hr": hr} for dt, hr in sub]

    # chart_workout_hr
    w_sub = _subsample(workout_data, 100)
    out["chart_workout_hr"] = [
        {"t": _fmt_time(w["dt"]), "hr": w["hr"]}
        for w in w_sub if w["hr"] is not None
    ]

    # chart_hypnogram
    s_sub = _subsample(sleep_stages, 120)
    out["chart_hypnogram"] = [
        {"t": _fmt_time(s["dt"]), "lvl": s["stage"]}
        for s in s_sub
    ]

    # chart_spo2 (already built)
    out["chart_spo2"] = spo2_timeline

    # chart_stress_whoop (already built)
    out["chart_stress_whoop"] = stress_whoop

    # chart_steps_hourly
    steps_by_hour: Dict[int, int] = {h: 0 for h in range(24)}
    for a in activity:
        if a["steps"] is not None and a["steps"] > 0:
            steps_by_hour[a["dt"].hour] += a["steps"]
    out["chart_steps_hourly"] = [
        {"hour": h, "steps": s} for h, s in sorted(steps_by_hour.items())
    ]

    # chart_cardiac_zones
    zone_labels = [
        "Zone 0 (<50%)", "Zone 1 (50-60%)", "Zone 2 (60-70%)",
        "Zone 3 (70-80%)", "Zone 4 (80-90%)", "Zone 5 (90-100%)",
    ]
    out["chart_cardiac_zones"] = [
        {
            "zone": zone_labels[z],
            "minutes": cardiac_zones.get(f"zone_{z}", 0),
            "color": ZONE_COLORS[z],
        }
        for z in range(6)
    ]

    # chart_sleep_stages_pie
    out["chart_sleep_stages_pie"] = [
        {
            "name": name,
            "minutes": sleep_section.get(f"{name.lower()}_min", 0),
            "color": SLEEP_STAGE_COLORS.get(name, "#999"),
        }
        for name in ["Deep", "Light", "REM", "Awake"]
    ]

    # chart_night_hr (00:00 - 06:00)
    night_hr = [(a["dt"], a["hr"]) for a in activity
                if a["hr"] is not None and a["hr"] > 0
                and 0 <= a["dt"].hour < 6]
    n_sub = _subsample(night_hr, 100)
    out["chart_night_hr"] = [{"t": _fmt_time(dt), "hr": hr} for dt, hr in n_sub]

    return out


# ═════════════════════════════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ═════════════════════════════════════════════════════════════════════════════════

def compute_all_metrics(db_path: str) -> dict:
    """
    Read a Gadgetbridge SQLite database and compute comprehensive health &
    fitness metrics from all available Huawei wearable data.

    Parameters
    ----------
    db_path : str
        Absolute path to the Gadgetbridge SQLite database.

    Returns
    -------
    dict
        A flat dictionary with ~100+ metrics organised by section prefix,
        plus ``chart_*`` keys containing JSON-serialisable chart data.
    """
    conn = _open_db(db_path)

    try:
        # ── Load all data ──
        activity = _load_activity(conn)
        sleep_stages = _load_sleep_stages(conn)
        sleep_stats = _load_sleep_stats(conn)
        stress_data = _load_stress(conn)
        workout_summary = _load_workout_summary(conn)
        workout_data = _load_workout_data(conn)
        user = _load_user_attributes(conn)
    finally:
        conn.close()

    age = user["age"]
    max_hr = 220 - age  # theoretical max

    # ─── Section 1: Cardiac ───
    cardiac = _compute_cardiac(activity, workout_data, workout_summary, max_hr)

    rhr = cardiac["rhr"]
    max_hr_obs = cardiac["max_hr_observed"]

    # ─── Section 4: Stress (needed early for composites) ───
    stress = _compute_stress(stress_data)
    avg_stress = stress.get("avg_stress") or 50

    # ─── Section 6: Workout (partial — need recovery_score first → bootstrap) ───
    # Preliminary sleep performance for bootstrap
    sleep_prelim = _compute_sleep(sleep_stages, sleep_stats, day_strain=0)
    sleep_perf_prelim = sleep_prelim.get("sleep_performance_pct") or 75

    # ─── Section 2: HRV & ANS ───
    hrv_ans = _compute_hrv_ans(sleep_stats, rhr, sleep_perf_prelim)
    recovery_score = hrv_ans["recovery_score"]

    # ─── Now compute workout strain with real recovery_score ───
    workout = _compute_workout(workout_summary, workout_data, rhr, max_hr,
                               recovery_score)

    # ─── Recompute sleep with actual strain ───
    day_strain = workout.get("strain_combined", 0)
    sleep = _compute_sleep(sleep_stages, sleep_stats, day_strain)
    sleep_perf = sleep.get("sleep_performance_pct") or 75

    # Recompute HRV/ANS with updated sleep performance
    hrv_ans = _compute_hrv_ans(sleep_stats, rhr, sleep_perf)
    recovery_score = hrv_ans["recovery_score"]

    # ─── Section 3: Respiratory ───
    respiratory = _compute_respiratory(activity, sleep_stats)

    # ─── Section 7: Activity & Metabolism ───
    daily = _compute_activity(activity, user)

    # ─── Section 8: Fitness Estimates ───
    fitness = _compute_fitness(rhr, max_hr_obs, user,
                               recovery_score, sleep_perf, avg_stress)

    # ─── Section 9: Composites ───
    composites = _compute_composites(
        recovery_score=recovery_score,
        sleep_perf=sleep_perf,
        stress_resilience=stress.get("stress_resilience_score", 50),
        rhr=rhr,
        hrv_rmssd=hrv_ans["hrv_rmssd"],
        breath_rate=respiratory["avg_breath_rate"],
        deep_min=sleep["deep_min"],
        avg_stress=avg_stress,
        vo2max=fitness["vo2max_estimate"],
        sleep_score=sleep.get("sleep_score"),
        user=user,
        workout_summary=workout_summary,
    )

    # ─── Section 10: Charts ───
    charts = _build_charts(
        activity, workout_data, sleep_stages,
        respiratory.get("spo2_timeline", []),
        stress.get("stress_timeline_whoop", []),
        cardiac.get("cardiac_zones_time", {}),
        sleep,
    )

    # ─── Assemble final result ───
    result: Dict[str, Any] = {}

    # Section 1: Cardiac
    for k, v in cardiac.items():
        result[k] = v

    # Section 2: HRV & ANS
    for k, v in hrv_ans.items():
        result[k] = v

    # Section 3: Respiratory
    for k, v in respiratory.items():
        result[k] = v

    # Section 4: Stress
    for k, v in stress.items():
        result[k] = v

    # Section 5: Sleep
    for k, v in sleep.items():
        result[k] = v

    # Section 6: Workout
    for k, v in workout.items():
        result[k] = v

    # Section 7: Daily Activity
    for k, v in daily.items():
        result[k] = v

    # Section 8: Fitness
    for k, v in fitness.items():
        result[k] = v

    # Section 9: Composites
    for k, v in composites.items():
        result[k] = v

    # Section 10: Charts
    for k, v in charts.items():
        result[k] = v

    return result


# ═════════════════════════════════════════════════════════════════════════════════
# CLI
# ═════════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import json

    DB_PATH = (
        "/home/lixer/.gemini/antigravity/brain/"
        "ab17f224-5523-4627-8122-ee4d50c842ac/"
        ".user_uploaded/media_1794558382268_db1292d8.db"
    )

    result = compute_all_metrics(DB_PATH)

    non_chart = {k: v for k, v in result.items() if not k.startswith("chart_")}
    chart_keys = [k for k in result if k.startswith("chart_")]

    print(f"Total metrics computed: {len(non_chart)}")
    print(f"Chart series: {len(chart_keys)}")
    print()
    for k, v in non_chart.items():
        if isinstance(v, list):
            print(f"  {k}: [{len(v)} items]")
        elif isinstance(v, dict):
            print(f"  {k}: {json.dumps(v, default=str)}")
        else:
            print(f"  {k}: {v}")
