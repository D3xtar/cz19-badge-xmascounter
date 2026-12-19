# CZ19 Badge – Christmas Counter

A Christmas countdown app for the CampZone 2019 badge (the 32x8 RGB LED matrix "I-Pane").

The CZ19 badge is not dead!

## Screens


### Christmas mode (2 Januari - 26 December)
1. Christmas tree + days to go (candy cane digits)
2. Christmas lights + hours:minutes:seconds
3. Snowman + "X SLEEPS TO GO"
4. Sleigh with Rudolph + "X HOURS TO GO"
5. Advent candles (one more lights up every Advent Sunday) + days

On 25 and 26 December it switches to party mode.

### New Year mode (27 December - 1 January)
1. Fireworks + days to New Year
2. Countdown clock to midnight (hours:minutes:seconds)
3. "X HOURS TO 2027" scrolling over fireworks
4. Full-screen fireworks show

In the last minute a big seconds countdown takes over, with more and more fireworks.
At midnight the screen flashes, and all of 1 January shows "HAPPY NEW YEAR" and the new year.
From 2 January it counts down to next Christmas again.

The New Year screens live in `xm_ny.py`, which is only imported from 27 December to 1 January to save memory.

## Buttons
- **A**: next screen
- **UP / DOWN**: brightness
- **B**: back to the launcher

## Install
Copy the `xmas_counter` folder (all five files) to `/lib/xmas_counter/` on the badge, for example with
[WebSerial](https://webserial.curious.supplies) (Chrome/Edge), or install it from the
[Hatchery](https://hatchery.badge.team) (category "CampZone 2019").

The badge needs WiFi: the time comes from a small built-in NTP client (`pool.ntp.org`).

## Settings
- Time zone and NTP: top of `xm_time.py` (default CET with EU daylight saving)
- Scroll speed: `SCROLL_MS` in `xm_art.py` and `xm_ny.py`
- Frame rate: `FRAME_MS` in `__init__.py`

## Notes for badge developers
- `rgb.frame()` expects colours as `0xRRGGBBAA` (alpha `0xFF`), not `0x00RRGGBB` as the docs say.
- The MicroPython heap is only about 88 KB, so the app is split into small modules that are imported one by one with `gc.collect()` in between.

Greetz! [CBJ]D3xtar
