# Band Turns

Google Maps doesn't show up in Galaxy Wearable's list of apps that may notify the band. Band Turns fills that gap: it reads the directions Google Maps shows in its phone notification, and posts each new turn as an ordinary notification of its own. Galaxy Wearable passes that on to the band.

To install it, see the [install guide](../docs/INSTALL.md#directions-app).

## When it alerts

- when the instruction changes
- once more within 80 m of the turn
- never more than once every 4 seconds

The distance goes in the title, because the band only has room for about 12 characters there. By default the phone itself barely buzzes. You can change that in the app.

## Privacy

- **It has no internet permission**, so it can't send anything anywhere.
- Android's notification access covers every app's notifications. [`MapsListener.java`](src/lab/fit3/turns/MapsListener.java) ignores everything that isn't from Google Maps.
- Directions are kept in memory only, never saved.

## Limits

- Text only: no map and no arrow.
- It depends on how Google Maps words its notification. If turns are missed, **Last directions from Google Maps** in the app shows what was received.
- Distances are recognised in English, French and Arabic. Other languages may not work.

## Build

The build runs on Windows and doesn't need Android Studio. Put these in `tools/apk` at the top of the repository:

| File | From |
|---|---|
| `jdk/<version>/` | [Eclipse Temurin JDK 17](https://adoptium.net/temurin/releases/?version=17) |
| `aapt2.exe` | inside the Windows jar of `com.android.tools.build:aapt2`, on [Google's Maven repository](https://maven.google.com/web/index.html) |
| `r8.jar` | `com.android.tools:r8`, same place |
| `apksig.jar` | `com.android.tools.build:apksig`, same place |
| `android.jar` | Android 15 library, `org.robolectric:android-all` on [Maven Central](https://repo1.maven.org/maven2/org/robolectric/android-all/) |

Then run:

```
python band-turns/build.py
```

It runs the tests first, then makes `dist/BandTurns.apk`.

The first build creates a signing key in `band-turns/signing/`, which Git ignores. **Keep that folder private and backed up.** An update only installs over an app signed with the same key, so an app you build yourself won't install over the one in `downloads/`. Uninstall that one first.

## Code

| File | Does |
|---|---|
| [`TurnLogic.java`](src/lab/fit3/turns/TurnLogic.java) | Decides when to alert, and splits the text for the band |
| [`MapsListener.java`](src/lab/fit3/turns/MapsListener.java) | Reads the Google Maps notification |
| [`Alerts.java`](src/lab/fit3/turns/Alerts.java) | Posts the notification |
| [`MainActivity.java`](src/lab/fit3/turns/MainActivity.java) | The setup screen |
| [`TurnTest.java`](test/lab/fit3/turns/TurnTest.java) | Tests, run on the PC |
