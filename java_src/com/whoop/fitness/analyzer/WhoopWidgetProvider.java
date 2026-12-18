package com.whoop.fitness.analyzer;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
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
        if (am != null) {
            am.cancel(getRefreshPendingIntent(context));
        }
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
        for (int id : ids) {
            updateAppWidget(context, mgr, id);
        }
    }

    private static int resId(Context ctx, String name, String defType) {
        return ctx.getResources().getIdentifier(name, defType, ctx.getPackageName());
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
        if (fileMs <= 0) return "Файл: --";
        SimpleDateFormat sdf = new SimpleDateFormat("dd.MM HH:mm", Locale.US);
        long ageMin = Math.max(0L, (System.currentTimeMillis() - fileMs) / 60000L);
        String ageStr = ageMin < 60 ? (ageMin + " хв тому") : ((ageMin / 60L) + " год тому");
        return "Файл: " + sdf.format(new Date(fileMs)) + " (" + ageStr + ")";
    }

    public static void updateAppWidget(Context context, AppWidgetManager mgr, int appWidgetId) {
        try {
            String pkg = context.getPackageName();
            RemoteViews views = new RemoteViews(pkg, resId(context, "widget_whoop_large", "layout"));

            Intent openIntent = new Intent(context, MainActivity.class);
            PendingIntent openPi = PendingIntent.getActivity(
                context, 100, openIntent, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
            );
            views.setOnClickPendingIntent(resId(context, "widget_root", "id"), openPi);
            views.setOnClickPendingIntent(resId(context, "w_btn_refresh", "id"), getRefreshPendingIntent(context));

            String snap = StorageHelper.getPref(context, "widget_snapshot", "");
            if (snap == null || snap.isEmpty()) {
                snap = StorageHelper.computeWidgetSnapshot(context);
            }
            if (snap != null && !snap.isEmpty()) {
                JSONObject j = new JSONObject(snap);
                long fMs = j.optLong("file_last_modified", 0L);
                String timeStr = fMs > 0 ? formatFileTime(fMs) : j.optString("file_time_str", "Файл: --");
                views.setTextViewText(resId(context, "w_readiness", "id"), j.optString("readiness_str", "--%"));
                views.setTextViewText(resId(context, "w_verdict", "id"), j.optString("verdict_str", "RIR --"));
                views.setTextViewText(resId(context, "w_file_time", "id"), timeStr);
                views.setTextViewText(resId(context, "w_sleep", "id"), j.optString("sleep_str", "Сон --%"));
                views.setTextViewText(resId(context, "w_rec", "id"), j.optString("rec_str", "Відн. --%"));
                views.setTextViewText(resId(context, "w_health", "id"), j.optString("health_str", "Здор. --%"));
                views.setTextViewText(resId(context, "w_risk", "id"), j.optString("risk_str", "Ризик --%"));
                views.setTextViewText(resId(context, "w_anab_label", "id"), j.optString("anab_str", "Ресурси росту"));
                views.setProgressBar(resId(context, "w_anab_bar", "id"), 100, j.optInt("anab_pct", 0), false);
                views.setTextViewText(resId(context, "w_sess_label", "id"), j.optString("sess_str", "Остання сесія"));
                views.setProgressBar(resId(context, "w_sess_bar", "id"), 100, j.optInt("sess_pct", 0), false);
            }
            mgr.updateAppWidget(appWidgetId, views);
        } catch (Throwable t) {
            Log.e(TAG, "updateAppWidget error", t);
        }
    }
}
