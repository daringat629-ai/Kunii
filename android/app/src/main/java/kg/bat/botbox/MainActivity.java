package kg.bat.botbox;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceError;

public class MainActivity extends Activity {
    WebView web;
    boolean triedStart = false;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        web = new WebView(this);
        web.getSettings().setJavaScriptEnabled(true);
        web.setWebViewClient(new WebViewClient() {
            @Override
            public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (!r.isForMainFrame()) return;
                if (!triedStart) { triedStart = true; startServer(); }
                v.loadData("<body style='background:#000;color:#fff;font-family:sans-serif;padding:20px'>"
                        + "Запускаю BotBox в Termux…</body>", "text/html; charset=utf-8", "utf-8");
                v.postDelayed(() -> v.loadUrl("http://127.0.0.1:8787"), 3000);
            }
        });
        setContentView(web);
        web.loadUrl("http://127.0.0.1:8787");
    }

    // Просит Termux запустить сервер в фоне (нужно allow-external-apps=true)
    void startServer() {
        Intent i = new Intent();
        i.setClassName("com.termux", "com.termux.app.RunCommandService");
        i.setAction("com.termux.RUN_COMMAND");
        i.putExtra("com.termux.RUN_COMMAND_PATH", "/data/data/com.termux/files/usr/bin/python");
        i.putExtra("com.termux.RUN_COMMAND_ARGUMENTS",
                new String[]{"/data/data/com.termux/files/home/botbox/botbox.py"});
        i.putExtra("com.termux.RUN_COMMAND_BACKGROUND", true);
        try {
            if (checkSelfPermission("com.termux.permission.RUN_COMMAND") != 0)
                requestPermissions(new String[]{"com.termux.permission.RUN_COMMAND"}, 1);
            startService(i);
        } catch (Exception ignored) {}
    }

    @Override
    public void onBackPressed() {
        if (web.canGoBack()) web.goBack(); else super.onBackPressed();
    }
}
