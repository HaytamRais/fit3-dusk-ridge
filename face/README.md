# Dusk Ridge

![Dusk Ridge in the morning, at sunset and at night](../docs/images/live.gif)

```
pip install -r requirements.txt
python face/build.py
```

Run both from the top folder of the repository. The result is `build/Dusk_Ridge.bin`, with preview pictures beside it. To put it on a band, see the [install guide](../docs/INSTALL.md).

## Steps of the build

| Step | Script | Does |
|---|---|---|
| 0 | [`base/`](base/) | The first, still face. Made in R390 Studio and included, so you can skip this. |
| 1 | [`src/sky.py`](src/sky.py) | Draws the 24 skies |
| 2 | [`src/life.py`](src/life.py) | Adds animals, clouds and weather |
| 3 | [`src/player.py`](src/player.py) | Plays the finished file on the PC, and makes the thumbnail |
| 4 | [`src/validate.py`](src/validate.py) | Checks that the file is well formed |
| 5 | [`src/check_hours.py`](src/check_hours.py) | Checks animals, covers and memory for all 24 hours |

[`src/make_images.py`](src/make_images.py) makes the pictures in these docs. [How the face works](../docs/HOW_IT_WORKS.md) explains the ideas behind it.

## Change something

| To change | Look for |
|---|---|
| Sky colours | `SK` in `sky.py`, one set of colours for each hour |
| Path of the sun and moon | `body()` in `sky.py` |
| Hills and tree | `ridge()` and `limb()` in `sky.py` |
| Number, size and path of birds or bats | the `flock(...)` calls in `life.py` |
| Hours when birds appear | `day` in `life.py`, and the same hours in `check_hours.py` |
| Speed of an animation | the last number of each `anim(...)`, in milliseconds per picture |
| Weather icons | `draw()` in `weather_icons.py` |
| Position of the time or date | open `base/base.r390face.zip` in [R390 Studio](https://yuriyurin.github.io/r390-studio/), build a BIN there, and save it as `base/base.bin` |

Keep the layers of the base in the same order, because the later steps find them by position. Run the build after every change: it stops if a check fails.

**Don't open the finished face in R390 Studio to edit it.** The Studio can't make hourly pictures, so a file built there would lose the sky.

## Weather codes

![The weather icons](../docs/images/weather_icons.png)

The band gives a number from 0 to 23. Nine of them appear in Fit3 App's source:

| Code | Weather | Code | Weather |
|---|---|---|---|
| 0 | Clear | 8 | Thunderstorm |
| 1 | Partly cloudy | 13 | Snow |
| 2 | Cloudy | 16 | Freezing rain |
| 3 | Fog | 21 | Heavy rain |
| 5 | Rain | | |

The other codes are our best guess. If your band shows the wrong icon, please open an issue saying what the weather was, what the band's own Weather app showed, and which icon you saw. The list is `CODES` in `weather_icons.py`.
