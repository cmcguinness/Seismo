# code.py -- Adafruit MagTag as a portable helicorder (CircuitPython 10.x).
#
# The device is deliberately dumb: fetch a finished 296x128 4-grey BMP from the
# dashboard (/magtag/<page>.bmp, rendered by dashboard/magtag.py), blit it, refresh.
# All layout lives on the server, so changing a page is a deploy, not a re-flash.
#
# Buttons A..D pick pages: helicorder, stats, weather, last quake (see magtag_pages.py).
# Pressing the button for the page already showing toggles the four NeoPixels white
# instead: a light for reading the panel in the dark. It switches itself off after
# SEISMO_LIGHT_S seconds (default 10), or on the next press of that button.
#
# DEEP SLEEP between refreshes, for battery life (~4 days on 420 mAh at 5 min, measured):
#   - a TIMER wake runs a two-step cycle: show the helicorder, deep-sleep
#     SEISMO_FLIP_S (default 30), wake, show the weather, then sleep the full
#     SEISMO_REFRESH_S. The panel rests on the weather; the helicorder is a glance.
#     The cycle step survives sleep in alarm.sleep_memory[1];
#   - a BUTTON wake (A..D are pin alarms) acts on that press, then stays awake
#     AWAKE_S so a run of presses doesn't pay a wake each, then sleeps;
#   - the page survives sleep in alarm.sleep_memory[0];
#   - off the home page (the helicorder), the timer is SEISMO_HOME_AFTER_S (default
#     300) and its wake goes HOME: a page you looked at reverts 5 min after the last
#     press.
# Sleep restarts the VM, so the in-memory bitmap comes back BLANK (all black) while
# the panel still shows the last image. A failed fetch therefore does NOT refresh:
# the old image stays (its clock says how stale), a button press that failed flashes
# one pixel red, and the error goes to the serial console.
# On USB, CircuitPython fakes deep sleep (USB stays up), so behaviour is testable
# there but the current draw is not.
#
# STATUS ICONS in the middle of the header -- the one strip blank on all four pages
# (x ~125-200) -- drawn here after the blit, not on the server, so the shared page
# caches stay shared:
#   - Wi-Fi: four rising bars from the RSSI of the connection that just fetched the
#     page (>= -55 / -65 / -75 dBm, else one). Missing bars are light grey.
#   - Battery: [||||] down to [|   ] in quarters, then a bare sliver = charge NOW.
#     Read once per wake, BEFORE the radio comes up (Wi-Fi TX sags the cell ~0.1 V),
#     as the mean of 16 reads of board.BATTERY (VBAT through a 1:2 divider). At that
#     point the cell is near open-circuit, so the LiPo curve maps volts to charge.
#     BATT_BARS is OUR discharge, not a generic curve: three full cycles in the nginx
#     log (2026-12-06/10/15, 93-103 h each from the 4.19 V peak, ~2.96 V at brownout)
#     put 75/50/25/10 % of runtime left at 3.95/3.72/3.55/3.45 V, all three within
#     0.03 V. The generic table it replaced (3.98/3.87/3.78/3.68) showed one bar with
#     ~45 % of the runtime still in the cell. Two bars or fewer = under half. On USB the charger holds VBAT near 4.2 V, so it
#     reads full while plugged in.
#   The reading also rides along on each fetch as ?vbat=, so the nginx log on the
#   server is a free discharge curve to recalibrate BATT_BARS from.
#
# CHARGE ME: below CHARGE_V at wake, the panel gets one big "CHARGE ME" drawn here
# (no Wi-Fi, nothing fetched) and the board deep-sleeps, waking every CHARGE_NAP_S or
# on a button only to re-read the cell -- no radio, no second refresh. It resumes at
# RESUME_V, which a resting cell can't recover to but the charger reaches in minutes,
# so plugging it in is enough. Without this the cell browned out mid-fetch and the
# panel was left showing CircuitPython's safe-mode console. All three logged cycles
# (2026-12) cross 3.30 V 3.1 h before brownout and 3.10 V only 1.0 h before it: the
# cliff is steep and repeatable, so 3.30 leaves margin for the one panel refresh. The
# deep sleep still draws a little, so a board left uncharged for long enough will
# still brown out eventually -- this buys a clear message, not immortality.
#
# Libraries (from the CircuitPython bundle, into CIRCUITPY/lib):
#   adafruit_requests, adafruit_connection_manager, neopixel
# Settings (CIRCUITPY/settings.toml, see settings.toml.example):
#   CIRCUITPY_WIFI_SSID, CIRCUITPY_WIFI_PASSWORD, SEISMO_URL, SEISMO_REFRESH_S,
#   SEISMO_LIGHT (0..1 brightness, default 1.0), SEISMO_LIGHT_S (auto-off, default 10),
#   SEISMO_HOME_AFTER_S (seconds on another page before reverting home, default 300),
#   SEISMO_FLIP_S (seconds the helicorder shows on a timer wake before the weather, 30)
import os
import time

import adafruit_connection_manager
import alarm
import analogio
import adafruit_requests
import bitmaptools
import board
import digitalio
import displayio
import keypad
import neopixel
import wifi

URL = os.getenv("SEISMO_URL", "https://seismo.mcguinness.ai")
REFRESH_S = int(os.getenv("SEISMO_REFRESH_S", "300"))   # e-ink: >= 180 s is kind to the panel
PAGES = ("heli", "stats", "weather", "event")   # buttons A..D
HOME = PAGES[0]
HOME_AFTER_S = int(os.getenv("SEISMO_HOME_AFTER_S", "300"))
REST = "weather"                        # where a timer cycle leaves the panel
FLIP_S = int(os.getenv("SEISMO_FLIP_S", "30"))
W, H = 296, 128
LIGHT = float(os.getenv("SEISMO_LIGHT", "1.0"))
LIGHT_S = float(os.getenv("SEISMO_LIGHT_S", "10"))
AWAKE_S = 10                            # after a button wake, stay up this long
BUTTONS = (board.BUTTON_A, board.BUTTON_B, board.BUTTON_C, board.BUTTON_D)
BATT_BARS = (3.95, 3.72, 3.55, 3.45)   # volts for 4, 3, 2, 1 bars (75/50/25/10 % runtime left)
CHARGE_V = 3.30                        # at or under this: show CHARGE ME and stop
RESUME_V = 3.50                        # ...until the cell reads this (hysteresis)
CHARGE_NAP_S = 1800                    # re-check interval while waiting for a charger
RSSI_BARS = (-55, -65, -75)            # dBm for 4, 3, 2 bars; anything weaker is 1


def read_vbat():
    """Cell voltage: mean of 16 reads, times 2 for the on-board divider. A failure
    returns 0 and is reported, never raised: a crash here would skip the deep sleep
    and drain the very battery being measured."""
    try:
        pin = getattr(board, "BATTERY", None) or board.VOLTAGE_MONITOR
        with analogio.AnalogIn(pin) as a:
            raw = sum(a.value for _ in range(16)) / 16
            return raw / 65535 * a.reference_voltage * 2
    except Exception as e:
        print(f"vbat read FAILED: {type(e).__name__}: {e}")
        return 0.0


vbat = read_vbat()                      # before Wi-Fi: see the header

display = board.DISPLAY
bitmap = displayio.Bitmap(W, H, 4)
palette = displayio.Palette(4)          # index == grey level, same order as the server
palette[0], palette[1], palette[2], palette[3] = 0x000000, 0x555555, 0xAAAAAA, 0xFFFFFF
group = displayio.Group()
group.append(displayio.TileGrid(bitmap, pixel_shader=palette))
display.root_group = group


def charge_me():
    """The whole panel, white, with CHARGE ME across the middle. Drawn locally: at
    this voltage a Wi-Fi fetch is exactly what browns the cell out."""
    import terminalio
    from adafruit_display_text import label
    bitmap.fill(3)
    t = label.Label(terminalio.FONT, text="CHARGE ME", color=0x000000, scale=5)
    t.anchor_point = (0.5, 0.5)
    t.anchored_position = (W // 2, H // 2)
    group.append(t)
    time.sleep(display.time_to_refresh)
    display.refresh()
    while display.busy:               # never cut power mid-refresh
        time.sleep(0.1)


# sleep_memory[2] == 1: CHARGE ME is already on the panel. Trusted only across a
# deep sleep; on power-on or reset the memory is arbitrary, so redraw.
_shown = alarm.wake_alarm is not None and alarm.sleep_memory[2] == 1
if 0 < vbat <= CHARGE_V or (_shown and 0 < vbat < RESUME_V):
    if not _shown:
        charge_me()
    alarm.sleep_memory[2] = 1
    print(f"vbat {vbat:.2f} V: CHARGE ME, re-checking in {CHARGE_NAP_S}s")
    alarm.exit_and_deep_sleep_until_alarms(
        alarm.time.TimeAlarm(monotonic_time=time.monotonic() + CHARGE_NAP_S),
        *[alarm.pin.PinAlarm(pin=b, value=False, pull=True) for b in BUTTONS])
alarm.sleep_memory[2] = 0

# The NeoPixel rail is switched by an ACTIVE-LOW pin: low powers the pixels. Keep it
# high (rail off) whenever the light is off, so the pixels draw nothing at all.
_np_power = digitalio.DigitalInOut(board.NEOPIXEL_POWER)
_np_power.switch_to_output(value=True)
pixels = neopixel.NeoPixel(board.NEOPIXEL, 4, brightness=LIGHT, auto_write=False)
light_on = False
light_since = 0.0


def toggle_light():
    global light_on, light_since
    light_on = not light_on
    light_since = time.monotonic()
    if light_on:
        _np_power.value = False
        time.sleep(0.01)                  # let the rail come up before the data
        pixels.fill((255, 255, 255))
        pixels.show()
    else:
        pixels.fill(0)
        pixels.show()
        _np_power.value = True


def flash_red():
    """One pixel, one second: the press was heard but the fetch failed."""
    _np_power.value = False
    time.sleep(0.01)
    pixels.fill(0)
    pixels[0] = (255, 0, 0)
    pixels.show()
    time.sleep(1)
    pixels.fill(0)
    pixels.show()
    _np_power.value = True


_session = None


def session():
    global _session
    if not wifi.radio.connected:
        wifi.radio.connect(os.getenv("CIRCUITPY_WIFI_SSID"),
                           os.getenv("CIRCUITPY_WIFI_PASSWORD"))
    if _session is None:
        pool = adafruit_connection_manager.get_radio_socketpool(wifi.radio)
        ssl = adafruit_connection_manager.get_radio_ssl_context(wifi.radio)
        _session = adafruit_requests.Session(pool, ssl)
    return _session


def fetch(page):
    """Download the page BMP and blit it. The server sends a TOP-DOWN 8-bit BMP whose
    palette indices are the grey levels and whose rows carry no padding, so the pixel
    block after the header offset IS the bitmap, byte for byte."""
    # Cloudflare fronts the public site and turns away anonymous clients.
    r = session().get(f"{URL}/magtag/{page}.bmp?vbat={vbat:.2f}",
                      headers={"User-Agent": "OAKM1-MagTag/1"}, timeout=30)
    try:
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}")
        data = r.content
    finally:
        r.close()
    off = int.from_bytes(data[10:14], "little")
    if data[:2] != b"BM" or len(data) - off != W * H:
        raise RuntimeError(f"bad image ({len(data)} bytes)")
    bitmaptools.arrayblit(bitmap, memoryview(data)[off:])
    draw_status()


def _bars(value, steps):
    """Bars earned: steps are descending thresholds, one bar per step cleared."""
    for i, t in enumerate(steps):
        if value >= t:
            return len(steps) - i
    return 0


def draw_status(x=136, y=3):
    """Wi-Fi bars at x, then the battery 7 px right of them, over a white margin so
    they read even if a long header runs close."""
    fill = bitmaptools.fill_region
    fill(bitmap, x - 3, y - 2, x + 50, y + 14, 3)      # white margin
    try:
        rssi = wifi.radio.ap_info.rssi
    except Exception:                                   # no ap_info: skip the icon
        rssi = None
    if rssi is not None:
        n = _bars(rssi, RSSI_BARS) + 1                  # connected = at least one
        for i, h in enumerate((3, 6, 9, 12)):           # 3 px bars, 1 px apart
            fill(bitmap, x + 4 * i, y + 12 - h, x + 4 * i + 3, y + 12, 0 if i < n else 2)
    if vbat <= 0:                                       # the read failed: say nothing
        return
    bx = x + 22
    n = _bars(vbat, BATT_BARS)
    fill(bitmap, bx, y, bx + 25, y + 12, 0)             # body, black...
    fill(bitmap, bx + 2, y + 2, bx + 23, y + 10, 3)     # ...hollowed out
    fill(bitmap, bx + 25, y + 3, bx + 27, y + 9, 0)     # terminal nub
    if n == 0:
        fill(bitmap, bx + 3, y + 3, bx + 5, y + 9, 0)   # a sliver: charge it now
    for i in range(n):                                  # 4 px bars, 1 px apart
        fill(bitmap, bx + 3 + 5 * i, y + 3, bx + 7 + 5 * i, y + 9, 0)


def show(page, pressed=False):
    t0 = time.monotonic()
    try:
        fetch(page)
    except Exception as e:      # see the header: never refresh a blank bitmap
        _drop_session()
        print(f"{page}: fetch FAILED after {time.monotonic() - t0:.1f}s: "
              f"{type(e).__name__}: {e}")
        if pressed:
            flash_red()
        return
    t1 = time.monotonic()
    wait = display.time_to_refresh
    time.sleep(wait)
    display.refresh()
    # One line per page shown, on the serial console: where the time went.
    print(f"{page}: fetch {t1 - t0:.1f}s, panel wait {wait:.1f}s, "
          f"refresh {time.monotonic() - t1 - wait:.1f}s, vbat {vbat:.2f} V, "
          f"rssi {wifi.radio.ap_info.rssi if wifi.radio.ap_info else '?'} dBm")


def _drop_session():
    global _session
    _session = None


def press(k):
    """A button: switch page, or toggle the light if it's this page's own button."""
    global page
    if PAGES[k] == page:
        toggle_light()
    else:
        page = PAGES[k]
        show(page, pressed=True)


idx = alarm.sleep_memory[0]
page = PAGES[idx] if idx < len(PAGES) else PAGES[0]   # power-on: memory is arbitrary
wake = alarm.wake_alarm
step = 0                          # 1 = the next timer wake is the weather half

if isinstance(wake, alarm.time.TimeAlarm):
    # Scheduled: helicorder for FLIP_S, then the weather until the next refresh.
    if alarm.sleep_memory[1] == 1:
        page = REST
        nap = REFRESH_S
    else:
        page = HOME
        step = 1
        nap = FLIP_S
    show(page)
else:
    # Button wake, or a cold boot / reset: act, then stay up for follow-up presses.
    if isinstance(wake, alarm.pin.PinAlarm):
        press(BUTTONS.index(wake.pin))
    else:
        show(page)
    keys = keypad.Keys(BUTTONS, value_when_pressed=False, pull=True)
    time.sleep(0.05)
    keys.events.clear()           # the wake press may still be held: don't count it twice
    last_act = time.monotonic()
    while True:
        ev = keys.events.get()
        now = time.monotonic()
        if ev and ev.pressed:
            press(ev.key_number)
            last_act = time.monotonic()
        elif light_on and now - light_since >= LIGHT_S:
            toggle_light()                            # auto-off
        elif not light_on and now - last_act >= AWAKE_S:
            break
        time.sleep(0.05)
    keys.deinit()                 # the pins are needed as alarms now
    nap = REFRESH_S if page == HOME else HOME_AFTER_S

alarm.sleep_memory[0] = PAGES.index(page)
alarm.sleep_memory[1] = step      # a button wake abandons a half-run cycle
if light_on:
    toggle_light()
while display.busy:               # never cut power mid-refresh
    time.sleep(0.1)
print(f"sleeping {nap}s on {page}")
alarm.exit_and_deep_sleep_until_alarms(
    alarm.time.TimeAlarm(monotonic_time=time.monotonic() + nap),
    *[alarm.pin.PinAlarm(pin=b, value=False, pull=True) for b in BUTTONS])
