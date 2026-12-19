package com.whoop.fitness.analyzer;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.os.SystemClock;
import android.util.Log;
import android.widget.RemoteViews;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import org.json.JSONObject;

public class WhoopWidgetProvider extends AppWidgetProvider {
    public static final String ACTION_REFRESH = "com.whoop.fitness.analyzer.REFRESH_WIDGET";
    private static final String TAG = "WhoopWidget";

    @Override
    public void onEnabled(Context context) {
        super.onEnabled(context);
        scheduleAlarm(context);
    }

    @Override
    public void onDisabled(Context context) {
        super.onDisabled(context);
        AlarmManager am = (AlarmManager) context.getSystemService(Context.ALARM_SERVICE);
        if (am != null) am.cancel(getRefreshPendingIntent(context));
    }

    private static PendingIntent getRefreshPendingIntent(Context context) {
        Intent i = new Intent(context, WhoopWidgetProvider.class);
        i.setAction(ACTION_REFRESH);
        return PendingIntent.getBroadcast(
            context, 101, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
        );
    }

    private static void scheduleAlarm(Context context) {
        try {
            AlarmManager am = (AlarmManager) context.getSystemService(Context.ALARM_SERVICE);
            if (am != null) {
                long interval = 15L * 60L * 1000L;
                am.setInexactRepeating(
                    AlarmManager.ELAPSED_REALTIME,
                    SystemClock.elapsedRealtime() + interval,
                    interval,
                    getRefreshPendingIntent(context)
                );
            }
        } catch (Throwable t) {
            Log.e(TAG, "scheduleAlarm error", t);
        }
    }

    @Override
    public void onReceive(final Context context, Intent intent) {
        super.onReceive(context, intent);
        if (intent != null && ACTION_REFRESH.equals(intent.getAction())) {
            showRefreshingState(context);
            final PendingResult pr = goAsync();
            new Thread(new Runnable() {
                @Override
                public void run() {
                    try {
                        StorageHelper.computeWidgetSnapshot(context);
                        updateAllWidgets(context);
                        Log.i(TAG, "refresh_ok");
                    } catch (Throwable t) {
                        Log.e(TAG, "refresh_err", t);
                    } finally {
                        if (pr != null) pr.finish();
                    }
                }
            }).start();
        }
    }

    @Override
    public void onUpdate(Context context, AppWidgetManager appWidgetManager, int[] appWidgetIds) {
        scheduleAlarm(context);
        for (int id : appWidgetIds) {
            updateAppWidget(context, appWidgetManager, id);
        }
    }

    public static void updateAllWidgets(Context context) {
        AppWidgetManager mgr = AppWidgetManager.getInstance(context);
        int[] ids = mgr.getAppWidgetIds(new ComponentName(context, WhoopWidgetProvider.class));
        for (int id : ids) updateAppWidget(context, mgr, id);
    }

    private static int resId(Context ctx, String name, String defType) {
        return ctx.getResources().getIdentifier(name, defType, ctx.getPackageName());
    }

    private static int zoneColor(int pct, boolean isRisk) {
        if (isRisk) {
            if (pct > 40) return Color.parseColor("#EF4444");
            if (pct > 15) return Color.parseColor("#F59E0B");
            return Color.parseColor("#22C55E");
        }
        if (pct >= 80) return Color.parseColor("#22C55E");
        if (pct >= 60) return Color.parseColor("#F59E0B");
        return Color.parseColor("#EF4444");
    }

    private static void showRefreshingState(Context context) {
        try {
            AppWidgetManager mgr = AppWidgetManager.getInstance(context);
            int[] ids = mgr.getAppWidgetIds(new ComponentName(context, WhoopWidgetProvider.class));
            for (int id : ids) {
                RemoteViews views = new RemoteViews(context.getPackageName(), resId(context, "widget_whoop_large", "layout"));
                views.setTextViewText(resId(context, "w_file_time", "id"), "Оновлення...");
                mgr.partiallyUpdateAppWidget(id, views);
            }
        } catch (Throwable ignored) {}
    }

    private static String formatFileTime(long fileMs) {
        if (fileMs <= 0) return "--";
        SimpleDateFormat sdf = new SimpleDateFormat("dd.MM HH:mm", Locale.US);
        long ageMin = Math.max(0L, (System.currentTimeMillis() - fileMs) / 60000L);
        String ageStr = ageMin < 60 ? (ageMin + "хв") : ((ageMin / 60L) + "год");
        return sdf.format(new Date(fileMs)) + " · " + ageStr;
    }

    private static String fmtStepsShort(int steps) {
        if (steps >= 1000) return String.format(Locale.US, "%.1fk", steps / 1000.0);
        return String.valueOf(steps);
    }

    public static void updateAppWidget(Context context, AppWidgetManager mgr, int appWidgetId) {
        try {
            RemoteViews views = new RemoteViews(context.getPackageName(), resId(context, "widget_whoop_large", "layout"));
            Intent openIntent = new Intent(context, MainActivity.class);
            PendingIntent openPi = PendingIntent.getActivity(
                context, 100, openIntent, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
            );
            views.setOnClickPendingIntent(resId(context, "widget_root", "id"), openPi);
            views.setOnClickPendingIntent(resId(context, "w_btn_refresh", "id"), getRefreshPendingIntent(context));

            String snap = StorageHelper.getPref(context, "widget_snapshot", "");
            if (snap == null || snap.isEmpty()) snap = StorageHelper.computeWidgetSnapshot(context);
            if (snap != null && !snap.isEmpty()) {
                JSONObject j = new JSONObject(snap);
                int rVal = j.optInt("readiness_val", 0);
                int rCol = zoneColor(rVal, false);
                views.setTextViewText(resId(context, "w_readiness", "id"), String.valueOf(rVal));
                views.setTextColor(resId(context, "w_readiness", "id"), rCol);
                views.setTextViewText(resId(context, "w_verdict", "id"), j.optString("verdict_str", "RIR --"));
                views.setTextViewText(resId(context, "w_file_time", "id"), formatFileTime(j.optLong("file_last_modified", 0L)));

                int slp = j.optInt("sleep_pct", 0);
                views.setTextViewText(resId(context, "w_sleep_val", "id"), slp + "%");
                views.setTextColor(resId(context, "w_sleep_val", "id"), zoneColor(slp, false));
                views.setProgressBar(resId(context, "w_sleep_bar", "id"), 100, slp, false);
                views.setTextViewText(resId(context, "w_sleep_meta", "id"),
                    j.optString("sleep_h", "--") + "г · D" + j.optInt("deep_m", 0) + " R" + j.optInt("rem_m", 0) + " · Dip" + j.optInt("dip_pct", 0) + "%");

                int rec = j.optInt("rec_pct", 0);
                views.setTextViewText(resId(context, "w_rec_val", "id"), rec + "%");
                views.setTextColor(resId(context, "w_rec_val", "id"), zoneColor(rec, false));
                views.setProgressBar(resId(context, "w_rec_bar", "id"), 100, rec, false);
                views.setTextViewText(resId(context, "w_rec_meta", "id"),
                    "HRV " + j.optInt("hrv", 0) + " · RHR " + j.optInt("rhr", 0) + " · Стр " + j.optInt("stress", 0));

                int anab = j.optInt("anab_pct", 0);
                views.setTextViewText(resId(context, "w_anab_val", "id"), anab + "%");
                views.setTextColor(resId(context, "w_anab_val", "id"), zoneColor(anab, false));
                views.setProgressBar(resId(context, "w_anab_bar", "id"), 100, anab, false);
                views.setTextViewText(resId(context, "w_anab_meta", "id"),
                    "ACWR " + j.optString("acwr", "--") + " · " + fmtStepsShort(j.optInt("steps_prev", 0)) + " кр");

                int hlt = j.optInt("health_pct", 0);
                views.setTextViewText(resId(context, "w_health_val", "id"), hlt + "%");
                views.setTextColor(resId(context, "w_health_val", "id"), zoneColor(hlt, false));
                views.setProgressBar(resId(context, "w_health_bar", "id"), 100, hlt, false);
                views.setTextViewText(resId(context, "w_health_meta", "id"),
                    "SpO2 " + j.optInt("spo2", 98) + "% · CV " + j.optInt("hrv_cv", 0) + "%");

                int rsk = j.optInt("risk_pct", 0);
                views.setTextViewText(resId(context, "w_risk_val", "id"), rsk + "%");
                views.setTextColor(resId(context, "w_risk_val", "id"), zoneColor(rsk, true));
                views.setProgressBar(resId(context, "w_risk_bar", "id"), 100, rsk, false);
                views.setTextViewText(resId(context, "w_risk_meta", "id"),
                    j.optString("risk_label", "Normal") + " (≤15%)");

                int sess = j.optInt("sess_pct", 0);
                int q = j.optInt("last_q", 0);
                int sfr = j.optInt("last_sfr", 0);
                int drift = j.optInt("last_drift", 0);
                views.setTextViewText(resId(context, "w_sess_val", "id"), q + "/" + sfr);
                views.setTextColor(resId(context, "w_sess_val", "id"), zoneColor(sess, false));
                views.setProgressBar(resId(context, "w_sess_bar", "id"), 100, sess, false);
                views.setTextViewText(resId(context, "w_sess_meta", "id"),
                    "Drift " + (drift >= 0 ? "+" : "") + drift + " bpm");
            }
            mgr.updateAppWidget(appWidgetId, views);
        } catch (Throwable t) {
            Log.e(TAG, "updateAppWidget error", t);
        }
    }
}
