"""Render an animated 3D calendar from the existing public snapshot."""
import datetime as dt
import math
import re
from pathlib import Path

path = Path("assets/commit-map.svg")
source = path.read_text(encoding="utf-8")
matches = re.findall(r'<title>(\d{4}-\d{2}-\d{2}): (\d+) commits</title>', source)
days = sorted((dt.date.fromisoformat(day), int(count)) for day, count in matches)
assert len(days) == 365 and len({day for day, _ in days}) == 365
start = days[0][0]
assert all(day == start + dt.timedelta(days=i) for i, (day, _) in enumerate(days))
total = sum(count for _, count in days)
maximum = max(1, max(count for _, count in days))
offset = (start.weekday() + 1) % 7
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="520" viewBox="0 0 800 520" role="img">']
svg.append(f'<title>{total} unique commits on accessible branches, {start} to {days[-1][0]}</title>')
svg.append('<rect width="800" height="520" rx="12" fill="#ffffff"/>')
svg.append(f'<text x="24" y="31" font-family="sans-serif" font-size="18" font-weight="bold" fill="#24292f">{total} unique commits</text>')
svg.append('<text x="24" y="52" font-family="sans-serif" font-size="12" fill="#57606a">365-day snapshot · relative log height</text>')
svg.append('<text x="440" y="31" font-family="sans-serif" font-size="12" fill="#57606a">Commits / day</text>')
svg.append('<circle cx="538" cy="27" r="5" fill="#42c46e"/><text x="548" y="31" font-family="sans-serif" font-size="12" fill="#24292f">1</text>')
svg.append('<circle cx="575" cy="27" r="5" fill="#5e83ff"/><text x="585" y="31" font-family="sans-serif" font-size="12" fill="#24292f">2–3</text>')
svg.append('<circle cx="632" cy="27" r="5" fill="#f8cf4d"/><text x="642" y="31" font-family="sans-serif" font-size="12" fill="#24292f">4–6</text>')
svg.append('<circle cx="689" cy="27" r="5" fill="#f26767"/><text x="699" y="31" font-family="sans-serif" font-size="12" fill="#24292f">7+</text>')
palette = [("#eef2f6", "#e5e9ed", "#d7dde3"), ("#42c46e", "#23934b", "#176c38"), ("#5e83ff", "#3459c7", "#223c8f"), ("#f8cf4d", "#d39d18", "#a86b10"), ("#f26767", "#d3344a", "#981d35")]
ordered = sorted(enumerate(days), key=lambda item: ((item[0] + offset) // 7 + (item[0] + offset) % 7, (item[0] + offset) // 7))
for i, (day, n) in ordered:
  row = (i + offset) % 7
  week = (i + offset) // 7
  x, y = 100 + week * 12 - row * 12, 130 + week * 6 + row * 6
  h = 4 + 70 * math.log1p(n / 8) / math.log1p(maximum / 8) if n else 0
  level = sum(n >= threshold for threshold in (1, 2, 4, 7))
  top, left, right = palette[level]
  svg.append(f'<g transform="translate({x} {y})"><title>{day}: {n} commits</title><g>')
  svg.append('<animateTransform attributeName="transform" type="scale" from="1 0.02" to="1 1" dur="2.5s" fill="freeze"/>') if n else None
  svg.append(f'<path d="M0,{-h:.2f} l12,6 v{h:.2f} l-12,-6 Z" fill="{left}" stroke="#ffffff" stroke-width=".5"/>') if n else None
  svg.append(f'<path d="M12,{6-h:.2f} l12,-6 v{h:.2f} l-12,6 Z" fill="{right}" stroke="#ffffff" stroke-width=".5"/>') if n else None
  svg.append(f'<path d="M0,{-h:.2f} l12,-6 l12,6 l-12,6 Z" fill="{top}" stroke="#ffffff" stroke-width=".5"/>') if n else None
  svg.append(f'<ellipse cx="12" cy="{-h:.2f}" rx="4" ry="2" fill="{left}" opacity=".5"/>') if n else None
  svg.append('<path d="M0,0 l12,-6 l12,6 l-12,6 Z" fill="#f2f5f8" stroke="#d0d7de" stroke-width=".5"/>') if not n else None
  svg.append('</g></g>')
svg.append(f'<text x="24" y="506" font-family="sans-serif" font-size="12" fill="#57606a">{start} – {days[-1][0]} UTC · unique SHAs on accessible branches</text>')
svg.append('</svg>')
path.write_text("\n".join(svg) + "\n", encoding="utf-8")
