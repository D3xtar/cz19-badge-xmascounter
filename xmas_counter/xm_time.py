# Christmas Counter - time keeping (NTP, CET/CEST, countdown state)
import time

TZ_HOURS = 1          # standard time offset from UTC (CET = 1)
EU_DST = True         # add one hour between last Sunday of March and last Sunday of October
NTP_HOST = "pool.ntp.org"
RESYNC_MS = 6 * 3600 * 1000   # re-sync NTP every 6 hours
RETRY_MS = 30000              # retry interval while there is no time yet

# ---------------------------------------------------------------- ticks
if hasattr(time, "ticks_ms"):
    _ticks = time.ticks_ms
    _tdiff = time.ticks_diff
    _tadd = time.ticks_add
else:  # desktop simulator
    def _ticks():
        return int(time.time() * 1000)

    def _tdiff(a, b):
        return a - b

    def _tadd(a, b):
        return a + b

# ---------------------------------------------------------------- date & time
def days_from_civil(y, m, d):
    """Days since 1970-01-01 for a Gregorian date (epoch independent of the platform)."""
    y -= 1 if m <= 2 else 0
    era = (y if y >= 0 else y - 399) // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def civil_from_days(z):
    z += 719468
    era = (z if z >= 0 else z - 146096) // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    return yoe + era * 400 + (1 if m <= 2 else 0), m, d


def _last_sunday(y, m):
    d = days_from_civil(y, m, 31)          # March and October both have 31 days
    return d - ((d + 3) % 7 - 6) % 7       # (d + 3) % 7: Monday = 0


# All times are kept as seconds since 2024-01-01 UTC so they stay small ints
# on MicroPython (no bignum math in the frame loop).
EPOCH_UNIX = 1704067200
EPOCH_DAYS = 19723        # days_from_civil(2024, 1, 1)

clock = {"base": None, "at": 0}
FAKE_UTC = None           # simulator hook: unix seconds


def utc_now():
    """Seconds since 2024-01-01 UTC, or None before the first NTP sync."""
    if FAKE_UTC is not None:
        return FAKE_UTC - EPOCH_UNIX
    if clock["base"] is None:
        return None
    return clock["base"] + _tdiff(_ticks(), clock["at"]) // 1000


def local_now():
    u = utc_now()
    if u is None:
        return None
    off = TZ_HOURS * 3600
    if EU_DST:
        y = civil_from_days(EPOCH_DAYS + u // 86400)[0]
        start = (_last_sunday(y, 3) - EPOCH_DAYS) * 86400 + 3600
        end = (_last_sunday(y, 10) - EPOCH_DAYS) * 86400 + 3600
        if start <= u < end:
            off += 3600
    return u + off


state = {"secs": None, "days": None, "wd": 0, "xmas": False, "err": "SYNC",
         "ny": False, "nyparty": False, "ny_secs": 0, "ny_days": 0, "year": 0, "sod": 0}


def update():
    """Recompute the countdown from the clock (cheap, runs every frame)."""
    L = local_now()
    if L is None:
        state["secs"] = None
        return
    ld = EPOCH_DAYS + L // 86400
    sod = L % 86400
    y, m, d = civil_from_days(ld)
    ty = y + 1 if (m == 12 and d > 26) else y
    xd = days_from_civil(ty, 12, 25)
    state["days"] = xd - ld
    state["secs"] = state["days"] * 86400 - sod
    state["wd"] = (ld + 3) % 7
    state["xmas"] = (m == 12 and d in (25, 26))
    # New Year: countdown from 27 to 31 Dec, party on 1 Jan
    nd = days_from_civil(y + 1, 1, 1) - ld
    state["ny"] = (m == 12 and d >= 27)
    state["nyparty"] = (m == 1 and d == 1)
    state["ny_days"] = nd
    state["ny_secs"] = nd * 86400 - sod
    state["year"] = y + 1 if m == 12 else y
    state["sod"] = sod


def _reanchor():
    # move the base forward so ticks_diff never has to span more than a few hours
    if clock["base"] is not None:
        el = _tdiff(_ticks(), clock["at"])
        clock["base"] += el // 1000
        clock["at"] = _tadd(clock["at"], (el // 1000) * 1000)


def sync_time():
    """Ask an NTP server for the time (3 s timeout). Never blocks for long."""
    import socket
    import struct
    _reanchor()
    s = None
    try:
        addr = socket.getaddrinfo(NTP_HOST, 123)[0][-1]
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(3)
        pkt = bytearray(48)
        pkt[0] = 0x1B
        s.sendto(pkt, addr)
        msg = s.recv(48)
        secs = struct.unpack("!I", msg[40:44])[0]
        clock["base"] = int(secs - 2208988800 - EPOCH_UNIX)
        clock["at"] = _ticks()
        state["err"] = ""
        print("xmas: ntp ok")
        return True
    except Exception as e:
        print("xmas: ntp failed", e)
        if clock["base"] is None:
            state["err"] = "NTP"
        return False
    finally:
        if s is not None:
            s.close()


def remaining():
    s = state["secs"]
    return None if s is None else max(0, s)


def advent_lit():
    """Number of Advent candles that are lit today (0..4)."""
    d, wd = state["days"], state["wd"]
    if d is None:
        return 0
    xw = (wd + d) % 7                 # weekday of 25 December
    k = (xw - 6) % 7 or 7             # days from 4th Advent Sunday to Christmas
    lit = 0
    for i in range(1, 5):
        if d - k - 7 * (4 - i) <= 0:
            lit += 1
    return lit

