package lab.fit3.turns;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.Context;

/** Posts an ordinary notification, which Galaxy Wearable can pass to the band. */
final class Alerts {
    private static int id;

    static boolean normal(Context c) { return c.getSharedPreferences("settings", Context.MODE_PRIVATE).getBoolean("normal", false); }
    static void setNormal(Context c, boolean v) { c.getSharedPreferences("settings", Context.MODE_PRIVATE).edit().putBoolean("normal", v).apply(); }

    /** Android fixes a channel's sound and vibration when it is made, so each style has its own. */
    private static String channel(Context c, NotificationManager m) {
        boolean normal = normal(c);
        NotificationChannel ch = new NotificationChannel(normal ? "turns_normal" : "turns_gentle", normal ? "Directions, normal alert" : "Directions, gentle on phone", NotificationManager.IMPORTANCE_HIGH);
        ch.enableVibration(true);
        if (!normal) { ch.setSound(null, null); ch.setVibrationPattern(new long[] { 0, 1 }); }   // counts as an alert, but is barely felt on the phone
        m.deleteNotificationChannel("turns");                     // version 1.0 used a silent one
        m.createNotificationChannel(ch);
        return ch.getId();
    }

    static synchronized boolean send(Context c, String title, String text) {
        NotificationManager m = c.getSystemService(NotificationManager.class);
        String channel = channel(c, m);
        if (!m.areNotificationsEnabled()) return false;
        Notification n = new Notification.Builder(c, channel).setSmallIcon(R.drawable.turn).setContentTitle(title).setContentText(text)
                .setStyle(new Notification.BigTextStyle().bigText(text)).setShowWhen(true).setTimeoutAfter(10 * 60_000L).build();
        int old = id; id = old == 1 ? 2 : 1;                      // a new id each time: the band treats it as a new alert
        m.cancel(old); m.notify(id, n);
        return true;
    }

    static void clear(Context c) { NotificationManager m = c.getSystemService(NotificationManager.class); m.cancel(1); m.cancel(2); }
}
