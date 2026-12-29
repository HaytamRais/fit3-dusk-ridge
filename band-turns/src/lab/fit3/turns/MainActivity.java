package lab.fit3.turns;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationManager;
import android.content.ActivityNotFoundException;
import android.content.ComponentName;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

public class MainActivity extends Activity {
    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable refresh = new Runnable() { @Override public void run() { show(); handler.postDelayed(this, 1000); } };
    private LinearLayout box;
    private final java.util.List<View> setup = new java.util.ArrayList<>();
    private TextView status, seen, history;
    private Button style;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        box = new LinearLayout(this); box.setOrientation(LinearLayout.VERTICAL);
        int p = dp(20); box.setPadding(p, p, p, p);
        status = text("", 18);
        int first = box.getChildCount();
        button("1. Allow notifications", v -> askPost());
        button("2. Allow reading Maps directions", v -> open(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)));
        text("If step 2 is blocked: open App info below, tap the three dots, choose Allow restricted settings, then try again.", 14);
        button("App info", v -> open(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + getPackageName()))));
        for (int i = first; i < box.getChildCount(); i++) setup.add(box.getChildAt(i));
        style = button("", v -> { Alerts.setNormal(this, !Alerts.normal(this)); show(); });
        button("Send a test to the band", v -> {
            boolean ok = Alerts.send(this, "200 m", "Test: turn right onto Main Street\nArrive 12:00");
            Toast.makeText(this, ok ? "Sent. Lock the phone and check the band." : "Allow notifications first.", Toast.LENGTH_LONG).show();
        });
        text("In Galaxy Wearable, turn on Band Turns under Band settings, Notifications, App notifications. It may only be listed after the first test.", 14);
        text("Last directions from Google Maps", 18);
        seen = text("", 14); seen.setTextIsSelectable(true);
        text("Alerts sent", 18);
        history = text("", 14);
        text("Stays on this phone. The app has no internet access.", 14);
        ScrollView s = new ScrollView(this); s.setFitsSystemWindows(true); s.addView(box); setContentView(s);
    }

    @Override protected void onResume() { super.onResume(); handler.post(refresh); }
    @Override protected void onPause() { handler.removeCallbacks(refresh); super.onPause(); }

    private void show() {
        NotificationManager m = getSystemService(NotificationManager.class);
        boolean post = m.areNotificationsEnabled(), read = m.isNotificationListenerAccessGranted(new ComponentName(this, MapsListener.class));
        set(status, !post || !read ? "Setup needed\nNotifications: " + (post ? "allowed" : "not allowed") + "\nReading directions: " + (read ? "allowed" : "not allowed")
                : (MapsListener.connected ? "Ready. Start navigation in Google Maps." : "Allowed, waiting for Android to connect.") + "\nTurns sent: " + MapsListener.sent);
        for (View v : setup) v.setVisibility(post && read ? View.GONE : View.VISIBLE);
        set(style, Alerts.normal(this) ? "Alert: normal on phone (tap for gentle)" : "Alert: gentle on phone (tap for normal)");
        String h = MapsListener.history(); set(history, h.isEmpty() ? "None yet" : h);
        set(seen, MapsListener.lastSeen.isEmpty() ? "Nothing yet" : MapsListener.lastSeen);
    }
    private static void set(TextView t, String s) { if (!s.contentEquals(t.getText())) t.setText(s); }

    private void askPost() {
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED
                && (shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS) || !getPreferences(MODE_PRIVATE).getBoolean("asked", false))) {
            getPreferences(MODE_PRIVATE).edit().putBoolean("asked", true).apply();
            requestPermissions(new String[] { Manifest.permission.POST_NOTIFICATIONS }, 1);
        } else open(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName()));
    }
    private void open(Intent i) { try { startActivity(i); } catch (ActivityNotFoundException e) { Toast.makeText(this, "This phone does not offer that screen.", Toast.LENGTH_LONG).show(); } }
    private int dp(int v) { return Math.round(v * getResources().getDisplayMetrics().density); }
    private TextView text(String s, int sp) { TextView t = new TextView(this); t.setText(s); t.setTextSize(sp); t.setPadding(0, dp(12), 0, dp(4)); box.addView(t); return t; }
    private Button button(String s, View.OnClickListener l) { Button b = new Button(this); b.setText(s); b.setAllCaps(false); b.setOnClickListener(l); box.addView(b); return b; }
}
