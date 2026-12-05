package com.whoop.fitness.analyzer;

import android.app.Activity;
import android.app.PendingIntent;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import android.webkit.WebView;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

public class UpdateInstaller implements Runnable {
    private final Activity activity;
    private final WebView webView;
    private final String url;

    public UpdateInstaller(Activity activity, WebView webView, String url) {
        this.activity = activity;
        this.webView = webView;
        this.url = url;
    }

    private void postStatus(final String msg) {
        if (activity == null || webView == null) return;
        final String safe = msg.replace("'", "");
        activity.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                webView.evaluateJavascript("window.onUpdateStatus && window.onUpdateStatus('" + safe + "')", null);
            }
        });
    }

    @Override
    public void run() {
        try {
            if (Build.VERSION.SDK_INT >= 26 && !activity.getPackageManager().canRequestPackageInstalls()) {
                Intent i = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + activity.getPackageName()));
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                activity.startActivity(i);
                postStatus("Увімкніть дозвіл і натисніть ще раз");
                return;
            }
            postStatus("Завантаження...");
            String curUrl = url;
            HttpURLConnection conn = null;
            for (int hop = 0; hop < 5; hop++) {
                conn = (HttpURLConnection) new URL(curUrl).openConnection();
                conn.setInstanceFollowRedirects(false);
                conn.connect();
                int code = conn.getResponseCode();
                if (code == 301 || code == 302 || code == 303 || code == 307 || code == 308) {
                    curUrl = conn.getHeaderField("Location");
                    conn.disconnect();
                } else {
                    break;
                }
            }
            postStatus("Підготовка інсталятора...");
            InputStream in = conn.getInputStream();
            PackageInstaller pi = activity.getPackageManager().getPackageInstaller();
            PackageInstaller.SessionParams params = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
            int sessionId = pi.createSession(params);
            PackageInstaller.Session session = pi.openSession(sessionId);
            OutputStream out = session.openWrite("update.apk", 0, -1);
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) != -1) {
                out.write(buf, 0, n);
            }
            session.fsync(out);
            out.close();
            in.close();

            Intent cb = new Intent(activity, InstallResultReceiver.class);
            PendingIntent piSender = PendingIntent.getBroadcast(
                activity, sessionId, cb, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_MUTABLE
            );
            session.commit(piSender.getIntentSender());
            postStatus("Підтвердіть у вікні системи");
        } catch (Throwable t) {
            postStatus("ERR:" + t.getMessage());
        }
    }
}
