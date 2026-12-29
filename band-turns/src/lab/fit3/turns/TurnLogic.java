package lab.fit3.turns;

import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Decides when a change in the Google Maps notification deserves a buzz on the wrist. Plain Java, so it is tested on the PC. */
final class TurnLogic {
    static final int NEAR_M = 80;               // a second alert when the turn is this close
    static final long MIN_GAP_MS = 4000;        // never alert more often than this
    private static final String NUM = "(\\d+(?:[.,]\\d+)?)";
    private static final String END = "(?![\\p{L}\\p{N}])";
    private static final Pattern DIST = Pattern.compile("(?<![\\p{N}.,:])" + NUM + "\\s*(km|mi|yd|ft|pi|m|\u0643\u0645|\u0645)\\.?" + END, Pattern.CASE_INSENSITIVE);
    private static final Pattern TIME = Pattern.compile("\\d+\\s*h\\s*\\d+\\s*min" + END + "|\\d{1,2}\\s*[:h]\\s*\\d{2}(\\s*[ap]\\.?m\\.?)?" + END + "|\\d+\\s*(hours?|heures?|hr|h|minutes?|mins?|sec|s|j|d|\u0633|\u062f)\\.?" + END, Pattern.CASE_INSENSITIVE);

    private static final Pattern LEAD = Pattern.compile("^(" + DIST.pattern() + ")\\s*[\u00b7\u2022|:\u2013\u2014-]\\s*(?=\\S)", Pattern.CASE_INSENSITIVE);

    String reason = "";                         // why the last update was sent
    private String lastKey = "";
    private int lastDist = -1;
    private boolean nearSent;
    private long lastAlert;

    /** true when this title and text should be sent to the band now */
    boolean update(String title, String text, long now) {
        String t = clean(title), b = clean(text), key = words(t) + "|" + words(b);
        if (key.equals("|")) return false;                       // only numbers: nothing to tell yet
        int d = meters(t); if (d < 0) d = meters(b);
        boolean fresh = !key.equals(lastKey) || (d >= 0 && lastDist >= 0 && d > lastDist + 150);
        boolean near = d >= 0 && d <= NEAR_M;
        if (!fresh && (!near || nearSent)) { if (d >= 0) lastDist = d; return false; }
        if (lastAlert != 0 && now - lastAlert < MIN_GAP_MS) return false;    // state is untouched, so the next update tries again
        reason = !key.equals(lastKey) ? "new instruction" : fresh ? "next turn" : "close";
        lastKey = key; lastAlert = now; nearSent = near; lastDist = d;
        return true;
    }

    void reset() { lastKey = ""; lastDist = -1; nearSent = false; lastAlert = 0; }

    /** {title, text} for the band, whose title line only has room for about 12 characters */
    static String[] layout(String title, String text, String extra) {
        String t = clean(title), b = clean(text), x = clean(extra);
        Matcher m = LEAD.matcher(t);
        if (m.find()) { b = join(t.substring(m.end()), b); t = m.group(1).trim(); }
        else if (t.length() > 14) { b = join(t, b); t = "Directions"; }
        b = join(b, x);
        return new String[] { t.isEmpty() ? "Directions" : t, b };
    }
    private static String join(String a, String b) { return a.isEmpty() ? b : b.isEmpty() ? a : a + "\n" + b; }

    static boolean hasDistance(String s) { return meters(clean(s)) >= 0; }

    static String clean(String s) {
        if (s == null) return "";
        StringBuilder o = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (Character.getType(c) == Character.FORMAT) continue;          // invisible direction marks
            if (Character.isDigit(c)) o.append((char) ('0' + Character.digit(c, 10)));
            else if (c == '\u066b') o.append('.');
            else o.append(Character.isWhitespace(c) || Character.isSpaceChar(c) ? ' ' : c);
        }
        return o.toString().replaceAll(" +", " ").trim();
    }

    /** the first distance in the text, in metres, or -1 */
    static int meters(String s) {
        Matcher m = DIST.matcher(s);
        if (!m.find()) return -1;
        double v = Double.parseDouble(m.group(1).replace(',', '.'));
        switch (m.group(2).toLowerCase(Locale.ROOT)) {
            case "km": case "\u0643\u0645": v *= 1000; break;
            case "mi": v *= 1609.34; break;
            case "yd": v *= 0.9144; break;
            case "ft": case "pi": v *= 0.3048; break;
            default: break;
        }
        return (int) Math.min(v, 1e8);
    }

    /** what is left when distances, durations and clock times are taken out */
    private static String words(String s) {
        s = TIME.matcher(DIST.matcher(s).replaceAll(" ")).replaceAll(" ");
        return s.replaceAll("[^\\p{L}\\p{N}]+", " ").trim().toLowerCase(Locale.ROOT);
    }
}
