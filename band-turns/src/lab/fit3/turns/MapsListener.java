package lab.fit3.turns;

import android.app.Notification;
import android.os.Bundle;
import android.os.SystemClock;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;

/** Reads Google Maps' navigation notification and nothing else. Keeps only the latest directions, in memory. */
public class MapsListener extends NotificationListenerService {
    static final String MAPS = "com.google.android.apps.maps";
    static volatile boolean connected;
    static volatile String lastSeen = "";
    static volatile int sent;
    private static final java.util.ArrayDeque<String> LOG = new java.util.ArrayDeque<>();
    static String history() { synchronized (LOG) { return String.join("\n", LOG); } }
    private static void note(String s) {
        synchronized (LOG) { LOG.addFirst(new java.text.SimpleDateFormat("HH:mm:ss", java.util.Locale.ROOT).format(new java.util.Date()) + "  " + s); while (LOG.size() > 30) LOG.removeLast(); }
    }
    private final TurnLogic logic = new TurnLogic();
    private String navKey;

    @Override public void onListenerConnected() {
        connected = true;
        try {
            StatusBarNotification[] all = getActiveNotifications();
            if (all != null) for (StatusBarNotification n : all) onNotificationPosted(n);
        } catch (RuntimeException ignored) { }                   // the system may refuse this early; new updates still arrive
    }

    @Override public void onListenerDisconnected() { connected = false; }

    @Override public void onNotificationPosted(StatusBarNotification sbn) {
        if (sbn == null || !MAPS.equals(sbn.getPackageName())) return;
        Notification n = sbn.getNotification();
        if ((n.flags & Notification.FLAG_GROUP_SUMMARY) != 0) return;
        Bundle x = n.extras;
        String title = str(x, Notification.EXTRA_TITLE), text = str(x, Notification.EXTRA_TEXT), sub = str(x, Notification.EXTRA_SUB_TEXT), big = str(x, Notification.EXTRA_BIG_TEXT);
        if (text.isEmpty()) text = big;
        boolean nav = Notification.CATEGORY_NAVIGATION.equals(n.category) || (sbn.isOngoing() && (TurnLogic.hasDistance(title) || TurnLogic.hasDistance(text)));
        lastSeen = "Title: " + title + "\nText: " + text + "\nExtra: " + sub + "\nNavigation: " + (nav ? "yes" : "no");
        if (!nav) return;
        navKey = sbn.getKey();
        if (logic.update(title, text, SystemClock.elapsedRealtime())) {
            String[] out = TurnLogic.layout(title, text, sub);
            if (Alerts.send(this, out[0], out[1])) { sent++; note(out[0] + ", " + logic.reason); }
        }
    }

    @Override public void onNotificationRemoved(StatusBarNotification sbn) {
        if (sbn != null && sbn.getKey().equals(navKey)) { navKey = null; logic.reset(); Alerts.clear(this); }
    }

    private static String str(Bundle b, String key) { CharSequence c = b == null ? null : b.getCharSequence(key); return c == null ? "" : c.toString().trim(); }
}
