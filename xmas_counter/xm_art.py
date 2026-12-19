# Christmas Counter - artwork and screens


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
N = _g.N
text_width = _g.text_width
draw_text = _g.draw_text
c = _g.c
lerp = _g.lerp
dim = _g.dim
setp = _g.setp
sprite = _g.sprite
pulse = _g.pulse
WHITE = _g.WHITE
RED = _g.RED
GREEN = _g.GREEN
DKGREEN = _g.DKGREEN
GOLD = _g.GOLD
YELLOW = _g.YELLOW
BROWN = _g.BROWN
SNOW = _g.SNOW
SKIN = _g.SKIN
LIGHTS = _g.LIGHTS
FONT = _g.FONT
BIG = _g.BIG
_t = _imp("xm_time")
state = _t.state
remaining = _t.remaining
advent_lit = _t.advent_lit
update = _t.update

SCROLL_MS = 65        # ms per pixel for scrolling text


# ---------------------------------------------------------------- shared artwork
TREE = ("...S...", "..GGG..", ".GGGGG.", "..GGG..", ".GGGGG.", "GGGGGGG", "...T...", "..TTT..")
BAUBLES = ((3, 2), (2, 3), (4, 4), (1, 5), (5, 5), (3, 5), (2, 4))


def tree(fb, ox, t):
    sprite(fb, TREE, ox, 0, {"S": YELLOW, "G": GREEN, "T": BROWN})
    star = lerp(GOLD, WHITE, pulse(t, 150))
    setp(fb, ox + 3, 0, star)
    for i, (x, y) in enumerate(BAUBLES):
        col = LIGHTS[(i + t // 400) % len(LIGHTS)]
        setp(fb, ox + x, y, dim(col, 0.5 + 0.5 * pulse(t, 200, i)))


def snowfall(fb, t, n=12, col=SNOW, skip=None):
    for i in range(n):
        x = (i * 11 + 5) % W
        speed = 160 + (i % 4) * 55
        y = ((t // speed) + i * 3) % H
        x += (t // (speed * 3) + i) % 2
        if skip is None or not skip(x, y):
            setp(fb, x % W, y, col)


def stars(fb, t, n=9):
    for i in range(n):
        x = (i * 13 + 2) % W
        y = (i * 5 + 1) % 6
        setp(fb, x, y, dim(c(200, 200, 255), 0.15 + 0.6 * pulse(t, 180 + i * 37, i * 1.7)))


def candy(x, y, t):
    return RED if ((x + y + t // 90) % 4) < 2 else WHITE


# ---------------------------------------------------------------- screen 1: tree + days
def scr_tree(fb, t):
    rem = remaining()
    days = rem // 86400
    tree(fb, 0, t)
    s = str(days)
    if len(s) <= 2:
        x = 7 if len(s) == 2 else 10
        draw_text(fb, s, x, 0, lambda px, py: candy(px, py, t), font=BIG)
        draw_text(fb, "DAY" if days == 1 else "DAYS", 17, 1, c(0, 200, 60))
    else:
        draw_text(fb, s, 9, 0, lambda px, py: candy(px, py, t), font=BIG)
        draw_text(fb, "D", 29, 1, c(0, 200, 60))


# ---------------------------------------------------------------- screen 2: lights + clock
def scr_clock(fb, t):
    rem = remaining()
    r = rem % 86400
    hh, mm, ss = r // 3600, (r % 3600) // 60, r % 60
    snowfall(fb, t, 6, c(40, 45, 70))
    for x in range(W):
        setp(fb, x, 6, DKGREEN if x % 2 else 0)
    for i in range(W // 2):
        col = LIGHTS[(i + t // 250) % len(LIGHTS)]
        setp(fb, i * 2, 7, dim(col, 0.45 + 0.55 * pulse(t, 140, i * 0.9)))
    blink = (rem % 2 == 0)
    s = "%02d:%02d:%02d" % (hh, mm, ss)
    if not blink:
        s = s.replace(":", " ")
    # spaces are 2 wide, colons 1: keeps the digits in place
    x = 2
    for ch in s:
        if ch == " ":
            x += 2
            continue
        draw_text(fb, ch, x, 0, WHITE if ch != ":" else GOLD)
        x += FONT[ch][0] + 1


# ---------------------------------------------------------------- screen 3: snowman + sleeps
SNOWMAN = (".RRR.", ".WWW.", ".WOW.", "BRRRB", "WWWWW", "WWWWW", ".WWW.")


def scroll_x(t, x0):
    return W - (t // SCROLL_MS) + 0 * x0


def scr_snowman(fb, t, msg=None):
    if msg is None:
        d = state["days"]
        msg = "%d SLEEP%s TO GO" % (d, "" if d == 1 else "S")
    for x in range(W):
        setp(fb, x, 7, c(70, 75, 95))
    snowfall(fb, t, 10, SNOW)
    x0 = 7
    draw_text(fb, msg, scroll_x(t, x0), 1, c(255, 255, 255), x0, W)
    sprite(fb, SNOWMAN, 1, 1, {"R": RED, "W": WHITE, "O": c(255, 110, 0), "B": BROWN})
    wave = (t // 400) % 2
    setp(fb, 0 if wave else 6, 3 if wave else 2, BROWN)


def dur_snowman(msg=None):
    if msg is None:
        d = state["days"] or 0
        msg = "%d SLEEP%s TO GO" % (d, "" if d == 1 else "S")
    return (W - 7 + text_width(msg) + 7) * SCROLL_MS


# ---------------------------------------------------------------- screen 4: sleigh
REINDEER_A = ("B.B...", ".BB...", "NBB...", ".BBBBB", ".B..B.")
REINDEER_B = ("B.B...", ".BB...", "NBB...", ".BBBBB", "..BB..")
SLEIGH = ("....W...", "...RR...", "...SS...", "Y..RRRR.", "YKKKKKKK", ".YYYYYY.")


def sleigh_msg(t=None):
    if state["xmas"]:
        return "HAPPY HOLIDAYS!"
    h = remaining() // 3600
    return "%d HOUR%s TO GO" % (h, "" if h == 1 else "S")


def scr_sleigh(fb, t):
    stars(fb, t)
    msg = sleigh_msg()
    x = W - t // SCROLL_MS
    deer = REINDEER_A if (t // 150) % 2 else REINDEER_B
    bob = (t // 300) % 2
    nose = c(255, 0, 0) if (t // 250) % 2 else c(120, 0, 0)
    sprite(fb, deer, x, 1 + bob, {"B": c(150, 85, 30), "N": nose})
    setp(fb, x + 6, 4 + bob, dim(GOLD, 0.6))
    setp(fb, x + 7, 4, dim(GOLD, 0.6))
    sprite(fb, SLEIGH, x + 8, 1, {"W": WHITE, "R": RED, "S": SKIN, "Y": GOLD, "K": c(150, 0, 0)})
    # sparkle trail behind the sleigh
    for i in range(4):
        sx = x + 16 + i * 2
        if (t // 100 + i) % 3 == 0:
            setp(fb, sx, 5 + (i % 2), dim(YELLOW, 0.8 - i * 0.15))
    draw_text(fb, msg, x + 26, 1, c(255, 220, 150))


def dur_sleigh():
    return (W + 26 + text_width(sleigh_msg())) * SCROLL_MS


# ---------------------------------------------------------------- screen 5: advent candles
CANDLE_COLORS = (c(110, 0, 190), c(110, 0, 190), c(255, 60, 150), c(110, 0, 190))


def scr_candles(fb, t):
    lit = advent_lit()
    for i in range(4):
        x = 1 + i * 4
        col = CANDLE_COLORS[i]
        for y in range(4, 7):
            setp(fb, x, y, col)
            setp(fb, x + 1, y, dim(col, 0.6))
        if i < lit:
            fl = (t // 110 + i * 3) % 5
            fx = x + (1 if fl == 2 else 0)
            setp(fb, fx, 3, c(255, 110, 0))
            if fl != 4:
                setp(fb, fx, 2, lerp(YELLOW, WHITE, pulse(t, 90, i)))
            # glow
            setp(fb, x - 1, 3, dim(c(255, 90, 0), 0.15 * pulse(t, 120, i)))
        else:
            setp(fb, x, 3, c(60, 60, 60))
    # green garland with berries
    for x in range(16):
        setp(fb, x, 7, GREEN if x % 3 else RED)
    days = state["days"]
    s = str(days)
    col = lambda px, py: lerp(GOLD, c(255, 240, 180), (py / 7.0) * pulse(t, 300))
    if len(s) <= 2:
        draw_text(fb, s, 31 - text_width(s, BIG), 0, col, font=BIG)
    else:
        draw_text(fb, s, 31 - text_width(s), 1, col)


# ---------------------------------------------------------------- party mode (25/26 Dec)
def scr_party_tree(fb, t):
    tree(fb, 0, t)
    msg = "MERRY CHRISTMAS!"
    off = (t // SCROLL_MS) % (text_width(msg) + 10)
    draw_text(fb, msg, 9 + 23 - off, 1, lambda px, py: candy(px, py, t), 9, W)
    draw_text(fb, msg, 9 + 23 - off + text_width(msg) + 10, 1, lambda px, py: candy(px, py, t), 9, W)
    snowfall(fb, t, 5, c(60, 60, 90), skip=lambda x, y: x < 8)


def scr_party_snowman(fb, t):
    scr_snowman(fb, t, "HO HO HO!")


def draw_error(fb, t):
    # waiting for / failed NTP: little tree + status
    tree(fb, 0, t)
    k = c(255, 30, 0) if state["err"] == "NTP" and (t // 500) % 2 else c(120, 120, 140)
    draw_text(fb, "NO TIME" if state["err"] == "NTP" else "SYNC...", 9, 1, k, 9, W)


COUNTDOWN = (
    (scr_tree, lambda: 5000),
    (scr_clock, lambda: 6000),
    (scr_snowman, dur_snowman),
    (scr_sleigh, dur_sleigh),
    (scr_candles, lambda: 5000),
)
PARTY = (
    (scr_party_tree, lambda: 8000),
    (scr_sleigh, dur_sleigh),
    (scr_party_snowman, lambda: dur_snowman("HO HO HO!")),
)


EXTRA = None          # set by __init__ to xm_ny.screens around New Year


def screens():
    if EXTRA:
        s = EXTRA()
        if s:
            return s
    return PARTY if state["xmas"] else COUNTDOWN


def render(fb, idx, t):
    for i in range(N):
        fb[i] = 0
    try:
        update()
        if state["secs"] is None:
            draw_error(fb, t)
            return
        scr = screens()
        scr[idx % len(scr)][0](fb, t)
    except Exception as e:
        print("xmas: render error", e)
        for i in range(N):
            fb[i] = 0
        draw_text(fb, "ERR", 1, 1, c(255, 0, 0))


def duration(idx):
    if state["secs"] is None:
        return 3000
    scr = screens()
    return scr[idx % len(scr)][1]()


def slide(out, old, new, k):
    for y in range(H):
        sy = y + k
        src, row = (old, sy) if sy < H else (new, sy - H)
        base, sb = y * W, row * W
        for x in range(W):
            out[base + x] = src[sb + x]

