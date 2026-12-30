package com.liarswelcome.game;

import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.HashMap;

/** Shows the game full screen. All its files come from inside the app. */
public class MainActivity extends Activity {
    // An address Google keeps free for apps that serve their own files
    private static final String HOST = "appassets.androidplatform.net", HOME = "https://" + HOST + "/index.html";
    // Back closes the rules, then the table, then leaves the game. It answers true when there is nothing left to close.
    private static final String BACK = "(()=>{try{return game.back()}catch(e){return true}})()";
    private WebView web;

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        WindowManager.LayoutParams p = getWindow().getAttributes();
        p.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS;
        getWindow().setAttributes(p);
        getWindow().setDecorFitsSystemWindows(false);
        open();
        if (android.os.Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, this::back);
    }

    private void open() {
        web = new WebView(this);
        web.setBackgroundColor(0xff3b0f22);
        web.setOverScrollMode(WebView.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        web.setHapticFeedbackEnabled(false);
        web.setOnLongClickListener(v -> true);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSupportZoom(false);
        s.setTextZoom(100);
        s.setCacheMode(WebSettings.LOAD_CACHE_ELSE_NETWORK);   // the fonts keep working without a signal
        web.setWebViewClient(new Files());
        setContentView(web, new ViewGroup.LayoutParams(-1, -1));
        web.loadUrl(HOME);
    }

    private void back() { web.evaluateJavascript(BACK, done -> { if ("true".equals(done)) moveTaskToBack(true); }); }
    @Override public void onBackPressed() { back(); }

    @Override public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        WindowInsetsController c = getWindow().getInsetsController();
        if (!focus || c == null) return;
        c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        c.hide(WindowInsets.Type.systemBars());
    }
    @Override protected void onPause() { web.onPause(); super.onPause(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); }
    @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }

    private class Files extends WebViewClient {
        private final HashMap<String, String> kinds = new HashMap<>();
        Files() { kinds.put("html", "text/html"); kinds.put("js", "text/javascript"); kinds.put("css", "text/css"); kinds.put("webp", "image/webp"); kinds.put("png", "image/png"); }

        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            Uri u = r.getUrl();
            String host = u.getHost(), path = u.getPath();
            if ("fonts.googleapis.com".equals(host) || "fonts.gstatic.com".equals(host)) return null;
            if (HOST.equals(host) && path != null && path.length() > 1) {
                String kind = kinds.get(path.substring(path.lastIndexOf('.') + 1));
                try { return new WebResourceResponse(kind == null ? "application/octet-stream" : kind, kind != null && kind.startsWith("text") ? "utf-8" : null, getAssets().open(path.substring(1))); }
                catch (IOException e) { /* not one of ours */ }
            }
            return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", null, new ByteArrayInputStream(new byte[0]));
        }
        @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !HOST.equals(r.getUrl().getHost()); }
        // The phone can close the page to free memory while the app is in the background: start it again. The table was saved.
        @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { v.destroy(); open(); return true; }
    }
}
