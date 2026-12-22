import json, os, sys, html, datetime, urllib.request

USER = os.environ.get("GH_USER", "mightovermeta")
TOKEN = os.environ.get("GH_TOKEN", "")
OUT = os.environ.get("OUT", "stats.svg")

QUERY = """
query($login:String!){ user(login:$login){
  contributionsCollection{
    totalCommitContributions totalPullRequestContributions totalIssueContributions
    contributionCalendar{ totalContributions weeks{ contributionDays{ contributionCount date } } }
  }
  repositories(first:100, ownerAffiliations:OWNER, privacy:PUBLIC){ totalCount nodes{ stargazerCount } }
}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": "bearer " + TOKEN, "Content-Type": "application/json", "User-Agent": "stats-card"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    if "errors" in d:
        raise SystemExit(json.dumps(d["errors"]))
    return d["data"]["user"]

def mock():
    import random
    r = random.Random(4)
    start = datetime.date.today() - datetime.timedelta(days=52*7 + datetime.date.today().weekday() + 1)
    weeks = []
    d = start
    for w in range(53):
        days = []
        for i in range(7):
            n = 0 if d > datetime.date.today() else (r.choice([0, 0, 0, 1, 2, 3, 5, 8]) if d.month > 5 else 0)
            days.append({"contributionCount": n, "date": d.isoformat()})
            d += datetime.timedelta(days=1)
        weeks.append({"contributionDays": days})
    tot = sum(x["contributionCount"] for w in weeks for x in w["contributionDays"])
    return {"contributionsCollection": {"totalCommitContributions": 23, "totalPullRequestContributions": 0, "totalIssueContributions": 0,
            "contributionCalendar": {"totalContributions": tot, "weeks": weeks}},
            "repositories": {"totalCount": 3, "nodes": [{"stargazerCount": 0}] * 3}}

def streaks(days):
    today = datetime.date.today().isoformat()
    days = [d for d in days if d["date"] <= today]
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, run)
    cur = 0
    i = len(days) - 1
    if i >= 0 and days[i]["contributionCount"] == 0:
        i -= 1  # today may not have a contribution yet
    while i >= 0 and days[i]["contributionCount"] > 0:
        cur += 1; i -= 1
    return cur, longest

def render(u):
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"]
    alld = [d for w in weeks for d in w["contributionDays"]]
    cur, longest = streaks(alld)
    stars = sum(n["stargazerCount"] for n in u["repositories"]["nodes"])
    W, H = 1000, 372
    mx = max([d["contributionCount"] for d in alld] + [1])
    def lvl(n):
        if n == 0: return 0
        r = n / mx
        return 1 if r < .25 else 2 if r < .5 else 3 if r < .75 else 4
    fills = {0: ("#ffffff", .07), 1: ("#27d8ff", .28), 2: ("#27d8ff", .52), 3: ("#27d8ff", .8), 4: ("#d6f8ff", 1)}
    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    o.append('''<defs>
<clipPath id="cp"><rect width="1000" height="372" rx="16"/></clipPath>
<filter id="bl" filterUnits="userSpaceOnUse" x="-500" y="-500" width="2000" height="1600"><feGaussianBlur stdDeviation="55"/></filter>
<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".25" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity=".03"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".3" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity=".25"/></linearGradient>
<linearGradient id="num" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6fcff"/><stop offset=".5" stop-color="#a9d8f2"/><stop offset="1" stop-color="#3f8fd6"/></linearGradient>
</defs>
<style>
.bb{opacity:0;animation:bi 2s ease-out .2s forwards}@keyframes bi{to{opacity:.8}}
.b1{animation:m1 9s ease-in-out infinite}.b2{animation:m2 11s ease-in-out infinite}.b3{animation:m3 8s ease-in-out infinite}.b4{animation:m4 12s ease-in-out infinite}
@keyframes m1{50%{transform:translate(260px,40px)}}@keyframes m2{50%{transform:translate(-280px,-30px)}}@keyframes m3{50%{transform:translate(-160px,60px)}}@keyframes m4{50%{transform:translate(200px,-50px)}}
.l{opacity:0;animation:in .6s ease-out forwards}@keyframes in{0%{opacity:0;transform:translateY(8px)}100%{opacity:1;transform:none}}
.c{opacity:0;animation:cf .4s ease-out forwards}@keyframes cf{to{opacity:1}}
.m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.h{font-family:Impact,'Arial Narrow','Helvetica Neue',Arial,sans-serif;font-weight:800;letter-spacing:2px}
</style>''')
    o.append(f'<rect width="{W}" height="{H}" rx="16" fill="#040810"/><g clip-path="url(#cp)">')
    o.append('<g class="bb" filter="url(#bl)"><circle class="b1" cx="200" cy="110" r="125" fill="#1d4ed8"/><circle class="b2" cx="780" cy="280" r="135" fill="#22b8f0"/><circle class="b3" cx="560" cy="40" r="105" fill="#3b3fa8"/><circle class="b4" cx="320" cy="350" r="115" fill="#a3122b"/></g>')
    o.append('<g class="l"><rect x="16" y="14" width="968" height="344" rx="26" fill="url(#glass)"/><rect x="16.5" y="14.5" width="967" height="343" rx="26" fill="none" stroke="url(#rim)"/><path d="M42 15.5H958" stroke="#fff" stroke-opacity=".45"/></g>')
    o.append('<rect class="l" x="46" y="38" width="12" height="12" rx="2" fill="#27d8ff"/><text class="m l" x="68" y="49" fill="#e8f6ff" font-size="17" font-weight="700">stats</text><text class="m l" x="126" y="49" fill="#8aa0bd" font-size="14">past year, public activity</text>')
    tiles = [("CONTRIBUTIONS", cal["totalContributions"]), ("COMMITS", cc["totalCommitContributions"]),
             ("CURRENT STREAK", cur), ("LONGEST STREAK", longest)]
    tw, gap, x0, y0 = 214, 20, 42, 68
    for i, (lab, val) in enumerate(tiles):
        x = x0 + i * (tw + gap); d = round(.3 + i * .15, 2)
        o.append(f'<g class="l" style="animation-delay:{d}s"><rect x="{x}" y="{y0}" width="{tw}" height="92" rx="18" fill="#fff" fill-opacity=".05"/><rect x="{x+.5}" y="{y0+.5}" width="{tw-1}" height="91" rx="18" fill="none" stroke="#fff" stroke-opacity=".14"/>'
                 f'<text class="h" x="{x+22}" y="{y0+54}" font-size="40" fill="url(#num)">{val:,}</text>'
                 f'<text class="m" x="{x+22}" y="{y0+77}" font-size="11" letter-spacing="2" fill="#8aa0bd">{lab}</text></g>')
    o.append(f'<text class="m l" style="animation-delay:.9s" x="46" y="188" font-size="12" letter-spacing="2" fill="#8aa0bd">{stars} STARS  ·  {cc["totalPullRequestContributions"]} PRS  ·  {cc["totalIssueContributions"]} ISSUES  ·  {u["repositories"]["totalCount"]} REPOS</text>')
    cs, cg, hx, hy = 14, 3.5, 48, 206
    for wi, w in enumerate(weeks):
        for di, d in enumerate(w["contributionDays"]):
            col, op = fills[lvl(d["contributionCount"])]
            o.append(f'<rect class="c" style="animation-delay:{round(.5+wi*.025,3)}s" x="{hx+wi*(cs+cg):.1f}" y="{hy+di*(cs+cg):.1f}" width="{cs}" height="{cs}" rx="3.5" fill="{col}" fill-opacity="{op}"/>')
    ly = hy + 7 * (cs + cg) + 6
    o.append(f'<text class="m" x="{W-262}" y="{ly+9}" font-size="11" fill="#8aa0bd">LESS</text>')
    for k in range(5):
        col, op = fills[k]
        o.append(f'<rect x="{W-222+k*20}" y="{ly}" width="12" height="12" rx="3" fill="{col}" fill-opacity="{op}"/>')
    o.append(f'<text class="m" x="{W-114}" y="{ly+9}" font-size="11" fill="#8aa0bd">MORE</text>')
    o.append(f'<text class="m" x="46" y="{ly+9}" font-size="11" fill="#8aa0bd">@{html.escape(USER).upper()}  ·  UPDATED {datetime.date.today().strftime("%d %b %Y").upper()}</text>')
    o.append('</g><rect x=".5" y=".5" width="999" height="371" rx="16" fill="none" stroke="#12263f"/></svg>')
    return "\n".join(o)

if __name__ == "__main__":
    data = mock() if os.environ.get("MOCK") else fetch()
    open(OUT, "w").write(render(data))
    print("wrote", OUT)
