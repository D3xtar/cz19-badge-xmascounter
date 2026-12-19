# Christmas Counter - New Year mode (27 Dec - 1 Jan): countdown + fireworks
# Only imported around New Year, so it costs no memory the rest of the year.
import math


def _imp(n):
    # import a sibling module of this app package (falls back to a plain import)
    p = __name__.rfind(".")
    if p > 0:
        try:
            return __import__(__name__[:p] + "." + n, None, None, (n,))
        except ImportError:
            pass
    return __import__(n)


_g = _imp("xm_gfx")
W = _g.W
H = _g.H
c = _g.c
dim = _g.dim
lerp = _g.lerp
setp = _g.setp
pulse = _g.pulse
draw_text = _g.draw_text
text_width = _g.text_width
FONT = _g.FONT
BIG = _g.BIG
WHITE = _g.WHITE
GOLD = _g.GOLD
state = _imp("xm_time").state

SCROLL_MS = 65
PERIOD = 1900         # ms per rocket: rise + burst
RISE = 450            # ms the rocket climbs
DIRS = tuple((math.cos(k * 0.6283), math.sin(k * 0.6283)) for k in range(10))
FW = (c(255, 40, 40), c(255, 200, 0), c(60, 160, 255), c(0, 255, 120),
      c(255, 0, 220), c(255, 255, 255), c(255, 120, 0))


def _h(n):
    # tiny hash on small ints (no bignums on MicroPython)
    n = (n * 75 + 74) % 65537
    return (n * 75 + 74) % 65537


# ---------------------------------------------------------------- fireworks
def fireworks(fb, t, x0=0, x1=W, n=3, size=1.0):
    """n rockets between x0 and x1. Pure function of t, so transitions work."""
    for i in range(n):
        tt = t + i * (PERIOD // n) + i * 137
        cyc, p = tt // PERIOD, tt % PERIOD
        hs = _h(cyc * 7 + i * 31)
        x = x0 + hs % max(1, x1 - x0)
        top = 1 + (hs >> 3) % 3
        if p < RISE:
            y = H - 1 - (H - 1 - top) * p // RISE
            setp(fb, x, y, GOLD)
            setp(fb, x, y + 1, dim(GOLD, 0.35))
            continue
        q = (p - RISE) / float(PERIOD - RISE)
        if q < 0.1:
            setp(fb, x, top, WHITE)
        r = 0.6 + 3.8 * size * (1 - (1 - q) * (1 - q))
        drop = 2.5 * q * q
        f = 1.0 - q
        if q > 0.7 and (p // 70 + i) % 2:
            col = dim(WHITE, f)        # crackle at the end
        else:
            col = dim(FW[(hs >> 5) % len(FW)], f)
        for dx, dy in DIRS:
            setp(fb, int(x + dx * r + 0.5), int(top + dy * r * 0.8 + drop + 0.5), col)


def confetti(fb, t, y0, y1, n=8):
    for i in range(n):
        hs = _h(i * 13 + t // 300)
        setp(fb, hs % W, y0 + (hs >> 4) % (y1 - y0 + 1), dim(FW[(hs >> 6) % len(FW)], 0.25 + 0.5 * pulse(t, 90, i)))


def _num(fb, s, x, y, col, font=None):
    draw_text(fb, s, x, y, col, font=font or FONT)


# ---------------------------------------------------------------- countdown (27-31 Dec)
def scr_days(fb, t):
    fireworks(fb, t, 0, 12, 2, 0.8)
    d = state["ny_days"]
    s = str(d)
    _num(fb, s, 13 - text_width(s, BIG) // 2 if d > 9 else 12, 0, lambda px, py: lerp(GOLD, WHITE, py / 7.0), BIG)
    draw_text(fb, "DAY" if d == 1 else "DAYS", 18, 1, c(120, 180, 255))


def scr_clock(fb, t):
    r = state["ny_secs"]
    s = "%d:%02d:%02d" % (r // 3600, (r % 3600) // 60, r % 60)
    w = text_width(s)
    x = (W - w) // 2
    for ch in s:
        if ch == ":":
            col = GOLD if r % 2 == 0 else dim(GOLD, 0.25)
        else:
            col = WHITE
        draw_text(fb, ch, x, 0, col)
        x += FONT[ch][0] + 1
    confetti(fb, t, 6, 7, 7)


def msg_hours():
    h = state["ny_secs"] // 3600
    return "%d HOUR%s TO %d" % (h, "" if h == 1 else "S", state["year"])


def scr_scroll(fb, t):
    fireworks(fb, t, 0, W, 2, 0.7)
    for i in range(len(fb)):
        fb[i] = dim(fb[i], 0.45) if fb[i] else 0
    draw_text(fb, msg_hours(), W - t // SCROLL_MS, 1, c(255, 230, 160))


def dur_scroll():
    return (W + text_width(msg_hours())) * SCROLL_MS


def scr_show(fb, t):
    fireworks(fb, t, 0, W, 5, 1.0)


# ---------------------------------------------------------------- last minute
def scr_final(fb, t):
    s = state["ny_secs"]
    n = 1 + (60 - s) // 15
    fireworks(fb, t, 0, 9, n, 0.6)
    fireworks(fb, t + 700, 23, W, n, 0.6)
    txt = str(s)
    x = (W - text_width(txt, BIG)) // 2
    if s <= 10:
        col = lerp(WHITE, GOLD, ((t % 1000) / 1000.0))
    else:
        col = c(255, 230, 160)
    _num(fb, txt, x, 0, col, BIG)


# ---------------------------------------------------------------- 1 January
def _rainbow(px, py, t):
    return FW[(px // 2 + t // 120) % 5]


def scr_happy(fb, t):
    fireworks(fb, t, 0, W, 3, 0.9)
    for i in range(len(fb)):
        fb[i] = dim(fb[i], 0.5) if fb[i] else 0
    msg = "HAPPY NEW YEAR %d!" % state["year"]
    draw_text(fb, msg, W - t // SCROLL_MS, 1, lambda px, py: _rainbow(px, py, t))
    sod = state["sod"]
    if sod < 3:                       # flash at midnight
        f = 1.0 - (sod * 1000 + t % 1000) / 3000.0
        for i in range(len(fb)):
            fb[i] = lerp(fb[i], WHITE, f * 0.8)


def dur_happy():
    return (W + text_width("HAPPY NEW YEAR %d!" % state["year"])) * SCROLL_MS


def scr_year(fb, t):
    fireworks(fb, t, 0, W, 4, 1.0)
    for i in range(len(fb)):
        fb[i] = dim(fb[i], 0.4) if fb[i] else 0
    s = str(state["year"])
    _num(fb, s, (W - text_width(s, BIG)) // 2, 0, lambda px, py: _rainbow(px, py, t), BIG)


NEWYEAR = (
    (scr_days, lambda: 5000),
    (scr_clock, lambda: 6000),
    (scr_scroll, dur_scroll),
    (scr_show, lambda: 6000),
)
FINAL = ((scr_final, lambda: 60000),)
HAPPY = (
    (scr_happy, dur_happy),
    (scr_year, lambda: 6000),
)


def screens():
    if state["nyparty"]:
        return HAPPY
    if state["ny"]:
        return FINAL if state["ny_secs"] <= 60 else NEWYEAR
    return None
