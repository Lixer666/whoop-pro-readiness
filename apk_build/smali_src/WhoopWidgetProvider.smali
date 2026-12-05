.class public Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;
.super Landroid/appwidget/AppWidgetProvider;
.source "WhoopWidgetProvider.java"

.method public constructor <init>()V
    .registers 1
    invoke-direct {p0}, Landroid/appwidget/AppWidgetProvider;-><init>()V
    return-void
.end method

.method public onReceive(Landroid/content/Context;Landroid/content/Intent;)V
    .registers 6
    invoke-super {p0, p1, p2}, Landroid/appwidget/AppWidgetProvider;->onReceive(Landroid/content/Context;Landroid/content/Intent;)V
    if-eqz p2, :cond_done
    invoke-virtual {p2}, Landroid/content/Intent;->getAction()Ljava/lang/String;
    move-result-object v0
    const-string v1, "com.whoop.fitness.analyzer.REFRESH_WIDGET"
    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :cond_done

    invoke-static {}, Lcom/whoop/fitness/analyzer/StorageHelper;->getBridgeDbJson()Ljava/lang/String;
    invoke-static {p1}, Landroid/appwidget/AppWidgetManager;->getInstance(Landroid/content/Context;)Landroid/appwidget/AppWidgetManager;
    move-result-object v0
    new-instance v1, Landroid/content/ComponentName;
    const-class v2, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;
    invoke-direct {v1, p1, v2}, Landroid/content/ComponentName;-><init>(Landroid/content/Context;Ljava/lang/Class;)V
    invoke-virtual {v0, v1}, Landroid/appwidget/AppWidgetManager;->getAppWidgetIds(Landroid/content/ComponentName;)[I
    move-result-object v1
    invoke-virtual {p0, p1, v0, v1}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->onUpdate(Landroid/content/Context;Landroid/appwidget/AppWidgetManager;[I)V

    :cond_done
    return-void
.end method

.method public onUpdate(Landroid/content/Context;Landroid/appwidget/AppWidgetManager;[I)V
    .registers 7
    array-length v0, p3
    const/4 v1, 0x0
    :goto_2
    if-ge v1, v0, :cond_e
    aget v2, p3, v1
    invoke-static {p1, p2, v2}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->updateAppWidget(Landroid/content/Context;Landroid/appwidget/AppWidgetManager;I)V
    add-int/lit8 v1, v1, 0x1
    goto :goto_2
    :cond_e
    return-void
.end method

.method private static id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    .registers 5
    invoke-virtual {p0}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {p0}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v1
    invoke-virtual {v0, p1, p2, v1}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    return v0
.end method

.method public static updateAppWidget(Landroid/content/Context;Landroid/appwidget/AppWidgetManager;I)V
    .registers 14
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_b0} :catch_b2

    :try_start_0
    invoke-virtual {p0}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v0
    const-string v1, "widget_whoop_large"
    const-string v2, "layout"
    invoke-static {p0, v1, v2}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v1
    new-instance v2, Landroid/widget/RemoteViews;
    invoke-direct {v2, v0, v1}, Landroid/widget/RemoteViews;-><init>(Ljava/lang/String;I)V

    # Click root -> MainActivity
    new-instance v0, Landroid/content/Intent;
    const-class v1, Lcom/whoop/fitness/analyzer/MainActivity;
    invoke-direct {v0, p0, v1}, Landroid/content/Intent;-><init>(Landroid/content/Context;Ljava/lang/Class;)V
    const/4 v1, 0x0
    const/high16 v3, 0xc000000
    invoke-static {p0, v1, v0, v3}, Landroid/app/PendingIntent;->getActivity(Landroid/content/Context;ILandroid/content/Intent;I)Landroid/app/PendingIntent;
    move-result-object v0
    const-string v4, "widget_root"
    const-string v5, "id"
    invoke-static {p0, v4, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v4
    invoke-virtual {v2, v4, v0}, Landroid/widget/RemoteViews;->setOnClickPendingIntent(ILandroid/app/PendingIntent;)V

    # Click refresh -> broadcast
    new-instance v0, Landroid/content/Intent;
    const-string v4, "com.whoop.fitness.analyzer.REFRESH_WIDGET"
    invoke-direct {v0, v4}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    const-class v4, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;
    invoke-virtual {v0, p0, v4}, Landroid/content/Intent;->setClass(Landroid/content/Context;Ljava/lang/Class;)Landroid/content/Intent;
    invoke-static {p0, v1, v0, v3}, Landroid/app/PendingIntent;->getBroadcast(Landroid/content/Context;ILandroid/content/Intent;I)Landroid/app/PendingIntent;
    move-result-object v0
    const-string v1, "w_btn_refresh"
    invoke-static {p0, v1, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v1
    invoke-virtual {v2, v1, v0}, Landroid/widget/RemoteViews;->setOnClickPendingIntent(ILandroid/app/PendingIntent;)V

    # Read snapshot JSON
    const-string v0, "widget_snapshot"
    const-string v1, ""
    invoke-static {p0, v0, v1}, Lcom/whoop/fitness/analyzer/StorageHelper;->getPref(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    invoke-virtual {v0}, Ljava/lang/String;->length()I
    move-result v1
    if-lez v1, :cond_push

    new-instance v1, Lorg/json/JSONObject;
    invoke-direct {v1, v0}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V

    const-string v0, "w_readiness"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "readiness_str"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_file_time"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "file_time_str"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_cns"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "cns_str"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_sleep"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "sleep_str"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_stress"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "stress_str"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_steps"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "steps_str"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_pull_label"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "pull_str"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_pull_bar"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "pull_pct"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optInt(Ljava/lang/String;)I
    move-result v3
    const/16 v4, 0x64
    const/4 v6, 0x0
    invoke-virtual {v2, v0, v4, v3, v6}, Landroid/widget/RemoteViews;->setProgressBar(IIIZ)V

    const-string v0, "w_push_label"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "push_str"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_push_bar"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "push_pct"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optInt(Ljava/lang/String;)I
    move-result v3
    invoke-virtual {v2, v0, v4, v3, v6}, Landroid/widget/RemoteViews;->setProgressBar(IIIZ)V

    const-string v0, "w_legs_label"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "legs_str"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_legs_bar"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "legs_pct"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optInt(Ljava/lang/String;)I
    move-result v3
    invoke-virtual {v2, v0, v4, v3, v6}, Landroid/widget/RemoteViews;->setProgressBar(IIIZ)V

    const-string v0, "w_plan"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "plan_str"
    invoke-virtual {v1, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    :cond_push
    invoke-virtual {v0}, Ljava/lang/String;->length()I
    move-result v1
    if-gtz v1, :cond_done_update

    invoke-static {}, Lcom/whoop/fitness/analyzer/StorageHelper;->getBridgeDbJson()Ljava/lang/String;
    move-result-object v0
    invoke-virtual {v0}, Ljava/lang/String;->length()I
    move-result v1
    if-lez v1, :cond_done_update

    new-instance v1, Lorg/json/JSONObject;
    invoke-direct {v1, v0}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V

    const-string v0, "w_sleep"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    new-instance v3, Ljava/lang/StringBuilder;
    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V
    const-string v4, "Сон "
    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v4, "sleep_hrs"
    invoke-virtual {v1, v4}, Lorg/json/JSONObject;->optInt(Ljava/lang/String;)I
    move-result v4
    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v4, "г"
    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_steps"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    new-instance v3, Ljava/lang/StringBuilder;
    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V
    const-string v4, "Кроки "
    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v4, "steps"
    invoke-virtual {v1, v4}, Lorg/json/JSONObject;->optInt(Ljava/lang/String;)I
    move-result v4
    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    const-string v0, "w_plan"
    invoke-static {p0, v0, v5}, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    const-string v3, "БД зчитана • Натисніть для деталей"
    invoke-virtual {v2, v0, v3}, Landroid/widget/RemoteViews;->setTextViewText(ILjava/lang/CharSequence;)V

    :cond_done_update
    invoke-virtual {p1, p2, v2}, Landroid/appwidget/AppWidgetManager;->updateAppWidget(ILandroid/widget/RemoteViews;)V
    :try_end_b0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_b0} :catch_b2

    :catch_b2
    return-void
.end method
