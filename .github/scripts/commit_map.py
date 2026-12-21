import collections
import datetime as dt
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.github.com"
TOKEN = os.environ["PROFILE_SCAN_TOKEN"]
USER = os.environ.get("PROFILE_SCAN_USER", "Elio-yang")
TODAY = dt.datetime.now(dt.timezone.utc).date()
START = TODAY - dt.timedelta(days=364)

def pages(path, params=None):
  query = dict(params or {}, per_page=100, page=1)
  while True:
    url = API + path + "?" + urllib.parse.urlencode(query)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOKEN, "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req) as response:
      data = json.load(response)
    yield from data
    if len(data) < 100:
      break
    query["page"] += 1

repos = pages("/user/repos", {"visibility": "all", "affiliation": "owner,collaborator,organization_member"})
seen = set()
counts = collections.Counter()
for repo in repos:
  name = repo["full_name"]
  base = "/repos/" + urllib.parse.quote(name, safe="/")
  try:
    branches = list(pages(base + "/branches"))
  except urllib.error.HTTPError as error:
    if error.code == 409:
      continue
    raise
  for branch in branches:
    params = {"sha": branch["name"], "author": USER, "since": START.isoformat() + "T00:00:00Z"}
    for commit in pages(base + "/commits", params):
      sha = commit["sha"]
      author = commit.get("author") or {}
      date = dt.date.fromisoformat(commit["commit"]["author"]["date"][:10])
      if author.get("login", "").lower() == USER.lower() and sha not in seen and START <= date <= TODAY:
        seen.add(sha)
        counts[date] += 1

colors = ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]
offset = (START.weekday() + 1) % 7
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="175" viewBox="0 0 800 175" role="img">']
svg.append(f'<title>{len(seen)} unique commits across accessible branches, {START} to {TODAY}</title>')
svg.append('<rect width="800" height="175" rx="12" fill="#ffffff"/>')
svg.append(f'<text x="20" y="26" font-family="sans-serif" font-size="16" font-weight="bold" fill="#24292f">{len(seen)} unique commits · last 365 days</text>')
for i in range(365):
  day = START + dt.timedelta(days=i)
  n = counts[day]
  level = sum(n >= threshold for threshold in (1, 2, 4, 7))
  x = 20 + ((i + offset) // 7) * 14
  y = 43 + ((i + offset) % 7) * 14
  svg.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{colors[level]}"><title>{day}: {n} commits</title></rect>')
svg.append(f'<text x="20" y="158" font-family="sans-serif" font-size="12" fill="#57606a">{START} — {TODAY} UTC · unique SHAs on accessible branches</text>')
svg.append('</svg>')
output = Path("assets/commit-map.svg")
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text("\n".join(svg) + "\n", encoding="utf-8")
