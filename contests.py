#!/usr/bin/env python3
"""Builds contests.ics with upcoming LeetCode, CodeChef and Codeforces contests.
Standard library only. If one site fails, the others still get written."""
import json, sys, time, urllib.request
from datetime import datetime, timedelta, timezone

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
REMINDER_MINUTES = 30  # alert before each contest
OUT = "contests.ics"


def http(url, data=None, headers=None):
    h = {"User-Agent": UA, "Accept": "application/json"}
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def codeforces():
    d = http("https://codeforces.com/api/contest.list?gym=false")
    for c in d["result"]:
        if c.get("phase") == "BEFORE" and "startTimeSeconds" in c:
            start = datetime.fromtimestamp(c["startTimeSeconds"], timezone.utc)
            yield dict(uid=f"cf-{c['id']}", platform="Codeforces", title=c["name"],
                       start=start, end=start + timedelta(seconds=c["durationSeconds"]),
                       url=f"https://codeforces.com/contests/{c['id']}")


def leetcode():
    q = {"query": "{ upcomingContests { title titleSlug startTime duration } }"}
    d = http("https://leetcode.com/graphql", json.dumps(q).encode(),
             {"Content-Type": "application/json", "Referer": "https://leetcode.com/contest/"})
    for c in d["data"]["upcomingContests"]:
        start = datetime.fromtimestamp(c["startTime"], timezone.utc)
        yield dict(uid=f"lc-{c['titleSlug']}", platform="LeetCode", title=c["title"],
                   start=start, end=start + timedelta(seconds=c["duration"]),
                   url=f"https://leetcode.com/contest/{c['titleSlug']}")


def codechef():
    d = http("https://www.codechef.com/api/list/contests/all"
             "?sort_by=START&sorting_order=asc&offset=0&mode=all",
             headers={"Referer": "https://www.codechef.com/contests"})
    for c in d.get("future_contests", []):
        start = datetime.fromisoformat(c["contest_start_date_iso"]).astimezone(timezone.utc)
        end = datetime.fromisoformat(c["contest_end_date_iso"]).astimezone(timezone.utc)
        yield dict(uid=f"cc-{c['contest_code']}", platform="CodeChef", title=c["contest_name"],
                   start=start, end=end,
                   url=f"https://www.codechef.com/{c['contest_code']}")


def esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    out, b = [], line.encode()
    while len(b) > 74:
        cut = 74
        while (b[cut] & 0xC0) == 0x80:  # don't split a UTF-8 character
            cut -= 1
        out.append(b[:cut].decode()); b = b[cut:]
        b = b" " + b
    out.append(b.decode())
    return "\r\n".join(out)


def fmt(dt):
    return dt.strftime("%Y%m%dT%H%M%SZ")


def main():
    events = []
    for name, fn in (("Codeforces", codeforces), ("LeetCode", leetcode), ("CodeChef", codechef)):
        try:
            got = list(fn())
            print(f"{name}: {len(got)} upcoming", file=sys.stderr)
            events += got
        except Exception as e:
            print(f"{name}: FAILED ({e})", file=sys.stderr)

    if not events:
        sys.exit("No contests fetched from any site; keeping the old file.")

    now = fmt(datetime.now(timezone.utc))
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//contest-sync//EN",
         "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         "X-WR-CALNAME:Coding Contests", "X-WR-TIMEZONE:UTC",
         "REFRESH-INTERVAL;VALUE=DURATION:PT1H", "X-PUBLISHED-TTL:PT1H"]
    for e in sorted(events, key=lambda x: x["start"]):
        L += ["BEGIN:VEVENT", f"UID:{e['uid']}@contest-sync", f"DTSTAMP:{now}",
              f"DTSTART:{fmt(e['start'])}", f"DTEND:{fmt(e['end'])}",
              f"SUMMARY:{esc('[' + e['platform'] + '] ' + e['title'])}",
              f"URL:{e['url']}", f"DESCRIPTION:{esc(e['url'])}",
              "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{esc(e['title'])}",
              f"TRIGGER:-PT{REMINDER_MINUTES}M", "END:VALARM", "END:VEVENT"]
    L.append("END:VCALENDAR")
    with open(OUT, "w", newline="") as f:
        f.write("\r\n".join(fold(l) for l in L) + "\r\n")
    print(f"Wrote {len(events)} events to {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
