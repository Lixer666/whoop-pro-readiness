package com.whoop.fitness.analyzer;

import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.Settings;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.widget.TextView;

public class MainActivity extends Activity {
    private WebView mWebView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        try {
            abandonStuckSessions();
            checkStoragePermission();
            mWebView = new WebView(this);
            WebSettings s = mWebView.getSettings();
            s.setJavaScriptEnabled(true);
            s.setDomStorageEnabled(true);
            s.setAllowFileAccess(true);
            s.setAllowContentAccess(true);
            s.setAllowFileAccessFromFileURLs(true);
            s.setAllowUniversalAccessFromFileURLs(true);
            mWebView.setWebChromeClient(new WebChromeClient());
            mWebView.addJavascriptInterface(new BridgeInterface(this, mWebView), "BridgeNative");
            mWebView.loadUrl("file:///android_asset/index.html");
            setContentView(mWebView);
        } catch (Throwable t) {
            TextView tv = new TextView(this);
            tv.setText(t.toString());
            tv.setTextColor(0xFFFFFFFF);
            tv.setBackgroundColor(0xFF000000);
            setContentView(tv);
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (mWebView != null) {
            mWebView.evaluateJavascript("window.onNativeResume && window.onNativeResume()", null);
        }
    }

    private void checkStoragePermission() {
        if (Build.VERSION.SDK_INT >= 30 && !Environment.isExternalStorageManager()) {
            try {
                Intent i = new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION, Uri.parse("package:" + getPackageName()));
                startActivity(i);
            } catch (Exception ignored) {}
        }
    }

    private void abandonStuckSessions() {
        try {
            PackageInstaller pi = getPackageManager().getPackageInstaller();
            for (PackageInstaller.SessionInfo info : pi.getMySessions()) {
                pi.abandonSession(info.getSessionId());
            }
        } catch (Throwable ignored) {}
    }
}
