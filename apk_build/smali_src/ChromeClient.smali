.class public Lcom/whoop/fitness/analyzer/ChromeClient;
.super Landroid/webkit/WebChromeClient;
.source "ChromeClient.java"

.field final activity:Lcom/whoop/fitness/analyzer/MainActivity;

.method public constructor <init>(Lcom/whoop/fitness/analyzer/MainActivity;)V
    .registers 2
    invoke-direct {p0}, Landroid/webkit/WebChromeClient;-><init>()V
    iput-object p1, p0, Lcom/whoop/fitness/analyzer/ChromeClient;->activity:Lcom/whoop/fitness/analyzer/MainActivity;
    return-void
.end method

.method public onShowFileChooser(Landroid/webkit/WebView;Landroid/webkit/ValueCallback;Landroid/webkit/WebChromeClient$FileChooserParams;)Z
    .registers 8
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "(",
            "Landroid/webkit/WebView;",
            "Landroid/webkit/ValueCallback<[Landroid/net/Uri;>;",
            "Landroid/webkit/WebChromeClient$FileChooserParams;",
            ")Z"
        }
    .end annotation

    iget-object v0, p0, Lcom/whoop/fitness/analyzer/ChromeClient;->activity:Lcom/whoop/fitness/analyzer/MainActivity;
    invoke-static {v0}, Lcom/whoop/fitness/analyzer/MainActivity;->access$000(Lcom/whoop/fitness/analyzer/MainActivity;)Landroid/webkit/ValueCallback;
    move-result-object v0
    if-eqz v0, :cond_13
    iget-object v0, p0, Lcom/whoop/fitness/analyzer/ChromeClient;->activity:Lcom/whoop/fitness/analyzer/MainActivity;
    invoke-static {v0}, Lcom/whoop/fitness/analyzer/MainActivity;->access$000(Lcom/whoop/fitness/analyzer/MainActivity;)Landroid/webkit/ValueCallback;
    move-result-object v0
    const/4 v1, 0x0
    invoke-interface {v0, v1}, Landroid/webkit/ValueCallback;->onReceiveValue(Ljava/lang/Object;)V
    :cond_13
    iget-object v0, p0, Lcom/whoop/fitness/analyzer/ChromeClient;->activity:Lcom/whoop/fitness/analyzer/MainActivity;
    invoke-static {v0, p2}, Lcom/whoop/fitness/analyzer/MainActivity;->access$002(Lcom/whoop/fitness/analyzer/MainActivity;Landroid/webkit/ValueCallback;)Landroid/webkit/ValueCallback;

    new-instance v0, Landroid/content/Intent;
    const-string v1, "android.intent.action.GET_CONTENT"
    invoke-direct {v0, v1}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    const-string v1, "android.intent.category.OPENABLE"
    invoke-virtual {v0, v1}, Landroid/content/Intent;->addCategory(Ljava/lang/String;)Landroid/content/Intent;
    const-string v1, "*/*"
    invoke-virtual {v0, v1}, Landroid/content/Intent;->setType(Ljava/lang/String;)Landroid/content/Intent;

    :try_start_27
    iget-object v1, p0, Lcom/whoop/fitness/analyzer/ChromeClient;->activity:Lcom/whoop/fitness/analyzer/MainActivity;
    const-string v2, "Виберіть базу Gadgetbridge.db"
    invoke-static {v0, v2}, Landroid/content/Intent;->createChooser(Landroid/content/Intent;Ljava/lang/CharSequence;)Landroid/content/Intent;
    move-result-object v2
    const/16 v3, 0x3e9
    invoke-virtual {v1, v2, v3}, Landroid/app/Activity;->startActivityForResult(Landroid/content/Intent;I)V
    :try_end_34
    .catch Ljava/lang/Exception; {:try_start_27 .. :try_end_34} :catch_37

    const/4 v1, 0x1
    return v1

    :catch_37
    move-exception v1
    iget-object v2, p0, Lcom/whoop/fitness/analyzer/ChromeClient;->activity:Lcom/whoop/fitness/analyzer/MainActivity;
    const/4 v3, 0x0
    invoke-static {v2, v3}, Lcom/whoop/fitness/analyzer/MainActivity;->access$002(Lcom/whoop/fitness/analyzer/MainActivity;Landroid/webkit/ValueCallback;)Landroid/webkit/ValueCallback;
    const/4 v2, 0x0
    return v2
.end method
