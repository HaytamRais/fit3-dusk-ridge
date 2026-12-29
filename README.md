# Dusk Ridge and Band Turns for the Galaxy Fit3

A living watch face for the Samsung Galaxy Fit3 (SM-R390), and a small Android app that puts Google Maps directions on the band. No firmware flashing.

![Three moments of Dusk Ridge: morning birds, sunset, and an owl in front of the moon](docs/images/live.gif)

| | What it does |
|---|---|
| **[Dusk Ridge](face/)** | A watch face whose sky follows the time. The sun and moon cross the sky, birds fly by day, bats and an owl come out at night. Shows date, weather, heart rate, steps and battery. |
| **[Band Turns](band-turns/)** | Sends each new Google Maps instruction to the band as a notification, with a vibration. Text only, no map. |

Both work on a real Galaxy Fit3 with firmware `R390XXU0AZA3`, paired with a Galaxy S26 Ultra. Nothing else has been tried.

## Install

**[Step-by-step guide](docs/INSTALL.md)**

| Download | For |
|---|---|
| [`Dusk_Ridge.bin`](downloads/Dusk_Ridge.bin) | the band, sent with the unofficial [Fit3 App](https://github.com/yuriyurin/Fit3-App) |
| [`BandTurns-1.1.apk`](downloads/BandTurns-1.1.apk) | the phone, Android 8 or later |

[`SHA256SUMS`](downloads/SHA256SUMS) lets you check that a download is intact.

> **Use at your own risk.** This is a hobby project, not affiliated with Samsung or Google. A faulty watch face can make a band restart or freeze. Sync your health data first, and keep one of Samsung's own faces on the band to switch back to.

## The whole day

![Dusk Ridge at each of the 24 hours](docs/images/24_hours.png)

| Time | What you see |
|---|---|
| 06:00 to 18:59 | Flocks of birds |
| 07:00 to 18:59 | The sun, rising on the left and setting on the right |
| 19:00 to 06:59 | The moon and stars |
| 19:00 to 05:59 | Bats, and an owl that blinks and looks around |
| All day | Two clouds, drifting slowly |

The sky changes once an hour. The dimmed always-on screen shows only the time and date, to save power.

## Build it yourself

Needs Python 3.10 or later.

```
pip install -r requirements.txt
python face/build.py
```

This draws everything, builds `build/Dusk_Ridge.bin` and checks it, in well under a minute. On Windows with Python 3.13 and Pillow 11.1.0, the result is identical to the download, byte for byte. With other fonts or Pillow versions, small differences are normal.

To build the phone app, see [band-turns/README.md](band-turns/README.md#build).

## What's in here

| Folder | Contents |
|---|---|
| [`face/`](face/) | Scripts that draw, build and check the watch face |
| [`band-turns/`](band-turns/) | Source of the Android app |
| [`docs/`](docs/) | [Install guide](docs/INSTALL.md) and [how the face works](docs/HOW_IT_WORKS.md) |
| [`downloads/`](downloads/) | Ready-to-install files |

## Known limits

- **24-hour time is needed.** In 12-hour mode the sky may be wrong in the afternoon.
- **Sunrise and sunset are fixed**, and the moon is always full. The face can't read the season or the moon's phase.
- **Some rare weather icons are guesses.** The band uses 24 weather codes, and only nine are documented. [See which](face/README.md#weather-codes).
- **A clear night may show a sun**, because the band seems to use one code for clear weather, day and night.
- **Battery use hasn't been measured.** Something is always moving while the screen is on, so expect more than with a still face.

## Credits

- [R390 Studio](https://github.com/yuriyurin/r390-studio) by yuriyurin, used to make the first still version of the face
- [Fit3 App](https://github.com/yuriyurin/Fit3-App) by yuriyurin, which sends faces to the band; its source also gave the known weather codes
- [FitFace Studio](https://github.com/satvikgosai/fitface-studio), whose format notes made the animations possible
- The [Oswald](https://fonts.google.com/specimen/Oswald) typeface (SIL Open Font License), used for the time

The scenery, animals and weather icons are original, drawn by the scripts in this repository. The battery icon was drawn by R390 Studio. No Samsung files, artwork or firmware are included. The code and docs were written with the help of Claude, an AI assistant.

## Licence

[MIT](LICENSE): use it, change it and share it, as long as you keep the copyright notice. The licence covers this project's own work. The battery icon drawn by R390 Studio and the Oswald typeface belong to their authors.

Samsung, Galaxy and Google Maps are trademarks of their owners.
