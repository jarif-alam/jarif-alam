"""Draws the activity card: commits per week and languages over all public projects of both accounts.

    python3 tools/stats.py                 asks the GitHub API (used by .github/workflows/stats.yml)
    python3 tools/stats.py --data x.json   draws from a saved answer

Writes assets/stats.svg and assets/stats-mobile.svg. Standard library only.
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.error
import urllib.request

from text import MONO, MONOB, SUB, num as r

ACCOUNTS = ["jarif-alam", "jarifalam13"]
SKIP = {"jarif-alam/jarif-alam", "jarifalam13/Life_in_Lab", "jarif-alam/simulator", "jarif-alam/LIFE_AS_DUBURI", "jarif-alam/newduburigame"}  # this page, and copies of other repos
WEEKS, LANGS = 12, 6
TZ = dt.timezone(dt.timedelta(hours=6))  # Dhaka
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")


def api(path):
    """every page of a GitHub API list, or the one object the path names"""
    url, out = "https://api.github.com" + path, None
    while url:
        head = {"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"}
        if os.environ.get("GITHUB_TOKEN"):
            head["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
        with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=30) as a:
            page, link = json.load(a), a.headers.get("Link", "")
        if isinstance(page, dict):
            return page
        out = (out or []) + page
        url = next((p.split(">")[0].strip(" <") for p in link.split(",") if 'rel="next"' in p), None)
    return out


def collect():
    monday = lambda d: d - dt.timedelta(days=d.weekday())
    first = monday(dt.datetime.now(TZ).date()) - dt.timedelta(weeks=WEEKS - 1)
    since = dt.datetime.combine(first, dt.time(), TZ).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    weeks, langs, seen = {}, {}, set()
    for user in ACCOUNTS:
        for repo in api(f"/users/{user}/repos?per_page=100&type=owner"):
            name = repo["full_name"]
            if repo["fork"] or repo["private"] or name in SKIP:
                continue
            for lang, size in api(f"/repos/{name}/languages").items():
                langs[lang] = langs.get(lang, 0) + size
            try:
                commits = api(f"/repos/{name}/commits?per_page=100&since={since}") or []
            except urllib.error.HTTPError as e:
                if e.code != 409:  # 409: the repository is still empty
                    raise
                commits = []
            for c in commits:
                if c["sha"] not in seen:  # a repo copied from another one shares its history
                    seen.add(c["sha"])
                    day = dt.datetime.fromisoformat(c["commit"]["committer"]["date"].replace("Z", "+00:00")).astimezone(TZ).date()
                    weeks[str(monday(day))] = weeks.get(str(monday(day)), 0) + 1
    return {"until": str(monday(dt.datetime.now(TZ).date())), "weeks": weeks, "langs": langs}


def series(data):
    last = dt.date.fromisoformat(data["until"])
    days = [last - dt.timedelta(weeks=i) for i in range(WEEKS - 1, -1, -1)]
    rows = [(d, data["weeks"].get(str(d), 0)) for d in days]
    while len(rows) > 4 and rows[0][1] == 0:  # start at the first week with work in it
        rows.pop(0)
    return rows


def card(W, H, data, chart, lang, fs):
    """chart = x0, x1, floor, height; lang = x0, x1, first row, row height; fs = text size"""
    rows, (x0, x1, floor, high) = series(data), chart
    top, step = max(n for _, n in rows) or 1, (x1 - x0) / len(rows)
    bw, bars, tags, clips = step * .66, [], [], []
    for i, (day, n) in enumerate(rows):
        x, h, now = x0 + i * step + (step - bw) / 2, max(n / top * high, 7 if n else 3), i == len(rows) - 1
        y, a, col = floor - h, min(4.5, h * .16), "am" if now else "aq"
        wave = "".join(f"q{r(bw / 4)} {r(-a if k % 2 else a)} {r(bw / 2)} 0" for k in range(4))
        clips.append(f'<clipPath id="b{i}"><rect x="{r(x)}" y="{r(y - 6)}" width="{r(bw)}" height="{r(h + 6)}" rx="5"/></clipPath>')
        rise = "".join(f'<circle class="u" style="--h:{r(-h + 14)}px;animation-delay:-{r((i * 1.7 + k * 2.3) % 5)}s" cx="{r(x + bw * (.3 + .4 * k))}" cy="{r(floor - 6)}" r="{r(2.4 + k)}"/>' for k in range(2)) if h > 60 else ""
        bars.append(f'<g clip-path="url(#b{i})"><path class="w" style="--p:{r(-bw)}px;animation-delay:-{r(i * .37 % 3, 2)}s" d="M{r(x)} {r(y + a / 2)}{wave}V{floor}H{r(x)}z" fill="url(#{col})"/>{rise}</g>')
        if n:
            tags.append((MONOB if now else MONO).path(str(n), x + bw / 2, y - fs * .55, fs * .92, anchor="middle"))
        if (len(rows) - 1 - i) % 2 == 0:
            tags.append(MONO.path(f"{day.day} {day:%b}", x + bw / 2, floor + fs * 1.45, fs * .8, anchor="middle"))
    total, (lx0, lx1, ly, lh) = sum(n for _, n in rows), lang
    size = sum(data["langs"].values()) or 1
    best = sorted(data["langs"].items(), key=lambda p: -p[1])[:LANGS]
    names, pct = [], []
    b0 = lx0 + max(SUB.width(k, fs * 1.08) for k, _ in best) + fs
    b1 = lx1 - MONO.width("00.0%", fs) - fs * .8
    meters = []
    for i, (k, v) in enumerate(best):
        y, share = ly + i * lh, v / size
        names.append(SUB.path(k, lx0, y, fs * 1.08))
        pct.append(MONO.path(f"{share * 100:.1f}%", lx1, y, fs, anchor="end"))
        meters.append(f'<rect x="{r(b0)}" y="{r(y - fs * .58)}" width="{r(b1 - b0)}" height="{r(fs * .5)}" rx="{r(fs * .25)}" fill="#dff7fb" opacity=".13"/><rect x="{r(b0)}" y="{r(y - fs * .58)}" width="{r(max((b1 - b0) * share, fs * .5))}" height="{r(fs * .5)}" rx="{r(fs * .25)}" fill="#7fdcee"/>')
    hy = floor - high - fs * 3.6
    title = SUB.path("Commits per week", x0, hy, fs * 1.45) + SUB.path("Languages", lx0, hy if W > 1000 else ly - lh - fs * .55, fs * 1.45)
    note = MONO.path(f"{total} across my repos in the last {len(rows)} weeks", x0 + SUB.width("Commits per week", fs * 1.45) + fs * 1.1, hy, fs * .92) if W > 1000 else MONO.path(f"{total} across my repos in the last {len(rows)} weeks", x0, hy + fs * 1.5, fs * .92)
    grid = "".join(f"M0 {y}H{W}" for y in range(38, H, 38))
    label = f"{total} commits across my public repos in the last {len(rows)} weeks. Languages: " + ", ".join(f"{k} {v / size * 100:.0f}%" for k, v in best) + "."
    css = ".w{animation:w 3.4s linear infinite}@keyframes w{to{transform:translateX(var(--p))}}.u{fill:#eafcff;opacity:0;animation:u 5s linear infinite}@keyframes u{0%{transform:translateY(0);opacity:0}15%,80%{opacity:.5}100%{transform:translateY(var(--h));opacity:0}}@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    grad = lambda i, a, b: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}"><title>{label}</title><style>{css}</style>'
            f'<defs>{grad("bg", "#0d5066", "#062c3b")}{grad("aq", "#8fe6f5", "#1f8ba4")}{grad("am", "#ffcb74", "#c98717")}<clipPath id="f"><rect width="{W}" height="{H}" rx="{18 if W > 1000 else 26}"/></clipPath>{"".join(clips)}</defs>'
            f'<g clip-path="url(#f)"><rect width="{W}" height="{H}" fill="url(#bg)"/><path d="{grid}" stroke="#d6f5fa" stroke-opacity=".05" stroke-width="1.5"/>{"".join(bars)}'
            f'<path d="M{x0} {floor}H{x1}" stroke="#dff7fb" stroke-opacity=".55" stroke-width="2"/>{"".join(meters)}<path d="{title}" fill="#fff"/><path d="{note}{"".join(pct)}" fill="#a9e2ec"/><path d="{"".join(tags)}{"".join(names)}" fill="#e4f8fb"/></g></svg>\n')


if __name__ == "__main__":
    data = json.load(open(sys.argv[sys.argv.index("--data") + 1])) if "--data" in sys.argv else collect()
    for name, svg in (("stats.svg", card(1280, 352, data, (48, 760, 288, 160), (846, 1232, 110, 36), 19)),
                      ("stats-mobile.svg", card(720, 812, data, (40, 680, 366, 200), (40, 680, 530, 48), 25))):
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print(name, len(svg) // 1024, "KB")
    print(json.dumps(data))
