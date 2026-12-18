#!/usr/bin/env python3
"""Builds assets/activity.svg: daily contributions for the last 30 days (yellow area chart)."""
import json, os, subprocess, urllib.request, datetime as dt

USER = "raunaksahahere"
end = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
start = end - dt.timedelta(days=30)
q = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){
contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
body = {"query": q, "variables": {"u": USER, "f": start.isoformat().replace("+00:00", "Z"), "t": end.isoformat().replace("+00:00", "Z")}}
tok = os.environ.get("GITHUB_TOKEN") or subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
req = urllib.request.Request("https://api.github.com/graphql", json.dumps(body).encode(),
    {"Authorization": f"bearer {tok}", "Content-Type": "application/json", "User-Agent": "profile-graph"})
weeks = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
days = sorted((d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"])
days = [d for d in days if d[0] >= start.date().isoformat()][-31:]

W, H, L, R, T, B = 1000, 300, 60, 30, 60, 50
mx = max([c for _, c in days] + [4]); mx = (mx + 3) // 4 * 4
X = lambda i: L + (W - L - R) * i / max(len(days) - 1, 1)
Y = lambda c: T + (H - T - B) * (1 - c / mx)
pts = [(X(i), Y(c)) for i, (_, c) in enumerate(days)]
path = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
    cx = (x0 + x1) / 2
    path += f" C{cx:.1f},{y0:.1f} {cx:.1f},{y1:.1f} {x1:.1f},{y1:.1f}"
area = path + f" L{pts[-1][0]:.1f},{H-B} L{pts[0][0]:.1f},{H-B} Z"
Yc, mono = "#FFD400", "ui-monospace,Menlo,Consolas,monospace"
g = []
for k in range(5):
    v = mx * k / 4; y = Y(v)
    g.append(f'<line x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}" stroke="{Yc}" stroke-opacity=".18" stroke-dasharray="3 5"/>'
             f'<text x="{L-12}" y="{y+4:.1f}" fill="#fff" font-size="12" font-family="{mono}" text-anchor="end">{int(v)}</text>')
for i in range(0, len(days), 5):
    d = dt.date.fromisoformat(days[i][0])
    g.append(f'<text x="{X(i):.1f}" y="{H-B+22}" fill="#fff" font-size="12" font-family="{mono}" text-anchor="middle">{d.strftime("%b %d")}</text>')
dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#fff"/>' for x, y in pts)
total = sum(c for _, c in days)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{Yc}" stop-opacity=".5"/><stop offset="1" stop-color="{Yc}" stop-opacity="0"/></linearGradient></defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="4" fill="#0D1117" stroke="{Yc}" stroke-width="2"/>
<text x="{W/2}" y="34" fill="#fff" font-size="16" font-weight="700" font-family="{mono}" text-anchor="middle">My Contributions · last 30 days · {total} total</text>
{''.join(g)}<path d="{area}" fill="url(#a)"/><path d="{path}" fill="none" stroke="{Yc}" stroke-width="3" stroke-linecap="round"/>{dots}
</svg>'''
open("assets/activity.svg", "w").write(svg)
print("days", len(days), "total", total)


# ---- assets/stats.svg: live stars / forks / followers ----
def api(path):
    r = urllib.request.Request("https://api.github.com" + path,
        headers={"Authorization": f"bearer {tok}", "User-Agent": "profile-graph"})
    return json.load(urllib.request.urlopen(r))

stars = forks = 0
page = 1
while True:
    repos = api(f"/users/{USER}/repos?per_page=100&page={page}")
    if not repos:
        break
    stars += sum(r["stargazers_count"] for r in repos if not r["fork"])
    forks += sum(r["forks_count"] for r in repos if not r["fork"])
    page += 1
followers = api(f"/users/{USER}")["followers"]

FONT = "Impact,'Arial Black',Haettenschweiler,'Franklin Gothic Heavy',sans-serif"
parts, x = [], 0
for label, val in (("STARS", stars), ("FORKS", forks), ("FOLLOWERS", followers)):
    lw = len(label) * 11 + 46
    parts.append(f'<rect x="{x}" y="0" width="{lw}" height="30" fill="#FFD400"/><text x="{x+lw/2}" y="21" font-family="{FONT}" font-size="16" fill="#000" text-anchor="middle" letter-spacing="2">{label}</text>'
                 f'<rect x="{x+lw}" y="0" width="44" height="30" fill="#000" stroke="#FFD400" stroke-width="1"/><text x="{x+lw+22}" y="21" font-family="{FONT}" font-size="17" fill="#fff" text-anchor="middle">{val}</text>')
    x += lw + 44 + 10
open("assets/stats.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{x-10}" height="30" viewBox="0 0 {x-10} 30">{"".join(parts)}</svg>')
print("stars", stars, "forks", forks, "followers", followers)
