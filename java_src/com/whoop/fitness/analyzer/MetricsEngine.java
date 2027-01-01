package com.whoop.fitness.analyzer;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import org.json.JSONArray;
import org.json.JSONObject;

public class MetricsEngine {
    private static double clamp(double v, double lo, double hi) {
        return Math.max(lo, Math.min(hi, v));
    }

    private static double rollingZ(List<Double> arr, int idx, int win) {
        int start = Math.max(0, idx - win);
        List<Double> hist = new ArrayList<>();
        for (int k = start; k < idx; k++) {
            Double v = arr.get(k);
            if (v != null && !Double.isNaN(v)) hist.add(v);
        }
        if (hist.size() < 3 || arr.get(idx) == null) return 0.0;
        double sum = 0.0;
        for (double v : hist) sum += v;
        double m = sum / hist.size();
        double var = 0.0;
        for (double v : hist) var += (v - m) * (v - m);
        var /= Math.max(1, hist.size() - 1);
        double sd = var > 1e-6 ? Math.sqrt(var) : 1.0;
        return (arr.get(idx) - m) / sd;
    }

    private static double stdev(List<Double> arr) {
        if (arr.size() < 2) return 0.0;
        double sum = 0.0;
        for (double v : arr) sum += v;
        double m = sum / arr.size();
        double var = 0.0;
        for (double v : arr) var += (v - m) * (v - m);
        return Math.sqrt(var / (arr.size() - 1));
    }

    public static String computeSnapshot(String rawJson) {
        try {
            if (rawJson == null || rawJson.length() < 5) return "";
            JSONObject data = new JSONObject(rawJson);
            if (data.has("error")) return "";
            JSONArray sleeps = data.optJSONArray("sleeps_30d");
            JSONArray workouts = data.optJSONArray("workouts_30d");
            if (sleeps == null || sleeps.length() == 0) return "";

            Map<String, JSONObject> wByDate = new HashMap<>();
            if (workouts != null) {
                for (int i = 0; i < workouts.length(); i++) {
                    JSONObject w = workouts.getJSONObject(i);
                    String dt = w.optString("date", "");
                    if (!wByDate.containsKey(dt) || w.optInt("cal", 0) > wByDate.get(dt).optInt("cal", 0)) {
                        wByDate.put(dt, w);
                    }
                }
            }

            int n = sleeps.length();
            List<Double> hrvs = new ArrayList<>();
            List<Double> rhrs = new ArrayList<>();
            List<Double> slps = new ArrayList<>();
            List<Double> deeps = new ArrayList<>();
            List<Double> rems = new ArrayList<>();
            List<Double> dips = new ArrayList<>();
            List<Double> cals = new ArrayList<>();
            List<Double> trimps = new ArrayList<>();
            List<JSONObject> wList = new ArrayList<>();
            List<Double> sPres = new ArrayList<>();

            for (int i = 0; i < n; i++) {
                JSONObject s = sleeps.getJSONObject(i);
                String dt = s.optString("date", "");
                JSONObject w = wByDate.get(dt);
                wList.add(w);

                double sh = s.optDouble("sleep_h", 8.0);
                double durMin = sh * 60.0;
                double deep = s.optDouble("deep", 60.0);
                double rem = s.optDouble("rem", 0.0);
                double hrv = s.optDouble("hrv", 0.0);
                double rhr = s.optDouble("rhr", 0.0);

                hrvs.add(hrv > 0 ? hrv : null);
                rhrs.add(rhr > 0 ? rhr : null);
                slps.add(sh);
                deeps.add(durMin > 0 ? (deep / durMin * 100.0) : 0.0);
                rems.add(durMin > 0 ? (rem / durMin * 100.0) : 0.0);
                dips.add(s.optDouble("hr_dip", 13.0));
                cals.add(w != null ? (double) w.optInt("cal", 0) : 0.0);

                double sPre = (w != null && w.optDouble("stress_pre", -1.0) > 0)
                    ? w.optDouble("stress_pre")
                    : s.optDouble("day_stress", 30.0);
                sPres.add(sPre);

                if (w != null && rhr > 0) {
                    double hrr = clamp((w.optDouble("avg_hr", 110.0) - rhr) / Math.max(1.0, 198.0 - rhr), 0.1, 1.0);
                    trimps.add(w.optDouble("min", 60.0) * hrr);
                } else {
                    trimps.add(0.0);
                }
            }

            // EWMA ACWR 7d / 21d
            double a7 = 2.0 / 8.0, a21 = 2.0 / 22.0;
            double e7 = cals.get(0), e21 = cals.get(0);
            double acwr = 1.0;
            for (int i = 0; i < n; i++) {
                e7 = a7 * cals.get(i) + (1.0 - a7) * e7;
                e21 = a21 * cals.get(i) + (1.0 - a21) * e21;
                acwr = e21 > 40.0 ? (e7 / e21) : 1.0;
            }

            int i = n - 1;
            JSONObject d = sleeps.getJSONObject(i);
            double zHrv = rollingZ(hrvs, i, 28);
            double zRhr = rollingZ(rhrs, i, 28);
            double zSlp = rollingZ(slps, i, 28);
            double zDeep = rollingZ(deeps, i, 28);
            double zRem = rollingZ(rems, i, 28);
            double sPre = sPres.get(i);

            // 6. Anomaly Risk
            double acuteSig = Math.max(0.0, zRhr - zHrv - 0.5) * 14.0 + Math.max(0.0, sPre - 42.0) * 1.8;
            double chronicSig = Math.max(0.0, acwr - 1.25) * 45.0;
            double spo2 = d.optDouble("spo2", 98.0);
            double spo2Risk = Math.max(0.0, 95.0 - spo2) * 12.0;
            double anomRisk = clamp(6.0 + acuteSig + chronicSig + spo2Risk, 2.0, 95.0);

            // Separate Sleep duration cap vs systemic illness/HRV Bottleneck Cap
            double slpH = slps.get(i);
            double sleepCap = 100.0;
            if (slpH < 5.5) sleepCap = 45.0;
            else if (slpH <= 6.5) sleepCap = 58.0;
            // Prodromal Early Illness Lockout (Rule A: RHR+Stress, Rule B: 2/3 RHR>=1.0 + HRV falling 2d)
            int rhrHi3 = 0;
            for (int k = Math.max(0, i - 2); k <= i; k++) {
                if (rollingZ(rhrs, k, 28) >= 1.0) rhrHi3++;
            }
            boolean hrvFalling2 = (i >= 2 && hrvs.get(i) != null && hrvs.get(i - 1) != null && hrvs.get(i - 2) != null
                && hrvs.get(i) < hrvs.get(i - 1) && hrvs.get(i - 1) < hrvs.get(i - 2));
            boolean prodromeLock = (zRhr >= 1.2 && sPre >= 40.0) || (rhrHi3 >= 2 && hrvFalling2);
            double remEarly = d.optDouble("rem", 0.0);
            boolean earlyWatch = !prodromeLock && (zRhr >= 1.8 || (zRhr >= 1.5 && remEarly > 0 && remEarly < 70));
            if (prodromeLock && anomRisk < 42.0) anomRisk = 42.0;
            else if (earlyWatch && anomRisk < 32.0) anomRisk = 32.0;
            double cap = sleepCap;
            if (zHrv < -1.5 || anomRisk > 40.0 || prodromeLock) cap = Math.min(cap, prodromeLock ? 48.0 : 52.0);

            // 1. Sleep Efficiency & Arch (Deep 18-25%, REM 20-25%, personal HR Dip Z, oversleep >9.8h, 7d volatility)
            double prevCal = i > 0 ? cals.get(i - 1) : 0.0;
            double dynNeed = Math.min(9.0, 7.7 + 0.0010 * prevCal);
            double effSlpH = Math.min(slpH, 9.0);
            double oversleepPen = slpH > 9.8 ? clamp((slpH - 9.8) * 4.0 + 4.0, 4.0, 8.0) : 0.0;
            List<Double> slp7 = slps.subList(Math.max(0, i - 6), i + 1);
            double slpSd = slp7.size() >= 3 ? stdev(slp7) : 0.8;
            double volPen = slpSd > 1.3 ? Math.min(6.0, (slpSd - 1.3) * 4.0) : 0.0;
            double deepOptZ = clamp((deeps.get(i) - 21.5) / 5.0, -2.0, 2.0);
            double rem = d.optDouble("rem", 0.0);
            double remOptZ = rem > 0 ? clamp((rems.get(i) - 22.5) / 5.0, -2.0, 2.0) : 0.0;
            double dipZ = clamp(rollingZ(dips, i, 28), -2.0, 2.0);
            double sArch = rem > 0
                ? (67.0 + 9.0 * (effSlpH - dynNeed) + 5.0 * deepOptZ + 5.0 * remOptZ + 3.0 * dipZ - oversleepPen - volPen)
                : (67.0 + 11.0 * (effSlpH - dynNeed) + 6.0 * deepOptZ + 4.0 * dipZ - oversleepPen - volPen);
            sArch = clamp(Math.min(sArch, sleepCap), 10.0, 96.0);

            // 4. Recovery Efficiency (base 72.0)
            double prevLoadZ = (i > 0 && cals.get(i - 1) > 0) ? (cals.get(i - 1) - 400.0) / 250.0 : -0.5;
            double stressPen = Math.max(0.0, sPre - 38.0) * 1.4;
            double expReb = -0.35 * prevLoadZ + 0.30 * zSlp;
            double actReb = (zHrv - zRhr) * 0.6;
            double recEff = clamp(Math.min(72.0 + 11.0 * (actReb - expReb * 0.5) - stressPen, cap), 15.0, 96.0);

            // 5. Baseline Health Index
            List<Double> h7 = new ArrayList<>();
            List<Double> beds7 = new ArrayList<>();
            for (int k = Math.max(0, i - 6); k <= i; k++) {
                if (hrvs.get(k) != null) h7.add(hrvs.get(k));
                beds7.add(sleeps.getJSONObject(k).optDouble("bed_h", 24.0));
            }
            double hrvCv = 0.08;
            if (h7.size() >= 3) {
                double m7 = 0; for (double v : h7) m7 += v; m7 /= h7.size();
                if (m7 > 0) hrvCv = stdev(h7) / m7;
            }
            double bedSd = beds7.size() >= 3 ? stdev(beds7) : 0.8;
            double spo2Pen = spo2 < 96 ? (96.0 - spo2) * 6.0 : 0.0;
            double dayStPen = Math.max(0.0, d.optDouble("day_stress", 30.0) - 35.0) * 0.6;

            double st14Sum = 0; int st14Cnt = 0;
            for (int k = Math.max(0, i - 13); k <= i; k++) {
                st14Sum += sleeps.getJSONObject(k).optInt("steps", 0);
                st14Cnt++;
            }
            double avgSteps14 = st14Sum / Math.max(1, st14Cnt);
            double chronicLowNeat = avgSteps14 < 5000.0 ? Math.min(4.0, (5000.0 - avgSteps14) / 1000.0 * 1.5) : 0.0;
            double riskHealthPen = anomRisk > 30.0 ? (anomRisk - 30.0) * 0.6 : 0.0;
            double baseHealth = clamp(68.0 + 6.0 * (zHrv - zRhr) - 40.0 * (hrvCv - 0.07) - 2.5 * (bedSd - 0.8) - spo2Pen - dayStPen - chronicLowNeat - riskHealthPen, 15.0, 95.0);

            // 7. Anabolic Capacity
            double paraSum = 0; int paraCnt = 0;
            for (int k = Math.max(0, i - 6); k <= i; k++) {
                paraSum += (rollingZ(hrvs, k, 28) - rollingZ(rhrs, k, 28));
                paraCnt++;
            }
            double para7 = paraSum / Math.max(1, paraCnt);
            double slp3Sum = 0; int slp3Cnt = 0;
            for (int k = Math.max(0, i - 2); k <= i; k++) { slp3Sum += slps.get(k); slp3Cnt++; }
            double slp3 = slp3Sum / Math.max(1, slp3Cnt);
            double acwrPen = acwr > 1.35 ? (acwr - 1.35) * 25.0 : 0.0;
            int todaySteps = i > 0 ? sleeps.getJSONObject(i - 1).optInt("steps", 0) : d.optInt("steps", 0);
            double neatLimit = Math.min(13500.0, avgSteps14 + 3000.0);
            double neatPen = todaySteps > neatLimit ? Math.min(6.0, (todaySteps - neatLimit) / 1000.0 * 1.5) : 0.0;
            double anabolic = clamp(Math.min(67.0 + 7.0 * para7 + 7.0 * ((slp3 - 8.2) / 0.9) - acwrPen - neatPen - Math.max(0.0, sPre - 42.0) * 0.8, cap), 15.0, 95.0);

            // 2 & 3. Last workout Quality & Efficiency
            int lastWIdx = i;
            while (lastWIdx >= 0 && wList.get(lastWIdx) == null) lastWIdx--;
            double wQual = 67.0, wEff = 67.0, lastDrift = 0.0;
            if (lastWIdx >= 0) {
                JSONObject w = wList.get(lastWIdx);
                lastDrift = w.optDouble("drift", 0.0);
                List<Double> tHist = new ArrayList<>(), sHist = new ArrayList<>(), dHist = new ArrayList<>(), drHist = new ArrayList<>();
                for (int k = Math.max(0, lastWIdx - 28); k < lastWIdx; k++) {
                    if (trimps.get(k) > 0) tHist.add(trimps.get(k));
                    JSONObject wk = wList.get(k);
                    if (wk != null) {
                        sHist.add(wk.optDouble("sawtooth", 30.0));
                        dHist.add(wk.optInt("cal", 0) / Math.max(1.0, wk.optDouble("min", 60.0)));
                        drHist.add(wk.optDouble("drift", 0.0));
                    }
                }
                double zTrimp = 0;
                if (tHist.size() >= 3) {
                    double m = 0; for (double v : tHist) m += v; m /= tHist.size();
                    double sd = stdev(tHist); if (sd > 0) zTrimp = (trimps.get(lastWIdx) - m) / sd;
                }
                double zSaw = 0;
                if (sHist.size() >= 3) {
                    double m = 0; for (double v : sHist) m += v; m /= sHist.size();
                    double sd = stdev(sHist); if (sd > 0) zSaw = (w.optDouble("sawtooth", 30.0) - m) / sd;
                }
                double dens = w.optInt("cal", 0) / Math.max(1.0, w.optDouble("min", 60.0));
                double zDens = 0;
                if (dHist.size() >= 3) {
                    double m = 0; for (double v : dHist) m += v; m /= dHist.size();
                    double sd = stdev(dHist); if (sd > 0) zDens = (dens - m) / sd;
                }
                wQual = clamp(67.0 + 7.0 * zTrimp + 6.0 * zSaw + 5.0 * zDens, 15.0, 96.0);

                double zDrift = 0;
                if (drHist.size() >= 3) {
                    double m = 0; for (double v : drHist) m += v; m /= drHist.size();
                    double sd = stdev(drHist); if (sd > 0) zDrift = (lastDrift - m) / sd;
                }
                double nextBaseZ = 0.0;
                if (lastWIdx + 1 < n) nextBaseZ = (rollingZ(hrvs, lastWIdx + 1, 28) - rollingZ(rhrs, lastWIdx + 1, 28)) * 0.5;
                wEff = clamp(67.0 - 8.0 * zDrift + 6.0 * nextBaseZ, 15.0, 95.0);
            }

            double compRaw = (sArch + recEff + baseHealth + (100.0 - anomRisk) + anabolic) / 5.0 - Math.max(0.0, sPre - 42.0) * 0.8;
            int comp = (int) Math.round(clamp(Math.min(compRaw, cap), 10.0, 96.0));
            String verdict = prodromeLock ? "ЗАБОРОНА" : (earlyWatch ? "УВАГА: RHR↑" : (comp >= 80 ? "RIR 0–1" : (comp >= 60 ? "RIR 2" : "Відпочинок")));

            int m1 = (int) Math.round(sArch);
            int m2 = (int) Math.round(wQual);
            int m3 = (int) Math.round(wEff);
            int m4 = (int) Math.round(recEff);
            int m5 = (int) Math.round(baseHealth);
            int m6 = (int) Math.round(anomRisk);
            int m7 = (int) Math.round(anabolic);
            int driftInt = (int) Math.round(lastDrift);

            String riskLabel = prodromeLock ? "Prodrome" : (earlyWatch ? "Early Watch" : (anomRisk <= 15.0 ? "Normal" : (acuteSig >= chronicSig && (zRhr > 0.8 || zHrv < -1.0 || spo2Risk > 0) ? "Acute Risk" : "Overtrain")));
            String acwrNote = acwr < 0.80 ? "Мало стимулу" : (acwr > 1.35 ? "Перегруз" : "Оптимум");
            String sleepNote = slpH > 9.8 ? "Пересип" : (slpH < 6.5 ? "Недосип" : "");
            JSONObject snap = new JSONObject();
            snap.put("file_last_modified", data.optLong("file_last_modified", System.currentTimeMillis()));
            snap.put("readiness_val", comp);
            snap.put("readiness_str", comp + "%");
            snap.put("verdict_str", verdict);
            snap.put("sleep_pct", m1);
            snap.put("rec_pct", m4);
            snap.put("health_pct", m5);
            snap.put("risk_pct", m6);
            snap.put("anab_pct", m7);
            snap.put("sess_pct", (m2 + m3) / 2);
            snap.put("sleep_h", String.format(Locale.US, "%.1f", slpH));
            snap.put("deep_m", (int) Math.round(d.optDouble("deep", 0)));
            snap.put("rem_m", (int) Math.round(rem));
            snap.put("dip_pct", (int) Math.round(d.optDouble("hr_dip", 0)));
            snap.put("sleep_note", sleepNote);
            snap.put("hrv", (int) Math.round(d.optDouble("hrv", 0)));
            snap.put("rhr", (int) Math.round(d.optDouble("rhr", 0)));
            snap.put("stress", (int) Math.round(sPre));
            snap.put("acwr", String.format(Locale.US, "%.2f", acwr));
            snap.put("acwr_note", acwrNote);
            snap.put("steps_prev", todaySteps);
            snap.put("spo2", (int) Math.round(spo2));
            snap.put("hrv_cv", (int) Math.round(hrvCv * 100.0));
            snap.put("risk_label", riskLabel);
            snap.put("last_q", m2);
            snap.put("last_sfr", m3);
            snap.put("last_drift", driftInt);
            // Backward-compatible strings for parity checks
            snap.put("sleep_str", "Сон " + m1 + "%");
            snap.put("rec_str", "Відн. " + m4 + "%");
            snap.put("health_str", "Здор. " + m5 + "%");
            snap.put("risk_str", "Ризик " + m6 + "%");
            snap.put("anab_str", "Ресурси росту • " + m7 + "% • ACWR " + String.format(Locale.US, "%.2f", acwr) + (acwr < 0.80 ? " • Мало стимулу" : ""));
            snap.put("sess_str", "Остання сесія • Якість " + m2 + "% / SFR " + m3 + "% (Drift " + (driftInt >= 0 ? "+" : "") + driftInt + ")");
            return snap.toString();
        } catch (Throwable t) {
            return "";
        }
    }
}
