.class public Lcom/whoop/fitness/analyzer/BridgeInterface;
.super Ljava/lang/Object;
.source "BridgeInterface.java"

.field final activity:Landroid/app/Activity;
.field final webView:Landroid/webkit/WebView;

.method public constructor <init>(Landroid/app/Activity;Landroid/webkit/WebView;)V
    .registers 3
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Lcom/whoop/fitness/analyzer/BridgeInterface;->activity:Landroid/app/Activity;
    iput-object p2, p0, Lcom/whoop/fitness/analyzer/BridgeInterface;->webView:Landroid/webkit/WebView;
    return-void
.end method

.method public getBridgeDataJson()Ljava/lang/String;
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    invoke-static {}, Lcom/whoop/fitness/analyzer/StorageHelper;->getBridgeDbJson()Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public getDbPath()Ljava/lang/String;
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    invoke-static {}, Lcom/whoop/fitness/analyzer/StorageHelper;->getFoundDbPath()Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public refreshNow()Ljava/lang/String;
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    invoke-static {}, Lcom/whoop/fitness/analyzer/StorageHelper;->getBridgeDbJson()Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public saveSplitMap(Ljava/lang/String;)V
    .registers 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    iget-object v0, p0, Lcom/whoop/fitness/analyzer/BridgeInterface;->activity:Landroid/app/Activity;
    const-string v1, "workout_split_map"
    invoke-static {v0, v1, p1}, Lcom/whoop/fitness/analyzer/StorageHelper;->savePref(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public getSplitMap()Ljava/lang/String;
    .registers 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    iget-object v0, p0, Lcom/whoop/fitness/analyzer/BridgeInterface;->activity:Landroid/app/Activity;
    const-string v1, "workout_split_map"
    const-string v2, "{}"
    invoke-static {v0, v1, v2}, Lcom/whoop/fitness/analyzer/StorageHelper;->getPref(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public saveBodyProfile(Ljava/lang/String;)V
    .registers 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    iget-object v0, p0, Lcom/whoop/fitness/analyzer/BridgeInterface;->activity:Landroid/app/Activity;
    const-string v1, "body_profile"
    invoke-static {v0, v1, p1}, Lcom/whoop/fitness/analyzer/StorageHelper;->savePref(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public getBodyProfile()Ljava/lang/String;
    .registers 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    iget-object v0, p0, Lcom/whoop/fitness/analyzer/BridgeInterface;->activity:Landroid/app/Activity;
    const-string v1, "body_profile"
    const-string v2, ""
    invoke-static {v0, v1, v2}, Lcom/whoop/fitness/analyzer/StorageHelper;->getPref(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public updateWidgetSnapshot(Ljava/lang/String;)Ljava/lang/String;
    .registers 5
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_20} :catch_22

    :try_start_0
    iget-object v0, p0, Lcom/whoop/fitness/analyzer/BridgeInterface;->activity:Landroid/app/Activity;
    const-string v1, "widget_snapshot"
    invoke-static {v0, v1, p1}, Lcom/whoop/fitness/analyzer/StorageHelper;->savePref(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)V

    new-instance v1, Landroid/content/Intent;
    const-string v2, "com.whoop.fitness.analyzer.REFRESH_WIDGET"
    invoke-direct {v1, v2}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    const-class v2, Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;
    invoke-virtual {v1, v0, v2}, Landroid/content/Intent;->setClass(Landroid/content/Context;Ljava/lang/Class;)Landroid/content/Intent;
    invoke-virtual {v0, v1}, Landroid/app/Activity;->sendBroadcast(Landroid/content/Intent;)V
    const-string v0, "OK"
    return-object v0
    :try_end_20

    :catch_22
    move-exception v0
    new-instance v1, Ljava/lang/StringBuilder;
    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V
    const-string v2, "ERR: "
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v0}, Ljava/lang/Throwable;->toString()Ljava/lang/String;
    move-result-object v0
    invoke-virtual {v1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method


.method public installApkFromUrl(Ljava/lang/String;)V
    .registers 5
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    iget-object v0, p0, Lcom/whoop/fitness/analyzer/BridgeInterface;->activity:Landroid/app/Activity;
    iget-object v1, p0, Lcom/whoop/fitness/analyzer/BridgeInterface;->webView:Landroid/webkit/WebView;
    new-instance v2, Lcom/whoop/fitness/analyzer/UpdateInstaller;
    invoke-direct {v2, v0, v1, p1}, Lcom/whoop/fitness/analyzer/UpdateInstaller;-><init>(Landroid/app/Activity;Landroid/webkit/WebView;Ljava/lang/String;)V
    new-instance v0, Ljava/lang/Thread;
    invoke-direct {v0, v2}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;)V
    invoke-virtual {v0}, Ljava/lang/Thread;->start()V
    return-void
.end method
