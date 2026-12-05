package com.whoop.fitness.analyzer;

import android.app.Activity;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;

public class BridgeInterface {
    private final Activity activity;
    private final WebView webView;

    public BridgeInterface(Activity activity, WebView webView) {
        this.activity = activity;
        this.webView = webView;
    }

    @JavascriptInterface
    public String getBridgeDataJson() {
        return StorageHelper.getBridgeDbJson();
    }

    @JavascriptInterface
    public String getDbPath() {
        return StorageHelper.getFoundDbPath();
    }

    @JavascriptInterface
    public String refreshNow() {
        return StorageHelper.getBridgeDbJson();
    }

    @JavascriptInterface
    public void saveSplitMap(String mapJson) {
        StorageHelper.savePref(activity, "workout_split_map", mapJson);
    }

    @JavascriptInterface
    public String getSplitMap() {
        return StorageHelper.getPref(activity, "workout_split_map", "{}");
    }

    @JavascriptInterface
    public void saveBodyProfile(String profileJson) {
        StorageHelper.savePref(activity, "body_profile", profileJson);
    }

    @JavascriptInterface
    public String getBodyProfile() {
        return StorageHelper.getPref(activity, "body_profile", "");
    }

    @JavascriptInterface
    public String updateWidgetSnapshot(String snapJson) {
        try {
            StorageHelper.savePref(activity, "widget_snapshot", snapJson);
            WhoopWidgetProvider.updateAllWidgets(activity);
            return "OK";
        } catch (Throwable t) {
            return "ERR: " + t.toString();
        }
    }

    @JavascriptInterface
    public void installApkFromUrl(String url) {
        new Thread(new UpdateInstaller(activity, webView, url)).start();
    }
}
