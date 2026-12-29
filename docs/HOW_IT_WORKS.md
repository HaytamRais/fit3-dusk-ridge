# How the face works

A Fit3 watch face is a single `.bin` file of up to 4 MiB. It holds pictures and a list of widgets. The face contains no code: each widget is a small record that says what to draw, where, and which live value drives it.

This page covers what Dusk Ridge does with that. For the format itself, see FitFace Studio's [format notes](https://github.com/satvikgosai/fitface-studio/blob/main/docs/bin-format.md).

## Widgets used

| Type | Name | What it does | Used for |
|---|---|---|---|
| 1 | Static | Draws one picture | Base sky, heart and steps icons |
| 3 | Sprite | Picks a picture by a live value | Hourly sky, covers, time digits, battery, weather icon |
| 4 | Animation | Loops through pictures, forever | Birds, bats, owl, clouds |
| 5 | Pair | Draws a live number | Heart rate, steps, battery |
| 13 | Comp | Joins text and live values | Date, temperature |

## Live values used

| Source | Value |
|---|---|
| 1 | Hour, 0 to 23 |
| 2, 3 and 10, 11 | Digits of the hour and minute |
| 17, 18, 21 | Weekday, day, month |
| 29 | Steps |
| 37 | Battery |
| 41 | Heart rate |
| 62 | Temperature |
| 69 | Weather code, 0 to 23 |

## The moving sky

The sky is one Sprite with 24 pictures, driven by the hour. Each is a full 256 × 402 picture with its own 256 colours, which takes half the space of a 16-bit picture. Extra colours are reserved for the area around the sun or moon, so its glow stays smooth.

## Animals that know the time

An Animation can't be switched on or off by the hour: it always plays. So each one sits under a **cover**, a Sprite driven by the hour.

```
top      clouds, date, time, icons, numbers
         cover    clear when the animal should be seen,
                  a cut-out of this hour's sky when it should not
         animal   always playing
bottom   sky      this hour's picture
```

The cut-outs are copied from the sky with the same colours, so a hidden animal leaves no visible edge. `check_hours.py` compares every cover with the sky behind it, for all 24 hours.

## Keeping it within limits

**File size.** The face is 4,073,103 bytes, and the limit is 4,194,304. That leaves 121,201 bytes, so adding much more means removing something. Two things keep it down:

- animals and clouds use one byte per pixel, as levels of transparency of a single colour
- empty rows are trimmed from the digit pictures

**Memory.** For each widget, the band keeps its largest picture in memory. We add those up and compare the total with 725,188 bytes, the heaviest of Samsung's own faces in the notes above.

| Screen | Memory |
|---|---|
| Main | 342,588 bytes |
| Always-on | 134,244 bytes |

A face that needs too much memory could make the band restart over and over, so the build stops if this limit is passed.

## What the checks can't show

The checks prove that the file is consistent and that the right things appear at each hour. They can't show the band's real font, smoothness or battery use. Those need a real band.
