package lab.fit3.turns;

public class TurnTest {
    static int bad;
    static void ok(String what, boolean v) { System.out.println((v ? "ok    " : "FAIL  ") + what); if (!v) bad++; }
    public static void main(String[] a) {
        ok("metres", TurnLogic.meters("200 m") == 200); ok("km comma", TurnLogic.meters("1,2 km") == 1200); ok("feet", TurnLogic.meters("500 ft") == 152);
        ok("no-break space", TurnLogic.meters(TurnLogic.clean("350\u00a0m")) == 350); ok("narrow space", TurnLogic.meters(TurnLogic.clean("350\u202fm")) == 350);
        ok("arabic digits", TurnLogic.meters(TurnLogic.clean("\u0662\u0660\u0660 \u0645")) == 200); ok("minutes are not metres", TurnLogic.meters("12 min") == -1); ok("none", TurnLogic.meters("Rue 12 Mai") == -1);
        for (String[] w : new String[][] { { "Turn right onto Main St", "Turn left onto Oak Ave", "12 min \u00b7 3.4 km \u00b7 14:32 ETA", "11 min \u00b7 3.1 km \u00b7 14:31 ETA" }, { "Tournez \u00e0 droite sur Rue 5", "Tournez \u00e0 gauche", "12 min \u00b7 3,4 km \u00b7 14:32", "1 h 2 min \u00b7 3,1 km \u00b7 14 h 31" } }) {
            TurnLogic l = new TurnLogic(); long t = 100_000;
            ok("first instruction alerts", l.update("600 m", w[0], t));
            ok("counting down is quiet", !l.update("550 m", w[0], t += 9000) && !l.update("300 m", w[0], t += 9000));
            ok("close to the turn alerts once", l.update("70 m", w[0], t += 9000) && !l.update("40 m", w[0], t += 9000) && !l.update("10 m", w[0], t += 9000));
            ok("same words, new far distance is a new turn", l.update("400 m", w[0], t += 9000));
            ok("new instruction too soon waits, then alerts", !l.update("250 m", w[1], t += 1000) && l.update("240 m", w[1], t += 4000));
            TurnLogic e = new TurnLogic(); t = 100_000;
            ok("instruction in title alerts", e.update(w[0], w[2], t)); ok("arrival time ticking is quiet", !e.update(w[0], w[3], t += 60_000));
        }
        TurnLogic h = new TurnLogic(); h.update("Tout droit", "59 min \u00b7 14:32", 100_000);
        ok("minutes turning into hours is quiet", !h.update("Tout droit", "1 h 20 min \u00b7 14 h 31", 160_000) && !h.update("Tout droit", "1 h \u00b7 2:31 PM", 220_000));
        TurnLogic l = new TurnLogic();
        ok("numbers only is quiet", !l.update("200 m", "3 min", 1)); ok("empty is safe", !l.update(null, null, 1));
        ok("starts close: one alert", l.update("50 m", "Head north", 100_000) && !l.update("40 m", "Head north", 110_000));
        l.reset(); ok("new trip alerts again", l.update("50 m", "Head north", 111_000));
        String real = "600 m \u00b7 At the roundabout, continue straight onto Av. des Forces Arm\u00e9es Royales/P2303";
        String[] o = TurnLogic.layout(real, "", "Arrive 22:52");
        ok("real Maps text is split for the band", o[0].equals("600 m") && o[1].equals("At the roundabout, continue straight onto Av. des Forces Arm\u00e9es Royales/P2303\nArrive 22:52"));
        o = TurnLogic.layout("1,2 km \u00b7 Tournez \u00e0 droite", null, null); ok("French is split", o[0].equals("1,2 km") && o[1].equals("Tournez \u00e0 droite"));
        o = TurnLogic.layout("Head north on Rue 5", "", "Arrive 22:52"); ok("no distance", o[0].equals("Directions") && o[1].equals("Head north on Rue 5\nArrive 22:52"));
        o = TurnLogic.layout("200 m", "Turn left", ""); ok("already split", o[0].equals("200 m") && o[1].equals("Turn left"));
        TurnLogic r = new TurnLogic(); int n = 0; long t = 100_000;
        for (int d = 700; d >= 0; d -= 10) { if (r.update(real.replace("600", "" + d), "", t)) n++; t += 7000; }
        ok("walking 700 m to a real turn alerts twice, got " + n, n == 2);
        System.out.println(bad == 0 ? "ALL PASSED" : bad + " FAILED"); System.exit(bad == 0 ? 0 : 1);
    }
}
