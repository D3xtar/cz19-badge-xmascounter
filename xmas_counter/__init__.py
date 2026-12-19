# ------------------------------------------------------------------------
#  The CZ19 Badge is not dead!
#
#  Years after the last CampZone, this little 32x8 gadget still lights up,
#  and CampZone is still dearly missed.
#
#  Shoutouts:
#   - [CBJ]Brain
#   - Clan Badjas
#   - The Hatchery / Curious Supplies team, for making this badge
#   - The old CampZone Crew, for so many great memories
#   - Everybody who was once part of these memories
#
#  Merry Christmas and a happy new year to everyone still running one of
#  these! May your LEDs stay bright, your WiFi stay connected and your
#  snake never bite its own tail. See you on the field (someday).
#
#  Greetz! [CBJ]D3xtar
# ------------------------------------------------------------------------


# Christmas Counter - CampZone 2019 badge 
# Counts down to Christmas with 5 screens, each with its own artwork:
#   1. Christmas tree + days (candy cane digits)
#   2. Christmas lights + hours:minutes:seconds
#   3. Snowman + "X SLEEPS TO GO"
#   4. Sleigh with Rudolph + "X HOURS TO GO"
#   5. Advent candles (one more lights up every Advent Sunday) + days
# On 25 and 26 December it switches to party mode. From 27 to 31 December it
# counts down to New Year with fireworks (xm_ny.py), with a big seconds
# countdown in the last minute and "HAPPY NEW YEAR" on 1 January. From
# 2 January it counts down to next Christmas again. Time comes from a small built-in NTP client; local
# time is CET with automatic EU daylight saving.
#
# Buttons: A = next screen, UP/DOWN = brightness, B = back to launcher.
#


import time
import gc

try:
    import rgb
    import buttons
    import defines
    ON_BADGE = True
except ImportError:
    ON_BADGE = False

FRAME_MS = 50         # ~20 fps
# Other settings: time zone / NTP in xm_time.py, scroll speed in xm_art.py.


def _imp(n):
    # import a module from this app package (falls back to a plain import)
    try:
        return __import__(__name__ + "." + n, None, None, (n,))
    except ImportError:
        return __import__(n)


# ---------------------------------------------------------------- badge loop
_flags = {"next": False, "exit": False}


def _btn(name):
    def cb(pressed):
        if not pressed:
            return
        if name == "A":
            _flags["next"] = True
        elif name == "B":
            _flags["exit"] = True
        else:
            b = rgb.getbrightness() + (3 if name == "UP" else -3)
            rgb.setbrightness(max(1, min(30, b)))
    return cb


def _load_ny(A, T):
    # New Year screens are only imported from 27 Dec to 1 Jan (saves memory)
    s = T.state
    if A.EXTRA is None and (s["ny"] or s["nyparty"]):
        gc.collect()
        try:
            A.EXTRA = _imp("xm_ny").screens
            print("xmas: new year mode, free", gc.mem_free())
        except Exception as e:
            print("xmas: xm_ny", e)
        gc.collect()


def _push(fb):
    try:
        rgb.frame(fb)
    except Exception:
        rgb.image(fb, (0, 0), (32, 8))


def main():
    rgb.clear()
    rgb.background((0, 0, 0))
    gc.collect()
    T = _imp("xm_time")
    gc.collect()
    A = _imp("xm_art")
    gc.collect()
    N = A.N
    render, duration, slide, screens = A.render, A.duration, A.slide, A.screens
    sync_time, clock = T.sync_time, T.clock
    _ticks, _tdiff = T._ticks, T._tdiff
    print("xmas: loaded, free", gc.mem_free())

    try:
        import uinterface
        uinterface.connect_wifi()
    except Exception as e:
        print("xmas: wifi", e)

    for name, btn in (("A", defines.BTN_A), ("B", defines.BTN_B),
                      ("UP", defines.BTN_UP), ("DOWN", defines.BTN_DOWN)):
        buttons.register(btn, _btn(name))

    rgb.clear()
    try:
        rgb.disablecomp()
    except Exception:
        pass

    print("xmas: start")
    fb = [0] * N
    render(fb, 0, 0)
    _push(fb)
    sync_time()
    last_sync = _ticks()
    T.update()
    _load_ny(A, T)
    gc.collect()

    fb, old, out = [0] * N, [0] * N, [0] * N
    idx = 0
    start = _ticks()
    cur = None
    while not _flags["exit"]:
        t0 = _ticks()
        T.update()
        sc = screens()
        if sc is not cur:             # mode changed (e.g. midnight): start over
            cur = sc
            idx = 0
            start = t0
        el = _tdiff(t0, start)
        if el >= duration(idx) or _flags["next"]:
            _flags["next"] = False
            nxt = (idx + 1) % len(screens())
            wait = T.RETRY_MS if clock["base"] is None else T.RESYNC_MS
            if _tdiff(t0, last_sync) > wait:
                sync_time()
                last_sync = _ticks()
            _load_ny(A, T)
            gc.collect()
            for k in range(1, A.H + 1):
                render(old, idx, el + k * FRAME_MS)
                render(fb, nxt, k * FRAME_MS)
                slide(out, old, fb, k)
                _push(out)
                time.sleep_ms(FRAME_MS)
            idx = nxt
            start = _ticks()
            continue
        render(fb, idx, el)
        _push(fb)
        time.sleep_ms(max(1, FRAME_MS - _tdiff(_ticks(), t0)))

    try:
        rgb.enablecomp()
    except Exception:
        pass
    rgb.clear()
    import system
    system.launcher()



if ON_BADGE:
    main()