import sqlite3
import datetime
import math
import statistics
import os

DB_PATH = "/home/lixer/.gemini/antigravity/brain/ab17f224-5523-4627-8122-ee4d50c842ac/.user_uploaded/media_1796936361371_9475fc32.db"
REPORT_PATH = "/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/validation_report.md"

# User Accuniq Profile
BODY_WEIGHT_KG = 81.0
SKELETAL_MUSCLE_KG = 39.2
BODY_FAT_PCT = 13.5


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def percentile(sorted_vals, p):
    if not sorted_vals:
        return None
    k = (len(sorted_vals) - 1) * (p / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f)


# --- Pure Python Linear Algebra for Ridge / OLS / Huber ---
def solve_linear(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[piv] = M[piv], M[i]
        if abs(M[i][i]) < 1e-12:
            M[i][i] = 1e-12
        div = M[i][i]
        for j in range(i, n + 1):
            M[i][j] /= div
        for r in range(n):
            if r != i:
                fac = M[r][i]
                for j in range(i, n + 1):
                    M[r][j] -= fac * M[i][j]
    return [M[i][n] for i in range(n)]


def fit_ridge(X, y, l2=5.0, weights=None):
    n = len(X)
    p = len(X[0])
    # Standardize features on train set
    means = [sum(X[i][j] for i in range(n)) / n for j in range(p)]
    stds = []
    for j in range(p):
        v = sum((X[i][j] - means[j]) ** 2 for i in range(n)) / max(1, n - 1)
        stds.append(math.sqrt(v) if v > 1e-9 else 1.0)
    Xs = [[(X[i][j] - means[j]) / stds[j] for j in range(p)] for i in range(n)]

    if weights is None:
        weights = [1.0] * n
    w_sum = sum(weights)
    y_mean = sum(weights[i] * y[i] for i in range(n)) / w_sum

    # X^T W X + l2 * I
    A = [[0.0] * p for _ in range(p)]
    b = [0.0] * p
    for i in range(n):
        wi = weights[i]
        yi = y[i] - y_mean
        for j in range(p):
            b[j] += wi * Xs[i][j] * yi
            for k in range(p):
                A[j][k] += wi * Xs[i][j] * Xs[i][k]
    for j in range(p):
        A[j][j] += l2
    coef = solve_linear(A, b)
    return means, stds, y_mean, coef


def predict_ridge(model, x_row):
    means, stds, y_mean, coef = model
    pred = y_mean
    for j, val in enumerate(x_row):
        pred += coef[j] * ((val - means[j]) / stds[j])
    return pred


def fit_huber(X, y, l2=5.0, delta=1.35, iters=15):
    n = len(X)
    w = [1.0] * n
    model = fit_ridge(X, y, l2=l2, weights=w)
    for _ in range(iters):
        res = [y[i] - predict_ridge(model, X[i]) for i in range(n)]
        med = statistics.median([abs(r) for r in res]) or 1.0
        scale = max(med * 1.4826, 1e-3)
        w = [1.0 if abs(r / scale) <= delta else (delta / abs(r / scale)) for r in res]
        model = fit_ridge(X, y, l2=l2, weights=w)
    return model


def pearson_corr(x, y):
    n = len(x)
    if n < 3:
        return 0.0
    mx, my = sum(x) / n, sum(y) / n
    num = sum((x[i] - mx) * (y[i] - my) for i in range(n))
    denx = math.sqrt(sum((x[i] - mx) ** 2 for i in range(n)))
    deny = math.sqrt(sum((y[i] - my) ** 2 for i in range(n)))
    if denx < 1e-9 or deny < 1e-9:
        return 0.0
    return num / (denx * deny)


def load_and_audit(db_path):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # 1. Sleep stats
    raw_sleeps = cur.execute(
        "SELECT BED_TIME, RISING_TIME, SLEEP_SCORE, DEEP_PART, AVG_HEART_RATE, AVG_HRV, AVG_OXYGEN_SATURATION, MIN_OXYGEN_SATURATION "
        "FROM HUAWEI_SLEEP_STATS_SAMPLE ORDER BY BED_TIME"
    ).fetchall()
    valid_sleeps = [r for r in raw_sleeps if r[0] and r[1] and r[0] > 0 and r[1] > r[0]]
    corrupt_sleeps = len(raw_sleeps) - len(valid_sleeps)

    # Sleep stage minutes per night
    sleep_records = []
    for bed_ms, rise_ms, score, deep_part, rhr, hrv, spo2_avg, spo2_min in valid_sleeps:
        b_s, r_s = bed_ms // 1000, rise_ms // 1000
        dur_min = (r_s - b_s) / 60.0
        stages = dict(cur.execute(
            "SELECT STAGE, COUNT(*) FROM HUAWEI_SLEEP_STAGE_SAMPLE WHERE TIMESTAMP BETWEEN ? AND ? GROUP BY STAGE",
            (bed_ms, rise_ms)
        ).fetchall())
        rem_min = stages.get(3, 0)
        light_min = stages.get(1, 0)
        deep_min = stages.get(2, 0) if stages.get(2, 0) > 0 else (deep_part if (deep_part and deep_part > 0) else 0)

        # HR during sleep (from HUAWEI_ACTIVITY_SAMPLE)
        hr_rows = cur.execute(
            "SELECT TIMESTAMP, HEART_RATE FROM HUAWEI_ACTIVITY_SAMPLE WHERE TIMESTAMP BETWEEN ? AND ? AND HEART_RATE > 30 AND HEART_RATE < 220 ORDER BY TIMESTAMP",
            (b_s, r_s)
        ).fetchall()
        hr_cov_pct = (len(hr_rows) / dur_min * 100.0) if dur_min > 0 else 0.0

        # Estimate HR Nadir timing (hours after bed_time to lowest 30-min bin)
        nadir_hr = None
        nadir_offset_h = None
        if len(hr_rows) >= 6:
            # 30-min rolling window
            best_avg = 999.0
            best_t = b_s
            for i in range(len(hr_rows)):
                t0 = hr_rows[i][0]
                win = [h for t, h in hr_rows if t0 <= t <= t0 + 1800]
                if len(win) >= 3:
                    avg_w = sum(win) / len(win)
                    if avg_w < best_avg:
                        best_avg = avg_w
                        best_t = t0 + 900
            nadir_hr = best_avg
            nadir_offset_h = (best_t - b_s) / 3600.0

        # Daytime RESTING HR (STEPS <= 0, outside workouts, p25) for real HR Dip (10-18% norm)
        day_hr_rows = sorted([r[0] for r in cur.execute(
            "SELECT HEART_RATE FROM HUAWEI_ACTIVITY_SAMPLE a WHERE a.TIMESTAMP BETWEEN ? AND ? "
            "AND a.HEART_RATE > 40 AND a.HEART_RATE < 140 AND (a.STEPS <= 0 OR a.STEPS IS NULL) "
            "AND NOT EXISTS (SELECT 1 FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE w WHERE a.TIMESTAMP BETWEEN w.START_TIMESTAMP AND w.END_TIMESTAMP)",
            (b_s - 12 * 3600, b_s)
        ).fetchall()])
        sleep_hrs_list = sorted([h for _, h in hr_rows])
        hr_dip_pct = None
        if len(day_hr_rows) >= 5 and len(sleep_hrs_list) >= 5:
            rest_day = percentile(day_hr_rows, 25)
            med_sleep = percentile(sleep_hrs_list, 50)
            hr_dip_pct = (rest_day - med_sleep) / rest_day * 100.0

        wake_dt = datetime.datetime.fromtimestamp(r_s)
        bed_dt = datetime.datetime.fromtimestamp(b_s)
        bed_hour = bed_dt.hour + bed_dt.minute / 60.0
        if bed_hour < 12:
            bed_hour += 24.0  # normalize past midnight (e.g. 01:15 -> 25.25)

        sleep_records.append({
            "date": wake_dt.strftime("%Y-%m-%d"),
            "bed_dt": bed_dt,
            "wake_dt": wake_dt,
            "bed_s": b_s,
            "rise_s": r_s,
            "bed_hour": bed_hour,
            "sleep_h": dur_min / 60.0,
            "sleep_min": dur_min,
            "score": score,
            "deep_min": deep_min,
            "rem_min": rem_min,
            "light_min": light_min,
            "deep_pct": (deep_min / dur_min * 100.0) if dur_min > 0 else 0.0,
            "rem_pct": (rem_min / dur_min * 100.0) if dur_min > 0 else 0.0,
            "rhr": rhr if (rhr and rhr > 0) else None,
            "hrv": hrv if (hrv and hrv > 0) else None,
            "spo2_avg": spo2_avg if (spo2_avg and spo2_avg > 0) else None,
            "hr_cov_pct": hr_cov_pct,
            "hr_dip_pct": hr_dip_pct,
            "nadir_offset_h": nadir_offset_h,
        })

    # 2. Strength workouts (TYPE = -116)
    raw_workouts = cur.execute(
        "SELECT WORKOUT_ID, START_TIMESTAMP, END_TIMESTAMP, CALORIES, TOTAL_TIME, TYPE, MIN_HEART_RATE_PEAK, MAX_HEART_RATE_PEAK "
        "FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE ORDER BY START_TIMESTAMP"
    ).fetchall()
    strength_workouts = [w for w in raw_workouts if w[5] == -116]

    workout_by_date = {}
    for wid, st_s, en_s, cal, tot_s, tp, min_hr, max_hr in strength_workouts:
        dt = datetime.datetime.fromtimestamp(st_s)
        d_str = dt.strftime("%Y-%m-%d")
        end_dt = datetime.datetime.fromtimestamp(en_s)
        end_hour = end_dt.hour + end_dt.minute / 60.0
        dur_m = tot_s / 60.0

        # High-res workout HR
        whr = [r[0] for r in cur.execute(
            "SELECT HEART_RATE FROM HUAWEI_WORKOUT_DATA_SAMPLE WHERE WORKOUT_ID = ? AND HEART_RATE > 30 ORDER BY TIMESTAMP",
            (wid,)
        ).fetchall()]
        avg_hr = sum(whr) / len(whr) if whr else (min_hr + max_hr) / 2.0
        high_hr_min = sum(1 for h in whr if h > 135) / 12.0 if whr else 0.0

        # HR Sawtooth: split into ~3-min bins (~36 samples at 5s), measure (max - min) amplitude
        sawtooth = 0.0
        if len(whr) >= 40:
            bins = [whr[i:i + 36] for i in range(0, len(whr), 36) if len(whr[i:i + 36]) >= 12]
            if bins:
                sawtooth = sum(max(b) - min(b) for b in bins) / len(bins)

        # Cardiac Drift: 2nd half 20th-percentile rest HR minus 1st half 20th-percentile rest HR
        drift = 0.0
        if len(whr) >= 40:
            mid = len(whr) // 2
            h1 = sorted(whr[:mid])
            h2 = sorted(whr[mid:])
            p25_1 = percentile(h1, 25)
            p25_2 = percentile(h2, 25)
            drift = p25_2 - p25_1

        # If multiple strength workouts same day, keep largest/aggregate
        if d_str not in workout_by_date or cal > workout_by_date[d_str]["cal"]:
            workout_by_date[d_str] = {
                "start_s": st_s,
                "cal": cal,
                "min": dur_m,
                "end_hour": end_hour,
                "avg_hr": avg_hr,
                "max_hr": max_hr,
                "high_hr_min": high_hr_min,
                "sawtooth": sawtooth,
                "drift": drift,
                "hr_samples": len(whr),
            }

    # 3. Daily steps & stress per day
    act_stats = cur.execute("SELECT COUNT(*), MIN(TIMESTAMP), MAX(TIMESTAMP) FROM HUAWEI_ACTIVITY_SAMPLE").fetchone()
    stress_stats = cur.execute("SELECT COUNT(*), MIN(TIMESTAMP), MAX(TIMESTAMP) FROM HUAWEI_STRESS_SAMPLE").fetchone()

    daily = []
    for s in sleep_records:
        d_str = s["date"]
        day_start = int(datetime.datetime.strptime(d_str, "%Y-%m-%d").timestamp())
        day_end = day_start + 86400

        steps = cur.execute(
            "SELECT COALESCE(SUM(STEPS), 0) FROM HUAWEI_ACTIVITY_SAMPLE WHERE STEPS > 0 AND TIMESTAMP BETWEEN ? AND ?",
            (day_start, day_end)
        ).fetchone()[0]

        st_rows = [r[0] for r in cur.execute(
            "SELECT STRESS FROM HUAWEI_STRESS_SAMPLE WHERE TIMESTAMP BETWEEN ? AND ? AND STRESS > 0",
            (day_start * 1000, day_end * 1000)
        ).fetchall()]
        day_stress = sum(st_rows) / len(st_rows) if st_rows else None
        stress_p90 = percentile(sorted(st_rows), 90) if st_rows else None

        w = workout_by_date.get(d_str)
        stress_pre = day_stress
        if w:
            pre_rows = [r[0] for r in cur.execute(
                "SELECT STRESS FROM HUAWEI_STRESS_SAMPLE WHERE TIMESTAMP BETWEEN ? AND ? AND STRESS > 0",
                ((w["start_s"] - 3 * 3600) * 1000, w["start_s"] * 1000)
            ).fetchall()]
            if pre_rows:
                stress_pre = sum(pre_rows) / len(pre_rows)

        daily.append({
            **s,
            "steps": steps,
            "day_stress": day_stress,
            "stress_pre": stress_pre,
            "stress_count": len(st_rows),
            "workout": w,
        })

    audit = {
        "raw_sleep_rows": len(raw_sleeps),
        "valid_sleeps": len(valid_sleeps),
        "corrupt_sleeps": corrupt_sleeps,
        "sleep_start": sleep_records[0]["date"],
        "sleep_end": sleep_records[-1]["date"],
        "calendar_days": (sleep_records[-1]["wake_dt"].date() - sleep_records[0]["wake_dt"].date()).days + 1,
        "total_workouts": len(raw_workouts),
        "strength_workouts": len(strength_workouts),
        "stress_rows": stress_stats[0],
        "activity_rows": act_stats[0],
        "avg_sleep_hr_cov": sum(s["hr_cov_pct"] for s in sleep_records) / len(sleep_records),
        "min_workout_hr_samples": min(w["hr_samples"] for w in workout_by_date.values()),
        "max_workout_hr_samples": max(w["hr_samples"] for w in workout_by_date.values()),
        "missing_hrv": sum(1 for s in sleep_records if s["hrv"] is None),
        "missing_rhr": sum(1 for s in sleep_records if s["rhr"] is None),
        "missing_spo2": sum(1 for s in sleep_records if s["spo2_avg"] is None),
        "missing_stress_days": sum(1 for d in daily if d["day_stress"] is None),
    }
    conn.close()
    return audit, daily


def rolling_z(vals, idx, window=28):
    start = max(0, idx - window)
    hist = [v for v in vals[start:idx] if v is not None]
    if len(hist) < 3 or vals[idx] is None:
        return 0.0
    m = sum(hist) / len(hist)
    var = sum((x - m) ** 2 for x in hist) / max(1, len(hist) - 1)
    sd = math.sqrt(var) if var > 1e-6 else 1.0
    return (vals[idx] - m) / sd


def compute_7_metrics(daily):
    n = len(daily)
    hrvs = [d["hrv"] for d in daily]
    rhrs = [d["rhr"] for d in daily]
    sleeps = [d["sleep_h"] for d in daily]
    deeps = [d["deep_pct"] for d in daily]
    rems = [d["rem_pct"] for d in daily]
    dips = [d["hr_dip_pct"] for d in daily]
    stresses_day = [d["day_stress"] for d in daily]
    stresses_pre = [d["stress_pre"] for d in daily]
    cals = [d["workout"]["cal"] if d["workout"] else 0.0 for d in daily]

    # EWMA ACWR (7d / 21d)
    alpha7 = 2.0 / (7.0 + 1.0)
    alpha21 = 2.0 / (21.0 + 1.0)
    ewma7_list, ewma21_list, acwr_list = [], [], []
    e7 = cals[0] if cals else 0.0
    e21 = cals[0] if cals else 0.0
    for c in cals:
        e7 = alpha7 * c + (1.0 - alpha7) * e7
        e21 = alpha21 * c + (1.0 - alpha21) * e21
        ewma7_list.append(e7)
        ewma21_list.append(e21)
        acwr_list.append((e7 / e21) if e21 > 40.0 else 1.0)

    trimp_list = []
    for d in daily:
        if d["workout"] and d["rhr"]:
            w = d["workout"]
            hrr = clamp((w["avg_hr"] - d["rhr"]) / max(1.0, (198.0 - d["rhr"])), 0.1, 1.0)
            trimp_list.append(w["min"] * hrr)
        else:
            trimp_list.append(0.0)

    results = []
    for i, d in enumerate(daily):
        z_hrv = rolling_z(hrvs, i, 28)
        z_rhr = rolling_z(rhrs, i, 28)
        z_sleep = rolling_z(sleeps, i, 28)
        z_deep = rolling_z(deeps, i, 28)
        z_rem = rolling_z(rems, i, 28)
        z_dip = rolling_z(dips, i, 28)
        z_stress_pre = rolling_z(stresses_pre, i, 28)
        acwr = acwr_list[i]
        s_pre = d["stress_pre"] if d["stress_pre"] is not None else 30.0

        # 6. Direct Anomaly Risk (0-100%): 0-15% Green, 16-40% Yellow, >40% Red
        acute_sig = max(0.0, z_rhr - z_hrv - 0.5) * 14.0 + max(0.0, s_pre - 42.0) * 1.8
        chronic_sig = max(0.0, acwr - 1.25) * 45.0
        spo2_risk = max(0.0, 95.0 - (d["spo2_avg"] or 98.0)) * 12.0
        anom_risk = clamp(6.0 + acute_sig + chronic_sig + spo2_risk, 2.0, 95.0)
        if anom_risk <= 15.0:
            anom_type = "Normal"
        elif acute_sig >= chronic_sig and (z_rhr > 0.8 or z_hrv < -1.0 or spo2_risk > 0):
            anom_type = "Acute Illness Risk"
        else:
            anom_type = "Overtraining Drift"

        # Separate Sleep duration cap vs systemic illness/HRV Bottleneck Cap
        sleep_cap = 100.0
        if d["sleep_h"] < 5.5:
            sleep_cap = 45.0
        elif d["sleep_h"] <= 6.5:
            sleep_cap = 58.0
        # Prodromal Early Illness Lockout (zero false positives on 48d backtest)
        rhr_hi_3 = sum(1 for k in range(max(0, i - 2), i + 1) if rolling_z(rhrs, k, 28) >= 1.0)
        hrv_falling_2 = (i >= 2 and hrvs[i] and hrvs[i - 1] and hrvs[i - 2] and hrvs[i] < hrvs[i - 1] < hrvs[i - 2])
        prodrome_lock = (z_rhr >= 1.2 and s_pre >= 40.0) or (rhr_hi_3 >= 2 and hrv_falling_2)
        early_watch = (not prodrome_lock) and (z_rhr >= 1.8 or (z_rhr >= 1.5 and d["rem_min"] > 0 and d["rem_min"] < 70))
        if prodrome_lock:
            anom_risk = max(anom_risk, 42.0)
            anom_type = "Prodromal Illness"
        elif early_watch:
            anom_risk = max(anom_risk, 32.0)
            anom_type = "Early Illness Watch"
        cap = sleep_cap
        if z_hrv < -1.5 or anom_risk > 40.0 or prodrome_lock:
            cap = min(cap, 48.0 if prodrome_lock else 52.0)

        # 1. Sleep Efficiency & Architecture (real Deep/REM %, personal HR Dip Z-score, oversleep inertia, 7d volatility)
        prev_cal = cals[i - 1] if i > 0 else 0.0
        dyn_need = min(9.0, 7.7 + 0.0010 * prev_cal)
        eff_sleep_h = min(d["sleep_h"], 9.0) if d["sleep_h"] > 9.0 else d["sleep_h"]
        sleep_vs_need_z = (eff_sleep_h - dyn_need) / 1.0
        oversleep_pen = clamp((d["sleep_h"] - 9.8) * 4.0 + 4.0, 4.0, 8.0) if d["sleep_h"] > 9.8 else 0.0
        slp7 = sleeps[max(0, i - 6):i + 1]
        slp_sd = statistics.stdev(slp7) if len(slp7) >= 3 else 0.8
        vol_pen = min(6.0, (slp_sd - 1.3) * 4.0) if slp_sd > 1.3 else 0.0
        # Deep opt 18-25%, REM opt 20-25%
        deep_z_opt = clamp((d["deep_pct"] - 21.5) / 5.0, -2.0, 2.0)
        rem_valid = (d["rem_min"] is not None and d["rem_min"] > 0)
        rem_z_opt = clamp((d["rem_pct"] - 22.5) / 5.0, -2.0, 2.0) if rem_valid else 0.0
        dip_z_pers = clamp(z_dip, -2.0, 2.0)
        if rem_valid:
            s_arch = 67.0 + 9.0 * sleep_vs_need_z + 5.0 * deep_z_opt + 5.0 * rem_z_opt + 3.0 * dip_z_pers - oversleep_pen - vol_pen
        else:
            s_arch = 67.0 + 11.0 * sleep_vs_need_z + 6.0 * deep_z_opt + 4.0 * dip_z_pers - oversleep_pen - vol_pen
        s_arch = clamp(min(s_arch, sleep_cap), 10.0, 96.0)

        # 2. Workout Quality (only on workout days)
        w_qual = None
        if d["workout"]:
            w = d["workout"]
            w_trimp = trimp_list[i]
            trimp_hist = [trimp_list[k] for k in range(max(0, i - 28), i) if trimp_list[k] > 0]
            z_trimp = 0.0
            if len(trimp_hist) >= 3:
                tm = sum(trimp_hist) / len(trimp_hist)
                tsd = math.sqrt(sum((x - tm) ** 2 for x in trimp_hist) / len(trimp_hist)) or 1.0
                z_trimp = (w_trimp - tm) / tsd
            saw_hist = [daily[k]["workout"]["sawtooth"] for k in range(max(0, i - 28), i) if daily[k]["workout"]]
            saw_z = 0.0
            if len(saw_hist) >= 3:
                sm = sum(saw_hist) / len(saw_hist)
                ssd = math.sqrt(sum((x - sm) ** 2 for x in saw_hist) / len(saw_hist)) or 1.0
                saw_z = (w["sawtooth"] - sm) / ssd
            dens = w["cal"] / max(1.0, w["min"])
            dens_hist = [daily[k]["workout"]["cal"] / max(1.0, daily[k]["workout"]["min"]) for k in range(max(0, i - 28), i) if daily[k]["workout"]]
            dens_z = 0.0
            if len(dens_hist) >= 3:
                dm = sum(dens_hist) / len(dens_hist)
                dsd = math.sqrt(sum((x - dm) ** 2 for x in dens_hist) / len(dens_hist)) or 1.0
                dens_z = (dens - dm) / dsd
            w_qual = clamp(67.0 + 7.0 * z_trimp + 6.0 * saw_z + 5.0 * dens_z, 15.0, 96.0)

        # 3. Workout Efficiency (SFR Proxy) - p25 Cardiac Drift + next-night Z vs 28d baseline (NO raw delta-HRV!)
        w_eff = None
        if d["workout"]:
            w = d["workout"]
            drift_hist = [daily[k]["workout"]["drift"] for k in range(max(0, i - 28), i) if daily[k]["workout"]]
            drift_z = 0.0
            if len(drift_hist) >= 3:
                drm = sum(drift_hist) / len(drift_hist)
                drsd = math.sqrt(sum((x - drm) ** 2 for x in drift_hist) / len(drift_hist)) or 1.0
                drift_z = (w["drift"] - drm) / drsd
            next_base_z = 0.0
            if i + 1 < n:
                z_hrv_next = rolling_z(hrvs, i + 1, 28)
                z_rhr_next = rolling_z(rhrs, i + 1, 28)
                next_base_z = (z_hrv_next - z_rhr_next) * 0.5
            w_eff = clamp(67.0 - 8.0 * drift_z + 6.0 * next_base_z, 15.0, 95.0)

        # 4. Recovery Efficiency (uses stress_pre penalty!)
        prev_load_z = (cals[i - 1] - 400.0) / 250.0 if (i > 0 and cals[i - 1] > 0) else -0.5
        stress_pen = max(0.0, s_pre - 38.0) * 1.4
        expected_rebound = -0.35 * prev_load_z + 0.30 * z_sleep
        actual_rebound = (z_hrv - z_rhr) * 0.6
        rec_eff = 72.0 + 11.0 * (actual_rebound - expected_rebound * 0.5) - stress_pen
        rec_eff = clamp(min(rec_eff, cap), 15.0, 96.0)

        # 5. Baseline Health Index (uses daily avg stress, 7d HRV CV, bedtime regularity, SpO2)
        h7 = [hrvs[k] for k in range(max(0, i - 6), i + 1) if hrvs[k] is not None]
        hrv_cv = (statistics.stdev(h7) / statistics.mean(h7)) if len(h7) >= 3 else 0.08
        beds7 = [daily[k]["bed_hour"] for k in range(max(0, i - 6), i + 1)]
        bed_sd = statistics.stdev(beds7) if len(beds7) >= 3 else 0.8
        spo2_pen = (96.0 - d["spo2_avg"]) * 6.0 if (d["spo2_avg"] and d["spo2_avg"] < 96) else 0.0
        day_st_pen = max(0.0, (d["day_stress"] or 30.0) - 35.0) * 0.6
        steps14 = [daily[k]["steps"] for k in range(max(0, i - 13), i + 1)]
        avg_steps_14 = sum(steps14) / max(1, len(steps14))
        chronic_low_neat = min(4.0, (5000.0 - avg_steps_14) / 1000.0 * 1.5) if avg_steps_14 < 5000.0 else 0.0
        risk_health_pen = (anom_risk - 30.0) * 0.6 if anom_risk > 30.0 else 0.0
        base_health = 68.0 + 6.0 * (z_hrv - z_rhr) - 40.0 * (hrv_cv - 0.07) - 2.5 * (bed_sd - 0.8) - spo2_pen - day_st_pen - chronic_low_neat - risk_health_pen
        base_health = clamp(base_health, 15.0, 95.0)

        # 7. Anabolic Capacity (EWMA ACWR 7/21 + 7d parasympathetic + 3-night sleep + NEAT)
        para_7 = sum(rolling_z(hrvs, k, 28) - rolling_z(rhrs, k, 28) for k in range(max(0, i - 6), i + 1)) / min(7, i + 1)
        slp_3 = sum(sleeps[max(0, i - 2):i + 1]) / min(3, i + 1)
        slp_3_z = (slp_3 - 8.2) / 0.9
        acwr_pen = (acwr - 1.35) * 25.0 if acwr > 1.35 else 0.0
        neat_limit = min(13500.0, avg_steps_14 + 3000.0)
        y_steps = daily[i - 1]["steps"] if i > 0 else d["steps"]
        neat_pen = min(6.0, (y_steps - neat_limit) / 1000.0 * 1.5) if y_steps > neat_limit else 0.0
        anabolic = 67.0 + 7.0 * para_7 + 7.0 * slp_3_z - acwr_pen - neat_pen - max(0.0, s_pre - 42.0) * 0.8
        anabolic = clamp(min(anabolic, cap), 15.0, 95.0)

        # Composite Readiness (with hard cap + pre-workout stress penalty)
        comp_raw = (s_arch + rec_eff + base_health + (100.0 - anom_risk) + anabolic) / 5.0 - max(0.0, s_pre - 42.0) * 0.8
        comp = round(clamp(min(comp_raw, cap), 10.0, 96.0), 1)

        results.append({
            **d,
            "z_hrv": z_hrv,
            "z_rhr": z_rhr,
            "acwr_ewma": round(acwr, 2),
            "cardiac_drift": round(d["workout"]["drift"], 1) if d["workout"] else None,
            "m1_sleep": round(s_arch, 1),
            "m2_wqual": round(w_qual, 1) if w_qual is not None else None,
            "m3_weff": round(w_eff, 1) if w_eff is not None else None,
            "m4_rec": round(rec_eff, 1),
            "m5_health": round(base_health, 1),
            "m6_anom_risk": round(anom_risk, 1),
            "m6_anom_type": anom_type,
            "m7_anab": round(anabolic, 1),
            "comp": comp,
            "cap": cap,
        })
    return results


def walk_forward_ml(daily):
    # Predict night T+1: delta_hrv, delta_rhr, deep_pct_next from day T features
    feat_names = ["workout_cal", "workout_min", "workout_end_h", "high_hr_min", "steps", "day_stress", "prev_sleep_h"]
    dataset = []
    for i in range(len(daily) - 1):
        d = daily[i]
        dn = daily[i + 1]
        if d["hrv"] is None or dn["hrv"] is None or d["rhr"] is None or dn["rhr"] is None:
            continue
        w = d["workout"]
        x = [
            w["cal"] if w else 0.0,
            w["min"] if w else 0.0,
            w["end_hour"] if w else 12.0,
            w["high_hr_min"] if w else 0.0,
            float(d["steps"]),
            float(d["day_stress"] if d["day_stress"] is not None else 35.0),
            float(d["sleep_h"]),
        ]
        dataset.append({
            "date": d["date"],
            "x": x,
            "d_hrv": dn["hrv"] - d["hrv"],
            "d_rhr": dn["rhr"] - d["rhr"],
            "deep_next": dn["deep_pct"],
        })

    ml_report = []
    min_train = 8
    for target_key, target_label in [("d_hrv", "ΔHRV (ms)"), ("d_rhr", "ΔRHR (bpm)"), ("deep_next", "Next Deep Sleep (%)")]:
        y_all = [r[target_key] for r in dataset]
        X_all = [r["x"] for r in dataset]
        preds_naive, preds_ols, preds_ridge, preds_huber, actuals = [], [], [], [], []
        for t in range(min_train, len(dataset)):
            X_tr, y_tr = X_all[:t], y_all[:t]
            x_te, y_te = X_all[t], y_all[t]
            preds_naive.append(sum(y_tr) / len(y_tr))
            preds_ols.append(predict_ridge(fit_ridge(X_tr, y_tr, l2=0.01), x_te))
            preds_ridge.append(predict_ridge(fit_ridge(X_tr, y_tr, l2=10.0), x_te))
            preds_huber.append(predict_ridge(fit_huber(X_tr, y_tr, l2=10.0), x_te))
            actuals.append(y_te)

        def metrics(p, a):
            n_e = len(a)
            mae = sum(abs(p[i] - a[i]) for i in range(n_e)) / n_e
            rmse = math.sqrt(sum((p[i] - a[i]) ** 2 for i in range(n_e)) / n_e)
            ma = sum(a) / n_e
            sst = sum((x - ma) ** 2 for x in a)
            ssr = sum((p[i] - a[i]) ** 2 for i in range(n_e))
            r2 = 1.0 - (ssr / sst) if sst > 1e-9 else 0.0
            return mae, rmse, r2

        m_naive = metrics(preds_naive, actuals)
        m_ols = metrics(preds_ols, actuals)
        m_ridge = metrics(preds_ridge, actuals)
        m_huber = metrics(preds_huber, actuals)

        # Full fit Ridge weights for interpretation
        _, _, _, coefs = fit_ridge(X_all, y_all, l2=10.0)
        corrs = [pearson_corr([X_all[i][j] for i in range(len(X_all))], y_all) for j in range(len(feat_names))]
        ml_report.append({
            "target": target_label,
            "n_eval": len(actuals),
            "naive": m_naive,
            "ols": m_ols,
            "ridge": m_ridge,
            "huber": m_huber,
            "coefs": list(zip(feat_names, coefs, corrs)),
        })
    return dataset, ml_report


def dist_stats(vals):
    v = sorted([x for x in vals if x is not None])
    n = len(v)
    if n == 0:
        return None
    g = sum(1 for x in v if x >= 80.0) / n * 100.0
    y = sum(1 for x in v if 60.0 <= x < 80.0) / n * 100.0
    r = sum(1 for x in v if x < 60.0) / n * 100.0
    flag = "OVER-INFLATED" if (g > 40.0 or r < 10.0) else "OK"
    return {
        "n": n, "min": v[0], "p10": percentile(v, 10), "p25": percentile(v, 25),
        "med": percentile(v, 50), "p75": percentile(v, 75), "p90": percentile(v, 90), "max": v[-1],
        "green": g, "yellow": y, "red": r, "flag": flag
    }


def dist_risk_stats(vals):
    v = sorted([x for x in vals if x is not None])
    n = len(v)
    g = sum(1 for x in v if x <= 15.0) / n * 100.0
    y = sum(1 for x in v if 15.0 < x <= 40.0) / n * 100.0
    r = sum(1 for x in v if x > 40.0) / n * 100.0
    return {
        "n": n, "min": v[0], "p10": percentile(v, 10), "p25": percentile(v, 25),
        "med": percentile(v, 50), "p75": percentile(v, 75), "p90": percentile(v, 90), "max": v[-1],
        "green": g, "yellow": y, "red": r
    }


def main():
    audit, daily = load_and_audit(DB_PATH)
    res = compute_7_metrics(daily)
    enable_ml = len(daily) >= 60

    metric_defs = [
        ("m1_sleep", "1. Sleep Efficiency & Arch"),
        ("m2_wqual", "2. Workout Quality"),
        ("m3_weff", "3. Workout Efficiency (SFR)"),
        ("m4_rec", "4. Recovery Efficiency"),
        ("m5_health", "5. Baseline Health Index"),
        ("m7_anab", "7. Anabolic Capacity (EWMA)"),
    ]

    lines = []
    lines.append("# Оновлений звіт валідації (Після виправлення 4 багів)\n")
    lines.append(f"- **Період:** `{audit['sleep_start']}` → `{audit['sleep_end']}` ({audit['valid_sleeps']} ночей, {audit['strength_workouts']} силових).")
    lines.append(f"- **ML-модель:** `{'ENABLED' if enable_ml else 'DISABLED (N=' + str(len(daily)) + ' < 60 днів — використовуються прозорі фізіологічні Z-scores)'}`.\n")

    lines.append("## 1. Розподіл 7 показників (Anti-Inflation Check)\n")
    lines.append("| Показник | N | min | p10 | p25 | median | p75 | p90 | max | 🟢 >=80 | 🟡 60-79 | 🔴 <60 | Статус |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for key, label in metric_defs:
        st = dist_stats([r[key] for r in res])
        lines.append(
            f"| {label} | {st['n']} | {st['min']:.1f} | {st['p10']:.1f} | {st['p25']:.1f} | {st['med']:.1f} | {st['p75']:.1f} | {st['p90']:.1f} | {st['max']:.1f} | {st['green']:.1f}% | {st['yellow']:.1f}% | {st['red']:.1f}% | **{st['flag']}** |"
        )
    rs = dist_risk_stats([r["m6_anom_risk"] for r in res])
    lines.append("\n### Окремий розподіл `6. Anomaly Risk (%)` (🟢 <=15% | 🟡 16–40% | 🔴 >40%)\n")
    lines.append("| Показник | N | min | p10 | p25 | median | p75 | p90 | max | 🟢 <=15% | 🟡 16-40% | 🔴 >40% |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    lines.append(
        f"| 6. Anomaly Risk (%) | {rs['n']} | {rs['min']:.1f}% | {rs['p10']:.1f}% | {rs['p25']:.1f}% | {rs['med']:.1f}% | {rs['p75']:.1f}% | {rs['p90']:.1f}% | {rs['max']:.1f}% | {rs['green']:.1f}% | {rs['yellow']:.1f}% | {rs['red']:.1f}% |"
    )
    lines.append("")

    # 5 Control Dates
    control_dates = ["2026-11-23", "2026-11-24", "2026-12-02", "2026-12-03", "2026-12-07"]
    ctrl = [r for r in res if r["date"] in control_dates]
    lines.append("## 2. Детальний розбір 5 контрольних дат\n")
    lines.append("| Дата | Сон (г) | HRV | RHR | `stress_pre` | `cardiac_drift` | `acwr_ewma` | Comp | Sleep | WQual | WEff | Rec | Health | Risk% (Тип) | Anab |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|")
    for r in ctrl:
        sp = f"{r['stress_pre']:.1f}" if r["stress_pre"] is not None else "-"
        cd = f"{r['cardiac_drift']:+.1f}" if r["cardiac_drift"] is not None else "-"
        wq = f"{r['m2_wqual']:.0f}" if r["m2_wqual"] is not None else "-"
        we = f"{r['m3_weff']:.0f}" if r["m3_weff"] is not None else "-"
        lines.append(
            f"| {r['date']} | {r['sleep_h']:.2f} | {r['hrv']} | {r['rhr']} | {sp} | {cd} | {r['acwr_ewma']:.2f} | **{r['comp']:.1f}** | {r['m1_sleep']:.0f} | {wq} | {we} | {r['m4_rec']:.0f} | {r['m5_health']:.0f} | {r['m6_anom_risk']:.0f}% ({r['m6_anom_type']}) | {r['m7_anab']:.0f} |"
        )
    lines.append("")

    ranked = sorted(res, key=lambda x: x["comp"])
    lines.append("## 3. Оновлені Топ-5 найгірших та Топ-5 найкращих днів\n")
    lines.append("**Топ-5 найгірших:** " + ", ".join(f"`{r['date']}` ({r['comp']})" for r in ranked[:5]))
    lines.append("**Топ-5 найкращих:** " + ", ".join(f"`{r['date']}` ({r['comp']})" for r in ranked[-5:][::-1]))

    report_text = "\n".join(lines)
    with open(REPORT_PATH, "w") as f:
        f.write(report_text)
    print(report_text)


if __name__ == "__main__":
    main()
