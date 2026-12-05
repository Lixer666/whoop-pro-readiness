package com.whoop.fitness.analyzer;

import android.content.Context;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.os.Environment;
import java.io.File;

public class StorageHelper {
    private static String sFoundDbPath = "";
    private static long sFileLastModified = 0L;

    public static String getFoundDbPath() {
        return sFoundDbPath;
    }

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
        } catch (Exception e) {
            return null;
        }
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
            if (db != null) {
                try { db.close(); } catch (Exception ignored) {}
            }
        }
    }

    private static int queryInt(SQLiteDatabase db, String sql, int defVal) {
        Cursor c = null;
        try {
            c = db.rawQuery(sql, null);
            if (c != null && c.moveToFirst()) return c.getInt(0);
        } catch (Exception ignored) {
        } finally {
            if (c != null) c.close();
        }
        return defVal;
    }

    private static long queryLong(SQLiteDatabase db, String sql, long defVal) {
        Cursor c = null;
        try {
            c = db.rawQuery(sql, null);
            if (c != null && c.moveToFirst()) return c.getLong(0);
        } catch (Exception ignored) {
        } finally {
            if (c != null) c.close();
        }
        return defVal;
    }

    private static String extractMetrics(SQLiteDatabase db) {
        int battery = queryInt(db, "SELECT LEVEL FROM BATTERY_LEVEL ORDER BY TIMESTAMP DESC LIMIT 1", 44);
        int sleepScore = 86, deepSleep = 64, rhr = 55, hrv = 75;
        long bedTime = 0, riseTime = 0;
        Cursor cs = db.rawQuery("SELECT SLEEP_SCORE, DEEP_PART, BED_TIME, RISING_TIME, AVG_HEART_RATE, AVG_HRV FROM HUAWEI_SLEEP_STATS_SAMPLE ORDER BY BED_TIME DESC LIMIT 1", null);
        if (cs != null) {
            if (cs.moveToFirst()) {
                sleepScore = cs.getInt(0);
                deepSleep = cs.getInt(1);
                bedTime = cs.getLong(2);
                riseTime = cs.getLong(3);
                rhr = cs.getInt(4);
                hrv = cs.getInt(5);
            }
            cs.close();
        }
        int totalWorkouts = queryInt(db, "SELECT COUNT(*) FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE", 0);
        int lastCal = 0, lastMin = 0;
        Cursor cw = db.rawQuery("SELECT CALORIES, TOTAL_TIME FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE ORDER BY START_TIMESTAMP DESC LIMIT 1", null);
        if (cw != null) {
            if (cw.moveToFirst()) {
                lastCal = cw.getInt(0);
                lastMin = cw.getInt(1) / 60;
            }
            cw.close();
        }
        int sleepTotalMin = (int) ((riseTime - bedTime) / 60000L);
        int sleepHrs = Math.max(0, sleepTotalMin / 60);
        int sleepMins = Math.max(0, sleepTotalMin % 60);

        StringBuilder sb = new StringBuilder();
        sb.append("{\"battery\":").append(battery)
          .append(",\"sleep_score\":").append(sleepScore)
          .append(",\"deep_sleep\":").append(deepSleep)
          .append(",\"sleep_hrs\":").append(sleepHrs)
          .append(",\"sleep_mins\":").append(sleepMins)
          .append(",\"rhr\":").append(rhr)
          .append(",\"hrv\":").append(hrv)
          .append(",\"last_workout_cal\":").append(lastCal)
          .append(",\"last_workout_min\":").append(lastMin)
          .append(",\"total_workouts\":").append(totalWorkouts)
          .append(",\"file_last_modified\":").append(sFileLastModified);

        sb.append(",\"steps\":").append(queryInt(db, "SELECT COALESCE(SUM(STEPS), 0) FROM HUAWEI_ACTIVITY_SAMPLE WHERE STEPS > 0 AND TIMESTAMP >= (SELECT COALESCE(MAX(RISING_TIME)/1000, 0) FROM HUAWEI_SLEEP_STATS_SAMPLE)", 0));
        sb.append(",\"rem_sleep_min\":").append(queryInt(db, "SELECT COUNT(*) FROM HUAWEI_SLEEP_STAGE_SAMPLE WHERE STAGE = 3 AND TIMESTAMP >= (SELECT COALESCE(MAX(BED_TIME)/1000, 0) FROM HUAWEI_SLEEP_STATS_SAMPLE)", 0));
        sb.append(",\"spo2_avg\":").append(queryInt(db, "SELECT COALESCE(AVG_OXYGEN_SATURATION, 98) FROM HUAWEI_SLEEP_STATS_SAMPLE ORDER BY BED_TIME DESC LIMIT 1", 98));
        sb.append(",\"high_hr_min\":").append(queryInt(db, "SELECT COUNT(*) / 12 FROM HUAWEI_WORKOUT_DATA_SAMPLE WHERE HEART_RATE > 145 AND WORKOUT_ID = (SELECT WORKOUT_ID FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE WHERE TYPE = -116 ORDER BY START_TIMESTAMP DESC LIMIT 1)", 0));
        sb.append(",\"latest_record_ts\":").append(queryLong(db, "SELECT COALESCE(MAX(TIMESTAMP), 0) FROM HUAWEI_ACTIVITY_SAMPLE", 0L));

        // workouts[]
        sb.append(",\"workouts\":[");
        Cursor cws = db.rawQuery("SELECT START_TIMESTAMP, END_TIMESTAMP, CALORIES, TOTAL_TIME, TYPE, MIN_HEART_RATE_PEAK, MAX_HEART_RATE_PEAK FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE WHERE TYPE = -116 ORDER BY START_TIMESTAMP DESC LIMIT 20", null);
        if (cws != null) {
            int i = 0;
            while (cws.moveToNext()) {
                if (i++ > 0) sb.append(",");
                sb.append("{\"start\":").append(cws.getLong(0))
                  .append(",\"end\":").append(cws.getLong(1))
                  .append(",\"cal\":").append(cws.getInt(2))
                  .append(",\"min\":").append(cws.getInt(3) / 60)
                  .append(",\"type\":").append(cws.getInt(4))
                  .append(",\"min_hr\":").append(cws.getInt(5))
                  .append(",\"max_hr\":").append(cws.getInt(6)).append("}");
            }
            cws.close();
        }
        sb.append("]");

        // sleeps[]
        sb.append(",\"sleeps\":[");
        Cursor css = db.rawQuery("SELECT BED_TIME, RISING_TIME, SLEEP_SCORE, DEEP_PART, AVG_HEART_RATE, AVG_HRV FROM HUAWEI_SLEEP_STATS_SAMPLE ORDER BY BED_TIME DESC LIMIT 7", null);
        if (css != null) {
            int i = 0;
            while (css.moveToNext()) {
                if (i++ > 0) sb.append(",");
                sb.append("{\"bed\":").append(css.getLong(0))
                  .append(",\"rise\":").append(css.getLong(1))
                  .append(",\"score\":").append(css.getInt(2))
                  .append(",\"deep\":").append(css.getInt(3))
                  .append(",\"rhr\":").append(css.getInt(4))
                  .append(",\"hrv\":").append(css.getInt(5)).append("}");
            }
            css.close();
        }
        sb.append("]");

        // stresses[]
        sb.append(",\"stresses\":[");
        Cursor cst = db.rawQuery("SELECT TIMESTAMP, STRESS FROM HUAWEI_STRESS_SAMPLE ORDER BY TIMESTAMP DESC LIMIT 6", null);
        if (cst != null) {
            int i = 0;
            while (cst.moveToNext()) {
                if (i++ > 0) sb.append(",");
                sb.append("{\"ts\":").append(cst.getLong(0))
                  .append(",\"val\":").append(cst.getInt(1)).append("}");
            }
            cst.close();
        }
        sb.append("]}");
        return sb.toString();
    }
}
