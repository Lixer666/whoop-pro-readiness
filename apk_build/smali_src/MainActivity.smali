.class public Lcom/whoop/fitness/analyzer/MainActivity;
.super Landroid/app/Activity;
.source "MainActivity.java"

.field private mFilePathCallback:Landroid/webkit/ValueCallback;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Landroid/webkit/ValueCallback<[Landroid/net/Uri;>;"
        }
    .end annotation
.end field
.field private mWebView:Landroid/webkit/WebView;

.method public constructor <init>()V
    .registers 3
    invoke-direct {p0}, Landroid/app/Activity;-><init>()V
    const/4 v0, 0x0
    iput-object v0, p0, Lcom/whoop/fitness/analyzer/MainActivity;->mFilePathCallback:Landroid/webkit/ValueCallback;
    iput-object v0, p0, Lcom/whoop/fitness/analyzer/MainActivity;->mWebView:Landroid/webkit/WebView;
    return-void
.end method

.method static access$000(Lcom/whoop/fitness/analyzer/MainActivity;)Landroid/webkit/ValueCallback;
    .registers 2
    iget-object v0, p0, Lcom/whoop/fitness/analyzer/MainActivity;->mFilePathCallback:Landroid/webkit/ValueCallback;
    return-object v0
.end method

.method static access$002(Lcom/whoop/fitness/analyzer/MainActivity;Landroid/webkit/ValueCallback;)Landroid/webkit/ValueCallback;
    .registers 2
    iput-object p1, p0, Lcom/whoop/fitness/analyzer/MainActivity;->mFilePathCallback:Landroid/webkit/ValueCallback;
    return-object p1
.end method

.method protected onCreate(Landroid/os/Bundle;)V
    .registers 8
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_create} :catch_create
    invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V
    :try_start_0
    invoke-direct {p0}, Lcom/whoop/fitness/analyzer/MainActivity;->abandonStuckSessions()V

    invoke-direct {p0}, Lcom/whoop/fitness/analyzer/MainActivity;->checkStoragePermission()V

    new-instance v0, Landroid/webkit/WebView;
    invoke-direct {v0, p0}, Landroid/webkit/WebView;-><init>(Landroid/content/Context;)V
    iput-object v0, p0, Lcom/whoop/fitness/analyzer/MainActivity;->mWebView:Landroid/webkit/WebView;

    invoke-virtual {v0}, Landroid/webkit/WebView;->getSettings()Landroid/webkit/WebSettings;
    move-result-object v1

    const/4 v2, 0x1
    invoke-virtual {v1, v2}, Landroid/webkit/WebSettings;->setJavaScriptEnabled(Z)V
    invoke-virtual {v1, v2}, Landroid/webkit/WebSettings;->setDomStorageEnabled(Z)V
    invoke-virtual {v1, v2}, Landroid/webkit/WebSettings;->setAllowFileAccess(Z)V
    invoke-virtual {v1, v2}, Landroid/webkit/WebSettings;->setAllowContentAccess(Z)V
    invoke-virtual {v1, v2}, Landroid/webkit/WebSettings;->setAllowFileAccessFromFileURLs(Z)V
    invoke-virtual {v1, v2}, Landroid/webkit/WebSettings;->setAllowUniversalAccessFromFileURLs(Z)V

    new-instance v2, Lcom/whoop/fitness/analyzer/ChromeClient;
    invoke-direct {v2, p0}, Lcom/whoop/fitness/analyzer/ChromeClient;-><init>(Lcom/whoop/fitness/analyzer/MainActivity;)V
    invoke-virtual {v0, v2}, Landroid/webkit/WebView;->setWebChromeClient(Landroid/webkit/WebChromeClient;)V

    new-instance v3, Lcom/whoop/fitness/analyzer/BridgeInterface;
    invoke-direct {v3, p0, v0}, Lcom/whoop/fitness/analyzer/BridgeInterface;-><init>(Landroid/app/Activity;Landroid/webkit/WebView;)V
    const-string v4, "BridgeNative"
    invoke-virtual {v0, v3, v4}, Landroid/webkit/WebView;->addJavascriptInterface(Ljava/lang/Object;Ljava/lang/String;)V

    const-string v5, "file:///android_asset/index.html"
    invoke-virtual {v0, v5}, Landroid/webkit/WebView;->loadUrl(Ljava/lang/String;)V

    invoke-virtual {p0, v0}, Landroid/app/Activity;->setContentView(Landroid/view/View;)V
    return-void
    :try_end_create
    return-void

    :catch_create
    move-exception v0
    new-instance v1, Landroid/widget/TextView;
    invoke-direct {v1, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V
    invoke-virtual {v0}, Ljava/lang/Throwable;->toString()Ljava/lang/String;
    move-result-object v0
    invoke-virtual {v1, v0}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
    const/4 v0, -0x1
    invoke-virtual {v1, v0}, Landroid/widget/TextView;->setTextColor(I)V
    const/high16 v0, -0x1000000
    invoke-virtual {v1, v0}, Landroid/widget/TextView;->setBackgroundColor(I)V
    invoke-virtual {p0, v1}, Landroid/app/Activity;->setContentView(Landroid/view/View;)V
    return-void
.end method

.method private checkStoragePermission()V
    .registers 4
    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I
    const/16 v1, 0x1e
    if-lt v0, v1, :cond_24

    invoke-static {}, Landroid/os/Environment;->isExternalStorageManager()Z
    move-result v0
    if-nez v0, :cond_23

    :try_start_d
    new-instance v0, Landroid/content/Intent;
    const-string v1, "android.settings.MANAGE_APP_ALL_FILES_ACCESS_PERMISSION"
    invoke-direct {v0, v1}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    new-instance v1, Ljava/lang/StringBuilder;
    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V
    const-string v2, "package:"
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {p0}, Lcom/whoop/fitness/analyzer/MainActivity;->getPackageName()Ljava/lang/String;
    move-result-object v2
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v1
    invoke-static {v1}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;
    move-result-object v1
    invoke-virtual {v0, v1}, Landroid/content/Intent;->setData(Landroid/net/Uri;)Landroid/content/Intent;
    invoke-virtual {p0, v0}, Lcom/whoop/fitness/analyzer/MainActivity;->startActivity(Landroid/content/Intent;)V
    :try_end_22
    .catch Ljava/lang/Exception; {:try_start_d .. :try_end_22} :catch_24

    :cond_23
    return-void

    :catch_24
    move-exception v0

    :cond_24
    return-void
.end method

.method protected onResume()V
    .registers 3
    invoke-super {p0}, Landroid/app/Activity;->onResume()V
    iget-object v0, p0, Lcom/whoop/fitness/analyzer/MainActivity;->mWebView:Landroid/webkit/WebView;
    if-eqz v0, :cond_10
    const-string v1, "javascript:if(window.onNativeResume)window.onNativeResume();"
    invoke-virtual {v0, v1}, Landroid/webkit/WebView;->loadUrl(Ljava/lang/String;)V
    :cond_10
    return-void
.end method

.method protected onActivityResult(IILandroid/content/Intent;)V
    .registers 7
    invoke-super {p0, p1, p2, p3}, Landroid/app/Activity;->onActivityResult(IILandroid/content/Intent;)V
    const/16 v0, 0x3e9
    if-ne p1, v0, :cond_20
    iget-object v0, p0, Lcom/whoop/fitness/analyzer/MainActivity;->mFilePathCallback:Landroid/webkit/ValueCallback;
    if-nez v0, :cond_c
    return-void
    :cond_c
    const/4 v0, 0x0
    const/4 v1, -0x1
    if-ne p2, v1, :cond_18
    if-eqz p3, :cond_18
    invoke-static {p2, p3}, Landroid/webkit/WebChromeClient$FileChooserParams;->parseResult(ILandroid/content/Intent;)[Landroid/net/Uri;
    move-result-object v0
    :cond_18
    iget-object v1, p0, Lcom/whoop/fitness/analyzer/MainActivity;->mFilePathCallback:Landroid/webkit/ValueCallback;
    invoke-interface {v1, v0}, Landroid/webkit/ValueCallback;->onReceiveValue(Ljava/lang/Object;)V
    const/4 v1, 0x0
    iput-object v1, p0, Lcom/whoop/fitness/analyzer/MainActivity;->mFilePathCallback:Landroid/webkit/ValueCallback;
    :cond_20
    return-void
.end method

.method private abandonStuckSessions()V
    .registers 5
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_25} :catch_27

    :try_start_0
    invoke-virtual {p0}, Landroid/app/Activity;->getPackageManager()Landroid/content/pm/PackageManager;
    move-result-object v0
    invoke-virtual {v0}, Landroid/content/pm/PackageManager;->getPackageInstaller()Landroid/content/pm/PackageInstaller;
    move-result-object v0
    invoke-virtual {v0}, Landroid/content/pm/PackageInstaller;->getMySessions()Ljava/util/List;
    move-result-object v1
    invoke-interface {v1}, Ljava/util/List;->iterator()Ljava/util/Iterator;
    move-result-object v1
    :goto_10
    invoke-interface {v1}, Ljava/util/Iterator;->hasNext()Z
    move-result v2
    if-eqz v2, :try_end_25
    invoke-interface {v1}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    move-result-object v2
    check-cast v2, Landroid/content/pm/PackageInstaller$SessionInfo;
    invoke-virtual {v2}, Landroid/content/pm/PackageInstaller$SessionInfo;->getSessionId()I
    move-result v2
    invoke-virtual {v0, v2}, Landroid/content/pm/PackageInstaller;->abandonSession(I)V
    goto :goto_10
    :try_end_25
    :catch_27
    return-void
.end method
