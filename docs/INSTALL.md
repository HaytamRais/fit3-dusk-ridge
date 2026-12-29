# Install

You can install the watch face, the directions app, or both.

## Watch face

You need a Galaxy Fit3 (SM-R390) and an Android phone.

### 1. Get ready

1. Sync the band with Samsung Health, and charge it to at least 30%.
2. Set the phone to **24-hour time** and let the band sync.
3. Download [`Dusk_Ridge.bin`](../downloads/Dusk_Ridge.bin) to the phone.
4. Install [Fit3 App](https://github.com/yuriyurin/Fit3-App/releases). We used version 0.7.0b12. If Samsung's Auto Blocker stops the install, turn it off for this step only, then back on.

### 2. Connect Fit3 App

Galaxy Wearable keeps the band to itself, so it has to let go first.

1. In **Settings > Apps > Galaxy Wearable > Permissions**, set **Nearby devices** to **Don't allow**. Do the same for any Samsung app with "Fit3" in its name.
2. **Force stop** those apps.
3. Turn Bluetooth off, wait 10 seconds, and turn it on.
4. Open Fit3 App and choose your band. It's normal to see **Already paired**.

When it connects, Fit3 App sets the band's date, time and language, and the band may restart.

### 3. Send the face

1. Go to **Band > Installed** and wait for the list **On the band**.
2. If an older Dusk Ridge is there, switch to another face, then touch and hold the old one and choose **Delete from the band**. Every version uses face number 217.
3. Under **Saved in the app**, tap **Add a BIN watchface** and pick `Dusk_Ridge.bin`.
4. Tap the new face once. Keep the band beside the phone and the app open until the transfer ends. The app gives up after 3 minutes.

### 4. Go back to Galaxy Wearable

Weather, notifications and directions need this.

1. **Force stop** Fit3 App.
2. Set **Nearby devices** back to **Allow** for every app you changed.
3. Turn Bluetooth off, wait 10 seconds, and turn it on.
4. Open Galaxy Wearable and wait for the band to connect.
5. Open the band's own Weather app once, so it updates.

## Directions app

1. Download [`BandTurns-1.1.apk`](../downloads/BandTurns-1.1.apk) to the phone and install it.
2. Open Band Turns and follow its two setup steps. If Android blocks the second one, open **App info**, tap the three dots, choose **Allow restricted settings**, and try again.
3. Tap **Send a test to the band**.
4. In Galaxy Wearable, turn on **Band Turns** under **Band settings > Notifications > App notifications**. It may only be listed after the first test.
5. Start navigation in Google Maps.

## If something goes wrong

| Problem | Try this |
|---|---|
| Fit3 App keeps saying **Reconnecting** | Galaxy Wearable is probably still holding the band. Repeat step 2, or restart the phone and open Fit3 App first. |
| The band isn't listed | Allow **Nearby devices** for Fit3 App. The band's Bluetooth name must contain "Fit3" or "R390". |
| A message in Russian when you send the face | It probably says the list of faces (**список циферблатов**) is full. Delete a face you don't use from the band. |
| The sky doesn't match the time | Switch the phone to 24-hour time and sync. |
| Weather is blank | Open the band's Weather app. If that is empty too, check Galaxy Wearable and the phone's location setting. |
| The face looks broken | Switch to another face, then delete Dusk Ridge from the band. |
| No vibration for directions | Check that Band Turns is on in Galaxy Wearable's app notifications, then send a test. |

**Don't factory reset or unpair the band** as a first step, and don't use Fit3 App's **Firmware flasher**. Neither is needed here.

## Remove

- **Face:** switch to another face, then delete Dusk Ridge from the band.
- **Band Turns:** uninstall it like any other app.
