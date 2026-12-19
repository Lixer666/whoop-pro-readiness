package com.whoop.fitness.analyzer;

import android.content.Context;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.os.Environment;
import java.io.File;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Date;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

public class StorageHelper {
    private static String sFoundDbPath = "";
    private static long sFileLastModified = 0L;

    public static String getFoundDbPath() { return sFoundDbPath; }

    public static void savePref(Context ctx, String key, String val) {
        if (ctx == null) return;
        SharedPreferences prefs = ctx.getSharedPreferences("whoop_prefs", Context.MODE_PRIVATE);
        prefs.edit().putString(key, val).apply();
    }

    public static String getPref(Context ctx, String key, String defVal) {
        if (ctx == null) return defVal;
        SharedPreferences prefs = ctx.getSharedPreferences("whoop_prefs", Context.MODE_PRIVATE);
        return prefs.getString(key, defVal);
    }

    public static File findLatestDbFile() {
        try {
            File ext = Environment.getExternalStorageDirectory();
            File[] dirs = new File[] {
                new File(ext, "bridge"),
                new File(ext, "Download/bridge"),
                new File(ext, "Download"),
                new File(ext, "Documents/Gadgetbridge")
            };
            File best = null;
            long bestTime = -1L;
            for (File d : dirs) {
                if (d == null || !d.exists()) continue;
                File[] files = d.listFiles();
                if (files == null) continue;
                for (File f : files) {
                    if (f.isFile() && f.getName().toLowerCase().endsWith(".db")) {
                        if (f.lastModified() > bestTime) {
                            bestTime = f.lastModified();
                            best = f;
                        }
                    }
                }
            }
            return best;
        } catch (Exception e) { return null; }
    }

    public static String getBridgeDbJson() {
        SQLiteDatabase db = null;
        try {
            File f = findLatestDbFile();
            if (f == null || !f.exists()) return "";
            sFileLastModified = f.lastModified();
            sFoundDbPath = f.getAbsolutePath();
            db = SQLiteDatabase.openDatabase(sFoundDbPath, null, SQLiteDatabase.OPEN_READONLY);
            return extractMetrics(db);
        } catch (Exception e) {
            return "{\"error\":\"" + String.valueOf(e.getMessage()).replace("\"", "'") + "\"}";
        } finally {
            if (db != null) { try { db.close(); } catch (Exception ignored) {} }
        }
    }

    private static double percentile(List<Integer> sorted, double p) {
        if (sorted.isEmpty()) return 0.0;
        double k = (sorted.size() - 1) * (p / 100.0);
        int f = (int) Math.floor(k);
        int c = (int) Math.ceil(k);
        if (f == c) return sorted.get(f);
        return sorted.get(f) * (c - k) + sorted.get(c) * (k - f);
    }

    private static String extractMetrics(SQLiteDatabase db) {
        SimpleDateFormat df = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
        StringBuilder sb = new StringBuilder();
        sb.append("{\"file_last_modified\":").append(sFileLastModified);

        // 1. sleeps_30d (valid BED_TIME > 0, chronological ASC)
        List<String> sleepJsons = new ArrayList<>();
        Map<String, Long> dateRangeStart = new HashMap<>();
        Cursor cs = db.rawQuery(
            "SELECT BED_TIME, RISING_TIME, SLEEP_SCORE, DEEP_PART, AVG_HEART_RATE, AVG_HRV, COALESCE(AVG_OXYGEN_SATURATION, 98) " +
            "FROM HUAWEI_SLEEP_STATS_SAMPLE WHERE BED_TIME > 0 AND RISING_TIME > BED_TIME ORDER BY BED_TIME DESC LIMIT 30", null);
        if (cs != null) {
            while (cs.moveToNext()) {
                long bedMs = cs.getLong(0);
                long riseMs = cs.getLong(1);
                long bS = bedMs / 1000L;
                long rS = riseMs / 1000L;
                double durMin = (rS - bS) / 60.0;
                int score = cs.getInt(2);
                int deep = cs.getInt(3);
                int rhr = cs.getInt(4);
                int hrv = cs.getInt(5);
                int spo2 = cs.getInt(6);

                // Deep (STAGE=2) & REM (STAGE=3) minutes using MILLISECONDS (bedMs, riseMs)
                int rem = 0;
                int stageDeep = 0;
                Cursor cr = db.rawQuery("SELECT STAGE, COUNT(*) FROM HUAWEI_SLEEP_STAGE_SAMPLE WHERE STAGE IN (2,3) AND TIMESTAMP BETWEEN ? AND ? GROUP BY STAGE",
                    new String[]{String.valueOf(bedMs), String.valueOf(riseMs)});
                if (cr != null) {
                    while (cr.moveToNext()) {
                        int stCode = cr.getInt(0);
                        int cnt = cr.getInt(1);
                        if (stCode == 2) stageDeep = cnt;
                        else if (stCode == 3) rem = cnt;
                    }
                    cr.close();
                }
                if (stageDeep > 0) deep = stageDeep;

                // HR Dip & Nadir from HUAWEI_ACTIVITY_SAMPLE
                List<Integer> sleepHrs = new ArrayList<>();
                double nadirPct = 50.0;
                Cursor ch = db.rawQuery("SELECT TIMESTAMP, HEART_RATE FROM HUAWEI_ACTIVITY_SAMPLE WHERE TIMESTAMP BETWEEN ? AND ? AND HEART_RATE > 30 AND HEART_RATE < 220 ORDER BY TIMESTAMP",
                    new String[]{String.valueOf(bS), String.valueOf(rS)});
                int minHr = 999;
                long minTs = bS;
                if (ch != null) {
                    while (ch.moveToNext()) {
                        long ts = ch.getLong(0);
                        int hr = ch.getInt(1);
                        sleepHrs.add(hr);
                        if (hr < minHr) { minHr = hr; minTs = ts; }
                    }
                    ch.close();
                }
                if (rS > bS && minHr < 999) nadirPct = ((minTs - bS) * 100.0) / (rS - bS);

                List<Integer> dayHrs = new ArrayList<>();
                Cursor cdh = db.rawQuery(
                    "SELECT HEART_RATE FROM HUAWEI_ACTIVITY_SAMPLE a WHERE a.TIMESTAMP BETWEEN ? AND ? " +
                    "AND a.HEART_RATE > 40 AND a.HEART_RATE < 140 AND (a.STEPS <= 0 OR a.STEPS IS NULL) " +
                    "AND NOT EXISTS (SELECT 1 FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE w WHERE a.TIMESTAMP BETWEEN w.START_TIMESTAMP AND w.END_TIMESTAMP)",
                    new String[]{String.valueOf(bS - 12 * 3600L), String.valueOf(bS)});
                if (cdh != null) {
                    while (cdh.moveToNext()) dayHrs.add(cdh.getInt(0));
                    cdh.close();
                }
                double hrDip = 13.0;
                if (dayHrs.size() >= 5 && sleepHrs.size() >= 5) {
                    Collections.sort(dayHrs);
                    Collections.sort(sleepHrs);
                    double mDay = percentile(dayHrs, 25);
                    double mSlp = percentile(sleepHrs, 50);
                    if (mDay > 0) hrDip = (mDay - mSlp) / mDay * 100.0;
                }

                String dateStr = df.format(new Date(riseMs));
                Date bedDt = new Date(bedMs);
                double bedH = bedDt.getHours() + bedDt.getMinutes() / 60.0;
                if (bedH < 12.0) bedH += 24.0;

                // Steps & day stress for this date
                long dayStartS = (riseMs / 1000L) - ((new Date(riseMs).getHours() * 3600L) + (new Date(riseMs).getMinutes() * 60L));
                long dayEndS = dayStartS + 86400L;
                dateRangeStart.put(dateStr, dayStartS);

                int steps = 0;
                Cursor cst = db.rawQuery("SELECT COALESCE(SUM(STEPS), 0) FROM HUAWEI_ACTIVITY_SAMPLE WHERE STEPS > 0 AND TIMESTAMP BETWEEN ? AND ?",
                    new String[]{String.valueOf(dayStartS), String.valueOf(dayEndS)});
                if (cst != null) { if (cst.moveToFirst()) steps = cst.getInt(0); cst.close(); }

                List<Integer> stVals = new ArrayList<>();
                Cursor cstr = db.rawQuery("SELECT STRESS FROM HUAWEI_STRESS_SAMPLE WHERE TIMESTAMP BETWEEN ? AND ? AND STRESS > 0",
                    new String[]{String.valueOf(dayStartS * 1000L), String.valueOf(dayEndS * 1000L)});
                if (cstr != null) {
                    while (cstr.moveToNext()) stVals.add(cstr.getInt(0));
                    cstr.close();
                }
                double dayStress = 30.0, stressP90 = 30.0;
                if (!stVals.isEmpty()) {
                    double sum = 0;
                    for (int v : stVals) sum += v;
                    dayStress = sum / stVals.size();
                    Collections.sort(stVals);
                    stressP90 = percentile(stVals, 90);
                }

                StringBuilder sj = new StringBuilder();
                sj.append("{\"date\":\"").append(dateStr).append("\"")
                  .append(",\"sleep_h\":").append(String.format(Locale.US, "%.2f", durMin / 60.0))
                  .append(",\"bed_h\":").append(String.format(Locale.US, "%.2f", bedH))
                  .append(",\"score\":").append(score)
                  .append(",\"deep\":").append(deep)
                  .append(",\"rem\":").append(rem)
                  .append(",\"rhr\":").append(rhr)
                  .append(",\"hrv\":").append(hrv)
                  .append(",\"spo2\":").append(spo2)
                  .append(",\"hr_dip\":").append(String.format(Locale.US, "%.1f", hrDip))
                  .append(",\"hr_nadir_pct\":").append(String.format(Locale.US, "%.0f", nadirPct))
                  .append(",\"steps\":").append(steps)
                  .append(",\"day_stress\":").append(String.format(Locale.US, "%.1f", dayStress))
                  .append(",\"stress_p90\":").append(String.format(Locale.US, "%.1f", stressP90))
                  .append("}");
                sleepJsons.add(sj.toString());
            }
            cs.close();
        }
        Collections.reverse(sleepJsons);
        sb.append(",\"sleeps_30d\":[");
        for (int i = 0; i < sleepJsons.size(); i++) {
            if (i > 0) sb.append(",");
            sb.append(sleepJsons.get(i));
        }
        sb.append("]");

        // 2. workouts_30d (TYPE = -116, last 30)
        List<String> wJsons = new ArrayList<>();
        Cursor cw = db.rawQuery(
            "SELECT WORKOUT_ID, START_TIMESTAMP, END_TIMESTAMP, CALORIES, TOTAL_TIME FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE WHERE TYPE = -116 ORDER BY START_TIMESTAMP DESC LIMIT 30", null);
        if (cw != null) {
            while (cw.moveToNext()) {
                long wid = cw.getLong(0);
                long stS = cw.getLong(1);
                long enS = cw.getLong(2);
                int cal = cw.getInt(3);
                double durMin = cw.getInt(4) / 60.0;
                String dStr = df.format(new Date(stS * 1000L));

                List<Integer> whr = new ArrayList<>();
                Cursor cwd = db.rawQuery("SELECT HEART_RATE FROM HUAWEI_WORKOUT_DATA_SAMPLE WHERE WORKOUT_ID = ? AND HEART_RATE > 30 ORDER BY TIMESTAMP",
                    new String[]{String.valueOf(wid)});
                if (cwd != null) {
                    while (cwd.moveToNext()) whr.add(cwd.getInt(0));
                    cwd.close();
                }
                double avgHr = 110.0, sawtooth = 30.0, drift = 0.0;
                if (!whr.isEmpty()) {
                    double sum = 0;
                    for (int h : whr) sum += h;
                    avgHr = sum / whr.size();
                    if (whr.size() >= 40) {
                        double sawSum = 0; int sawCnt = 0;
                        for (int k = 0; k + 12 <= whr.size(); k += 36) {
                            int endK = Math.min(k + 36, whr.size());
                            int mn = 999, mx = 0;
                            for (int j = k; j < endK; j++) {
                                int h = whr.get(j);
                                if (h < mn) mn = h;
                                if (h > mx) mx = h;
                            }
                            sawSum += (mx - mn); sawCnt++;
                        }
                        if (sawCnt > 0) sawtooth = sawSum / sawCnt;
                        int mid = whr.size() / 2;
                        List<Integer> h1 = new ArrayList<>(whr.subList(0, mid));
                        List<Integer> h2 = new ArrayList<>(whr.subList(mid, whr.size()));
                        Collections.sort(h1);
                        Collections.sort(h2);
                        drift = percentile(h2, 25) - percentile(h1, 25);
                    }
                }
                // Pre-workout 3h stress
                double stressPre = -1.0;
                Cursor cpre = db.rawQuery("SELECT AVG(STRESS) FROM HUAWEI_STRESS_SAMPLE WHERE STRESS > 0 AND TIMESTAMP BETWEEN ? AND ?",
                    new String[]{String.valueOf((stS - 3 * 3600L) * 1000L), String.valueOf(stS * 1000L)});
                if (cpre != null) {
                    if (cpre.moveToFirst() && !cpre.isNull(0)) stressPre = cpre.getDouble(0);
                    cpre.close();
                }

                StringBuilder wj = new StringBuilder();
                wj.append("{\"date\":\"").append(dStr).append("\"")
                  .append(",\"start\":").append(stS)
                  .append(",\"end\":").append(enS)
                  .append(",\"cal\":").append(cal)
                  .append(",\"min\":").append(String.format(Locale.US, "%.1f", durMin))
                  .append(",\"avg_hr\":").append(String.format(Locale.US, "%.1f", avgHr))
                  .append(",\"sawtooth\":").append(String.format(Locale.US, "%.1f", sawtooth))
                  .append(",\"drift\":").append(String.format(Locale.US, "%.1f", drift))
                  .append(",\"stress_pre\":").append(String.format(Locale.US, "%.1f", stressPre))
                  .append("}");
                wJsons.add(wj.toString());
            }
            cw.close();
        }
        Collections.reverse(wJsons);
        sb.append(",\"workouts_30d\":[");
        for (int i = 0; i < wJsons.size(); i++) {
            if (i > 0) sb.append(",");
            sb.append(wJsons.get(i));
        }
        sb.append("]}");
        return sb.toString();
    }

    public static String computeWidgetSnapshot(Context ctx) {
        String raw = getBridgeDbJson();
        String snap = MetricsEngine.computeSnapshot(raw);
        if (snap != null && !snap.isEmpty() && ctx != null) {
            savePref(ctx, "widget_snapshot", snap);
        }
        return snap;
    }

}
