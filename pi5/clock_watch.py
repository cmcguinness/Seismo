#!/usr/bin/env python3
"""clock_watch.py -- runs ON pi5, on a timer. Is the LAN GPS clock still a stratum-1?

WHY (2026-11-29): pi3chrono dropped off the LAN on 2026-11-26 and nobody knew for three
days. The station degraded quietly to pool NTP, which is exactly what it is built to do
-- so the failure made no noise anywhere. This asks the clock host directly, the way the
station does: one NTP client query, by mDNS name, expecting stratum 1 locked to PPS.

What it catches: host down, name not resolving, NTP not answering, chrony up but the
PPS lock lost (GPS antenna, gpsd, the overlay). What it does NOT catch: the host's disk
dying under a still-running chronyd -- the 2026-11-23 failure served correct time for
3.5 days with no /usr. That needs a heartbeat from the host itself; see STATUS.

Pushes once on the way down (after FAIL_N consecutive bad checks) and once on recovery.
State is a small JSON file so repeated ticks don't repeat the push.
"""
import argparse
import json
import os
import socket
import struct
import sys
import time
import urllib.request

HOST = os.environ.get("SEISMO_CLOCK_HOST", "pi3chrono.local")
FAIL_N = int(os.environ.get("SEISMO_CLOCK_FAIL_N", "3"))       # x 5 min timer = ~15 min
STATE = os.path.expanduser(os.environ.get("SEISMO_CLOCK_STATE",
                                          "~/.local/state/seismo-clock-watch.json"))
NTP_EPOCH = 2208988800  # 1900 -> 1970


def probe(host, tries=3, timeout=3.0):
    """One NTP mode-3 query. Returns (ok, detail)."""
    try:
        addr = socket.getaddrinfo(host, 123, socket.AF_INET, socket.SOCK_DGRAM)[0][4]
    except socket.gaierror as e:
        return False, f"{host} does not resolve ({e.strerror})"
    pkt = b"\x23" + 47 * b"\0"          # LI 0, VN 4, mode 3 (client)
    for _ in range(tries):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(timeout)
            try:
                t0 = time.time()
                s.sendto(pkt, addr)
                data, _ = s.recvfrom(512)
                t3 = time.time()
            except OSError:
                continue
        if len(data) < 48:
            continue
        li, stratum = data[0] >> 6, data[1]
        refid = data[12:16]
        tx = struct.unpack("!I", data[40:44])[0] - NTP_EPOCH + \
            struct.unpack("!I", data[44:48])[0] / 2**32
        off_ms = (tx - (t0 + t3) / 2) * 1e3     # vs pi5's own (timesyncd) clock: coarse
        ref = refid.rstrip(b"\0").decode("ascii", "replace") if stratum == 1 else \
            socket.inet_ntoa(refid)
        detail = f"{host} {addr[0]}: stratum {stratum}, refid {ref}, LI {li}, " \
                 f"offset vs pi5 {off_ms:+.1f} ms"
        ok = stratum == 1 and refid == b"PPS\0" and li != 3
        return ok, detail
    return False, f"{host} {addr[0]}: no NTP reply ({tries} tries)"


def notify(title, body, priority="default", tags=""):
    url, topic = os.environ.get("SEISMO_NTFY_URL"), os.environ.get("SEISMO_NTFY_TOPIC")
    if not (url and topic):
        print(f"[ntfy unconfigured] {title}: {body}", flush=True)
        return
    req = urllib.request.Request(f"{url}/{topic}", data=body.encode(), method="POST")
    # Cloudflare in front of ntfy rejects requests without a named User-Agent.
    req.add_header("User-Agent", "seismo-clock-watch/1.0")
    req.add_header("Title", title)
    req.add_header("Priority", priority)
    if tags:
        req.add_header("Tags", tags)
    if tok := os.environ.get("SEISMO_NTFY_TOKEN"):
        req.add_header("Authorization", f"Bearer {tok}")
    try:
        urllib.request.urlopen(req, timeout=20).read()
    except OSError as e:
        print(f"ntfy post failed (non-fatal): {e}", flush=True)


def load():
    try:
        with open(STATE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"fails": 0, "alerted": False, "bad_since": None}


def save(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    tmp = STATE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f)
    os.replace(tmp, STATE)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true",
                    help="probe and print; no state change, no push")
    ap.add_argument("--test-push", action="store_true",
                    help="send one test notification and exit")
    a = ap.parse_args()

    if a.test_push:
        notify("TEST: clock watch", f"clock_watch on {socket.gethostname()} can push.",
               tags="test_tube")
        return 0

    ok, detail = probe(HOST)
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    print(f"{stamp} {'OK ' if ok else 'BAD'} {detail}", flush=True)
    if a.dry_run:
        return 0 if ok else 1

    st = load()
    if ok:
        if st["alerted"]:
            notify("GPS clock back", f"{detail}\nDown since {st['bad_since']}.",
                   tags="white_check_mark")
        st = {"fails": 0, "alerted": False, "bad_since": None}
    else:
        st["fails"] += 1
        st["bad_since"] = st["bad_since"] or stamp
        if st["fails"] >= FAIL_N and not st["alerted"]:
            notify("GPS clock DOWN",
                   f"{detail}\nBad since {st['bad_since']} ({st['fails']} checks). "
                   "The station is on pool NTP until it is back.",
                   priority="high", tags="rotating_light")
            st["alerted"] = True
    save(st)
    return 0


if __name__ == "__main__":
    sys.exit(main())
