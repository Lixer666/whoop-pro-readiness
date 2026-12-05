.class public Lcom/whoop/fitness/analyzer/UpdateInstaller;
.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;

.field final activity:Landroid/app/Activity;
.field final webView:Landroid/webkit/WebView;
.field final url:Ljava/lang/String;

.method public constructor <init>(Landroid/app/Activity;Landroid/webkit/WebView;Ljava/lang/String;)V
    .registers 4
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Lcom/whoop/fitness/analyzer/UpdateInstaller;->activity:Landroid/app/Activity;
    iput-object p2, p0, Lcom/whoop/fitness/analyzer/UpdateInstaller;->webView:Landroid/webkit/WebView;
    iput-object p3, p0, Lcom/whoop/fitness/analyzer/UpdateInstaller;->url:Ljava/lang/String;
    return-void
.end method

.method private postStatus(Ljava/lang/String;)V
    .registers 5
    new-instance v0, Ljava/lang/StringBuilder;
    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V
    const-string v1, "window.onUpdateStatus && window.onUpdateStatus('"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v1, "'"
    const-string v2, ""
    invoke-virtual {p1, v1, v2}, Ljava/lang/String;->replace(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)Ljava/lang/String;
    move-result-object v1
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v1, "')"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0
    new-instance v1, Lcom/whoop/fitness/analyzer/UpdateStatusRunnable;
    iget-object v2, p0, Lcom/whoop/fitness/analyzer/UpdateInstaller;->webView:Landroid/webkit/WebView;
    invoke-direct {v1, v2, v0}, Lcom/whoop/fitness/analyzer/UpdateStatusRunnable;-><init>(Landroid/webkit/WebView;Ljava/lang/String;)V
    iget-object v0, p0, Lcom/whoop/fitness/analyzer/UpdateInstaller;->activity:Landroid/app/Activity;
    invoke-virtual {v0, v1}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V
    return-void
.end method

.method public run()V
    .registers 13
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_100} :catch_err

    :try_start_0
    # 1. Check canRequestPackageInstalls (API 26+)
    iget-object v0, p0, Lcom/whoop/fitness/analyzer/UpdateInstaller;->activity:Landroid/app/Activity;
    invoke-virtual {v0}, Landroid/app/Activity;->getPackageManager()Landroid/content/pm/PackageManager;
    move-result-object v1
    invoke-virtual {v1}, Landroid/content/pm/PackageManager;->canRequestPackageInstalls()Z
    move-result v2
    if-nez v2, :cond_perm_ok

    new-instance v2, Ljava/lang/StringBuilder;
    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V
    const-string v3, "package:"
    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v0}, Landroid/app/Activity;->getPackageName()Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v2
    invoke-static {v2}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;
    move-result-object v2
    new-instance v3, Landroid/content/Intent;
    const-string v4, "android.settings.MANAGE_UNKNOWN_APP_SOURCES"
    invoke-direct {v3, v4, v2}, Landroid/content/Intent;-><init>(Ljava/lang/String;Landroid/net/Uri;)V
    const/high16 v2, 0x10000000
    invoke-virtual {v3, v2}, Landroid/content/Intent;->addFlags(I)Landroid/content/Intent;
    invoke-virtual {v0, v3}, Landroid/app/Activity;->startActivity(Landroid/content/Intent;)V
    const-string v2, "Увімкніть дозвіл і натисніть ще раз"
    invoke-direct {p0, v2}, Lcom/whoop/fitness/analyzer/UpdateInstaller;->postStatus(Ljava/lang/String;)V
    return-void

    :cond_perm_ok
    const-string v2, "Завантаження..."
    invoke-direct {p0, v2}, Lcom/whoop/fitness/analyzer/UpdateInstaller;->postStatus(Ljava/lang/String;)V

    # 2. Download with manual redirect handling
    iget-object v2, p0, Lcom/whoop/fitness/analyzer/UpdateInstaller;->url:Ljava/lang/String;
    const/4 v3, 0x0
    :goto_redir
    new-instance v4, Ljava/net/URL;
    invoke-direct {v4, v2}, Ljava/net/URL;-><init>(Ljava/lang/String;)V
    invoke-virtual {v4}, Ljava/net/URL;->openConnection()Ljava/net/URLConnection;
    move-result-object v4
    check-cast v4, Ljava/net/HttpURLConnection;
    const/4 v5, 0x0
    invoke-virtual {v4, v5}, Ljava/net/HttpURLConnection;->setInstanceFollowRedirects(Z)V
    invoke-virtual {v4}, Ljava/net/HttpURLConnection;->connect()V
    invoke-virtual {v4}, Ljava/net/HttpURLConnection;->getResponseCode()I
    move-result v5

    const/16 v6, 0x12d
    if-eq v5, v6, :cond_do_redir
    const/16 v6, 0x12e
    if-eq v5, v6, :cond_do_redir
    const/16 v6, 0x12f
    if-eq v5, v6, :cond_do_redir
    const/16 v6, 0x133
    if-eq v5, v6, :cond_do_redir
    const/16 v6, 0x134
    if-ne v5, v6, :cond_conn_ok

    :cond_do_redir
    const-string v2, "Location"
    invoke-virtual {v4, v2}, Ljava/net/HttpURLConnection;->getHeaderField(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v2
    invoke-virtual {v4}, Ljava/net/HttpURLConnection;->disconnect()V
    add-int/lit8 v3, v3, 0x1
    const/4 v5, 0x5
    if-ge v3, v5, :cond_conn_ok
    goto :goto_redir

    :cond_conn_ok
    const-string v2, "Підготовка інсталятора..."
    invoke-direct {p0, v2}, Lcom/whoop/fitness/analyzer/UpdateInstaller;->postStatus(Ljava/lang/String;)V

    invoke-virtual {v4}, Ljava/net/HttpURLConnection;->getInputStream()Ljava/io/InputStream;
    move-result-object v2

    # 3. PackageInstaller session
    invoke-virtual {v1}, Landroid/content/pm/PackageManager;->getPackageInstaller()Landroid/content/pm/PackageInstaller;
    move-result-object v3
    new-instance v4, Landroid/content/pm/PackageInstaller$SessionParams;
    const/4 v5, 0x1
    invoke-direct {v4, v5}, Landroid/content/pm/PackageInstaller$SessionParams;-><init>(I)V
    invoke-virtual {v3, v4}, Landroid/content/pm/PackageInstaller;->createSession(Landroid/content/pm/PackageInstaller$SessionParams;)I
    move-result v4
    invoke-virtual {v3, v4}, Landroid/content/pm/PackageInstaller;->openSession(I)Landroid/content/pm/PackageInstaller$Session;
    move-result-object v3

    const-string v6, "update.apk"
    const-wide/16 v7, 0x0
    const-wide/16 v9, -0x1
    move-object v5, v3
    invoke-virtual/range {v5 .. v10}, Landroid/content/pm/PackageInstaller$Session;->openWrite(Ljava/lang/String;JJ)Ljava/io/OutputStream;
    move-result-object v5

    const/16 v6, 0x2000
    new-array v6, v6, [B
    :goto_copy
    invoke-virtual {v2, v6}, Ljava/io/InputStream;->read([B)I
    move-result v7
    const/4 v8, -0x1
    if-eq v7, v8, :cond_copy_done
    const/4 v8, 0x0
    invoke-virtual {v5, v6, v8, v7}, Ljava/io/OutputStream;->write([BII)V
    goto :goto_copy

    :cond_copy_done
    invoke-virtual {v3, v5}, Landroid/content/pm/PackageInstaller$Session;->fsync(Ljava/io/OutputStream;)V
    invoke-virtual {v5}, Ljava/io/OutputStream;->close()V
    invoke-virtual {v2}, Ljava/io/InputStream;->close()V

    new-instance v5, Landroid/content/Intent;
    const-class v6, Lcom/whoop/fitness/analyzer/InstallResultReceiver;
    invoke-direct {v5, v0, v6}, Landroid/content/Intent;-><init>(Landroid/content/Context;Ljava/lang/Class;)V
    const/high16 v6, 0xa000000
    invoke-static {v0, v4, v5, v6}, Landroid/app/PendingIntent;->getBroadcast(Landroid/content/Context;ILandroid/content/Intent;I)Landroid/app/PendingIntent;
    move-result-object v0
    invoke-virtual {v0}, Landroid/app/PendingIntent;->getIntentSender()Landroid/content/IntentSender;
    move-result-object v0
    invoke-virtual {v3, v0}, Landroid/content/pm/PackageInstaller$Session;->commit(Landroid/content/IntentSender;)V

    const-string v0, "Підтвердіть у вікні системи"
    invoke-direct {p0, v0}, Lcom/whoop/fitness/analyzer/UpdateInstaller;->postStatus(Ljava/lang/String;)V
    :try_end_100
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_100} :catch_err
    return-void

    :catch_err
    move-exception v0
    new-instance v1, Ljava/lang/StringBuilder;
    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V
    const-string v2, "ERR:"
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v0}, Ljava/lang/Exception;->getMessage()Ljava/lang/String;
    move-result-object v0
    invoke-virtual {v1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0
    invoke-direct {p0, v0}, Lcom/whoop/fitness/analyzer/UpdateInstaller;->postStatus(Ljava/lang/String;)V
    return-void
.end method
