package com.smartguard.app;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Dialog;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.graphics.drawable.ColorDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.view.Window;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.ImageButton;
import android.widget.ProgressBar;
import android.widget.RelativeLayout;
import android.widget.TextView;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends AppCompatActivity {

    private static final String PREFS_NAME = "SmartGuardPrefs";
    private static final String KEY_SERVER_URL = "server_url";
    private static final int FILE_CHOOSER_REQUEST_CODE = 1001;
    private static final int PERMISSION_REQUEST_CODE = 2001;

    private static final String DEFAULT_LAN_URL = "http://10.126.72.1:5000";
    private static final String DEFAULT_EMU_URL = "http://10.0.2.2:5000";

    private WebView webView;
    private SwipeRefreshLayout swipeRefresh;
    private ProgressBar loadProgressBar;
    private ProgressBar initLoading;
    private RelativeLayout errorView;
    private TextView tvCurrentServer;
    private TextView tvTargetUrl;
    private View statusIndicator;

    private ValueCallback<Uri[]> fileUploadCallback;
    private SharedPreferences preferences;
    private String currentServerUrl;
    private long backPressedTime = 0;

    private final ExecutorService networkExecutor = Executors.newSingleThreadExecutor();
    private final Handler mainHandler = new Handler(Looper.getMainLooper());

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        preferences = getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE);
        currentServerUrl = loadSavedServerUrl();

        initViews();
        setupWebView();
        checkAndRequestPermissions();

        loadCurrentServer();
    }

    private String loadSavedServerUrl() {
        String saved = preferences.getString(KEY_SERVER_URL, null);
        if (saved != null && !saved.trim().isEmpty()) {
            return saved.trim();
        }
        // Auto-detect Android Emulator vs Physical Device
        if (isEmulator()) {
            return DEFAULT_EMU_URL;
        } else {
            return DEFAULT_LAN_URL;
        }
    }

    private boolean isEmulator() {
        return Build.FINGERPRINT.startsWith("generic")
                || Build.FINGERPRINT.startsWith("unknown")
                || Build.MODEL.contains("google_sdk")
                || Build.MODEL.contains("Emulator")
                || Build.MODEL.contains("Android SDK built for x86")
                || Build.MANUFACTURER.contains("Genymotion")
                || (Build.BRAND.startsWith("generic") && Build.DEVICE.startsWith("generic"))
                || "google_sdk".equals(Build.PRODUCT);
    }

    private void initViews() {
        webView = findViewById(R.id.webView);
        swipeRefresh = findViewById(R.id.swipeRefresh);
        loadProgressBar = findViewById(R.id.loadProgressBar);
        initLoading = findViewById(R.id.initLoading);
        errorView = findViewById(R.id.errorView);
        tvCurrentServer = findViewById(R.id.tvCurrentServer);
        tvTargetUrl = findViewById(R.id.tvTargetUrl);
        statusIndicator = findViewById(R.id.statusIndicator);

        ImageButton btnRefresh = findViewById(R.id.btnRefresh);
        ImageButton btnServerSettings = findViewById(R.id.btnServerSettings);
        Button btnRetry = findViewById(R.id.btnRetry);
        Button btnChangeServer = findViewById(R.id.btnChangeServer);

        btnRefresh.setOnClickListener(v -> refreshPage());
        btnServerSettings.setOnClickListener(v -> showServerConfigDialog());
        btnRetry.setOnClickListener(v -> loadCurrentServer());
        btnChangeServer.setOnClickListener(v -> showServerConfigDialog());

        swipeRefresh.setColorSchemeResources(R.color.primary, R.color.accent);
        swipeRefresh.setProgressBackgroundColorSchemeResource(R.color.surface);
        swipeRefresh.setOnRefreshListener(this::refreshPage);
    }

    @SuppressLint("SetJavaScriptEnabled")
    private void setupWebView() {
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(true);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        settings.setSupportZoom(true);
        settings.setBuiltInZoomControls(true);
        settings.setDisplayZoomControls(false);
        settings.setCacheMode(WebSettings.LOAD_DEFAULT);

        String defaultUa = settings.getUserAgentString();
        settings.setUserAgentString(defaultUa + " SmartGuardMobileApp/1.0");

        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView view, int newProgress) {
                if (newProgress < 100) {
                    loadProgressBar.setVisibility(View.VISIBLE);
                    loadProgressBar.setProgress(newProgress);
                } else {
                    loadProgressBar.setVisibility(View.GONE);
                }
            }

            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                mainHandler.post(() -> request.grant(request.getResources()));
            }

            @Override
            public boolean onShowFileChooser(WebView webView, ValueCallback<Uri[]> filePathCallback, FileChooserParams fileChooserParams) {
                if (fileUploadCallback != null) {
                    fileUploadCallback.onReceiveValue(null);
                }
                fileUploadCallback = filePathCallback;

                Intent intent = new Intent(Intent.ACTION_GET_CONTENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType("*/*");
                intent.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"image/*", "video/*"});

                try {
                    startActivityForResult(Intent.createChooser(intent, "Choose Evidence Image or Video"), FILE_CHOOSER_REQUEST_CODE);
                    return true;
                } catch (Exception e) {
                    fileUploadCallback = null;
                    return false;
                }
            }
        });

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                String url = request.getUrl().toString();
                return handleSpecialSchemes(url);
            }

            @SuppressWarnings("deprecation")
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                return handleSpecialSchemes(url);
            }

            private boolean handleSpecialSchemes(String url) {
                if (url.startsWith("tel:") || url.startsWith("mailto:") || url.startsWith("whatsapp:") || url.startsWith("https://wa.me/")) {
                    try {
                        Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
                        startActivity(intent);
                        return true;
                    } catch (Exception e) {
                        Toast.makeText(MainActivity.this, "Cannot open external application: " + e.getMessage(), Toast.LENGTH_SHORT).show();
                        return true;
                    }
                }
                return false;
            }

            @Override
            public void onPageStarted(WebView view, String url, android.graphics.Bitmap favicon) {
                statusIndicator.setBackgroundTintList(ContextCompat.getColorStateList(MainActivity.this, R.color.status_warning));
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                if (url != null && !url.equals("about:blank")) {
                    swipeRefresh.setRefreshing(false);
                    initLoading.setVisibility(View.GONE);
                    errorView.setVisibility(View.GONE);
                    webView.setVisibility(View.VISIBLE);
                    statusIndicator.setBackgroundTintList(ContextCompat.getColorStateList(MainActivity.this, R.color.status_success));
                }
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (request.isForMainFrame()) {
                    showErrorState();
                }
            }

            @SuppressWarnings("deprecation")
            @Override
            public void onReceivedError(WebView view, int errorCode, String description, String failingUrl) {
                showErrorState();
            }
        });
    }

    private void showErrorState() {
        swipeRefresh.setRefreshing(false);
        initLoading.setVisibility(View.GONE);
        try {
            webView.stopLoading();
            webView.loadUrl("about:blank");
        } catch (Exception ignored) {}
        webView.setVisibility(View.GONE);
        errorView.setVisibility(View.VISIBLE);
        errorView.bringToFront();
        tvTargetUrl.setText(currentServerUrl);
        statusIndicator.setBackgroundTintList(ContextCompat.getColorStateList(MainActivity.this, R.color.status_danger));
    }

    private void loadCurrentServer() {
        errorView.setVisibility(View.GONE);
        webView.setVisibility(View.VISIBLE);
        initLoading.setVisibility(View.VISIBLE);
        tvCurrentServer.setText(formatHostLabel(currentServerUrl));

        if (!currentServerUrl.endsWith("/")) {
            currentServerUrl += "/";
        }
        webView.loadUrl(currentServerUrl);
    }

    private void refreshPage() {
        errorView.setVisibility(View.GONE);
        webView.setVisibility(View.VISIBLE);
        String url = webView.getUrl();
        if (url != null && !url.isEmpty() && !url.equals("about:blank")) {
            webView.reload();
        } else {
            loadCurrentServer();
        }
    }

    private String formatHostLabel(String url) {
        try {
            Uri uri = Uri.parse(url);
            String host = uri.getHost();
            int port = uri.getPort();
            if (host == null) return url;
            return port > 0 ? (host + ":" + port) : host;
        } catch (Exception e) {
            return url;
        }
    }

    private void showServerConfigDialog() {
        final Dialog dialog = new Dialog(this);
        dialog.requestWindowFeature(Window.FEATURE_NO_TITLE);
        dialog.setContentView(R.layout.dialog_server_config);

        if (dialog.getWindow() != null) {
            dialog.getWindow().setBackgroundDrawable(new ColorDrawable(Color.TRANSPARENT));
            dialog.getWindow().setLayout((int) (getResources().getDisplayMetrics().widthPixels * 0.92), RelativeLayout.LayoutParams.WRAP_CONTENT);
        }

        final EditText etServerUrl = dialog.findViewById(R.id.etServerUrl);
        final Button btnPresetLan = dialog.findViewById(R.id.btnPresetLan);
        final Button btnPresetEmulator = dialog.findViewById(R.id.btnPresetEmulator);
        final Button btnTestPing = dialog.findViewById(R.id.btnTestPing);
        final Button btnDialogCancel = dialog.findViewById(R.id.btnDialogCancel);
        final Button btnDialogSave = dialog.findViewById(R.id.btnDialogSave);
        final TextView tvTestResult = dialog.findViewById(R.id.tvTestResult);

        etServerUrl.setText(currentServerUrl);

        btnPresetLan.setOnClickListener(v -> etServerUrl.setText(DEFAULT_LAN_URL));
        btnPresetEmulator.setOnClickListener(v -> etServerUrl.setText(DEFAULT_EMU_URL));

        btnTestPing.setOnClickListener(v -> {
            String testUrl = etServerUrl.getText().toString().trim();
            if (testUrl.isEmpty()) {
                etServerUrl.setError("Enter a URL first");
                return;
            }
            tvTestResult.setVisibility(View.VISIBLE);
            tvTestResult.setTextColor(ContextCompat.getColor(MainActivity.this, R.color.status_warning));
            tvTestResult.setText("Pinging server...");

            networkExecutor.execute(() -> {
                String pingUrl = testUrl.endsWith("/") ? (testUrl + "api/ping") : (testUrl + "/api/ping");
                boolean success = false;
                String responseMessage = "";
                try {
                    HttpURLConnection conn = (HttpURLConnection) new URL(pingUrl).openConnection();
                    conn.setConnectTimeout(3500);
                    conn.setReadTimeout(3500);
                    conn.setRequestMethod("GET");
                    int code = conn.getResponseCode();
                    if (code == 200) {
                        BufferedReader reader = new BufferedReader(new InputStreamReader(conn.getInputStream()));
                        StringBuilder sb = new StringBuilder();
                        String line;
                        while ((line = reader.readLine()) != null) {
                            sb.append(line);
                        }
                        reader.close();
                        success = true;
                        responseMessage = "Connected to SmartGuard Server!";
                    } else {
                        responseMessage = "HTTP " + code + " received";
                    }
                } catch (Exception e) {
                    responseMessage = "Failed: " + e.getMessage();
                }

                final boolean finalSuccess = success;
                final String finalMsg = responseMessage;
                mainHandler.post(() -> {
                    if (finalSuccess) {
                        tvTestResult.setTextColor(ContextCompat.getColor(MainActivity.this, R.color.status_success));
                        tvTestResult.setText("✓ " + finalMsg);
                    } else {
                        tvTestResult.setTextColor(ContextCompat.getColor(MainActivity.this, R.color.status_danger));
                        tvTestResult.setText("✗ " + finalMsg);
                    }
                });
            });
        });

        btnDialogCancel.setOnClickListener(v -> dialog.dismiss());

        btnDialogSave.setOnClickListener(v -> {
            String newUrl = etServerUrl.getText().toString().trim();
            if (newUrl.isEmpty()) {
                etServerUrl.setError("Server URL is required");
                return;
            }
            if (!newUrl.startsWith("http://") && !newUrl.startsWith("https://")) {
                newUrl = "http://" + newUrl;
            }

            currentServerUrl = newUrl;
            preferences.edit().putString(KEY_SERVER_URL, currentServerUrl).apply();
            dialog.dismiss();
            loadCurrentServer();
        });

        dialog.show();
    }

    private void checkAndRequestPermissions() {
        List<String> neededPermissions = new ArrayList<>();

        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            neededPermissions.add(Manifest.permission.CAMERA);
        }
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            neededPermissions.add(Manifest.permission.RECORD_AUDIO);
        }

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.READ_MEDIA_IMAGES) != PackageManager.PERMISSION_GRANTED) {
                neededPermissions.add(Manifest.permission.READ_MEDIA_IMAGES);
            }
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.READ_MEDIA_VIDEO) != PackageManager.PERMISSION_GRANTED) {
                neededPermissions.add(Manifest.permission.READ_MEDIA_VIDEO);
            }
        } else {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.READ_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED) {
                neededPermissions.add(Manifest.permission.READ_EXTERNAL_STORAGE);
            }
        }

        if (!neededPermissions.isEmpty()) {
            ActivityCompat.requestPermissions(this, neededPermissions.toArray(new String[0]), PERMISSION_REQUEST_CODE);
        }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions, @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, @Nullable Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == FILE_CHOOSER_REQUEST_CODE) {
            if (fileUploadCallback != null) {
                Uri[] results = null;
                if (resultCode == RESULT_OK && data != null) {
                    Uri dataUri = data.getData();
                    if (dataUri != null) {
                        results = new Uri[]{dataUri};
                    }
                }
                fileUploadCallback.onReceiveValue(results);
                fileUploadCallback = null;
            }
        }
    }

    @Override
    public void onBackPressed() {
        if (webView.canGoBack()) {
            webView.goBack();
        } else {
            if (backPressedTime + 2000 > System.currentTimeMillis()) {
                super.onBackPressed();
            } else {
                Toast.makeText(this, R.string.press_again_to_exit, Toast.LENGTH_SHORT).show();
            }
            backPressedTime = System.currentTimeMillis();
        }
    }

    @Override
    protected void onDestroy() {
        if (webView != null) {
            webView.destroy();
        }
        networkExecutor.shutdown();
        super.onDestroy();
    }
}
