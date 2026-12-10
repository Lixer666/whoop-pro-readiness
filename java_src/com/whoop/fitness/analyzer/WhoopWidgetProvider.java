package com.whoop.fitness.analyzer;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.util.Log;
import android.widget.RemoteViews;
import org.json.JSONObject;

public class WhoopWidgetProvider extends AppWidgetProvider {
    public static final String ACTION_REFRESH = "com.whoop.fitness.analyzer.REFRESH_WIDGET";

    @Override
    public void onReceive(Context context, Intent intent) {
        super.onReceive(context, intent);
        if (intent != null && ACTION_REFRESH.equals(intent.getAction())) {
            StorageHelper.getBridgeDbJson();
            updateAllWidgets(context);
        }
    }

    @Override
    public void onUpdate(Context context, AppWidgetManager appWidgetManager, int[] appWidgetIds) {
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

    public static void updateAppWidget(Context context, AppWidgetManager mgr, int appWidgetId) {
        try {
            String pkg = context.getPackageName();
            RemoteViews views = new RemoteViews(pkg, resId(context, "widget_whoop_large", "layout"));

            Intent openIntent = new Intent(context, MainActivity.class);
            PendingIntent openPi = PendingIntent.getActivity(
                context, 0, openIntent, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
            );
            views.setOnClickPendingIntent(resId(context, "widget_root", "id"), openPi);

            Intent refreshIntent = new Intent(context, WhoopWidgetProvider.class);
            refreshIntent.setAction(ACTION_REFRESH);
            PendingIntent refreshPi = PendingIntent.getBroadcast(
                context, 0, refreshIntent, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
            );
            views.setOnClickPendingIntent(resId(context, "w_btn_refresh", "id"), refreshPi);

            String snap = StorageHelper.getPref(context, "widget_snapshot", "");
            if (snap != null && !snap.isEmpty()) {
                JSONObject j = new JSONObject(snap);
                views.setTextViewText(resId(context, "w_readiness", "id"), j.optString("readiness_str", "--%"));
                views.setTextViewText(resId(context, "w_verdict", "id"), j.optString("verdict_str", "RIR --"));
                views.setTextViewText(resId(context, "w_file_time", "id"), j.optString("file_time_str", "Файл: --"));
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
            Log.e("WhoopWidgetProvider", "updateAppWidget error", t);
        }
    }
}
