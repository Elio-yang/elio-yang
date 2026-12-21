"""Render the existing commit-map snapshot without making API requests."""
import datetime as dt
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
scale = min(3.0, 85.0 / max(1, max(count for _, count in days)))
offset = (start.weekday() + 1) % 7
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="240" viewBox="0 0 800 240" role="img">']
svg.append(f'<title>{total} unique commits across accessible branches, {start} to {days[-1][0]}</title>')
svg.append('<rect width="800" height="240" rx="12" fill="#ffffff"/>')
svg.append(f'<text x="22" y="28" font-family="sans-serif" font-size="17" font-weight="bold" fill="#24292f">{total} unique commits</text>')
svg.append('<text x="22" y="47" font-family="sans-serif" font-size="11" fill="#57606a">365 days · height shows commits per day</text>')
palette = [("#eaeef2", "#d8dee4", "#c7cfd8"), ("#9be9a8", "#58b86c", "#399a53"), ("#40c463", "#279c4a", "#1e7f3d"), ("#30a14e", "#20853f", "#176b33"), ("#216e39", "#195b30", "#104a25")]
ordered = sorted(enumerate(days), key=lambda item: ((item[0] + offset) % 7, (item[0] + offset) // 7))
for i, (day, n) in ordered:
  row = (i + offset) % 7
  week = (i + offset) // 7
  x, y = 22 + week * 13 + row * 6, 155 + row * 7
  h = n * scale
  level = sum(n >= threshold for threshold in (1, 2, 4, 7))
  top, left, right = palette[level]
  svg.append(f'<g><title>{day}: {n} commits</title>')
  svg.append(f'<path d="M{x},{y-h:.2f} l6,3 v{h:.2f} l-6,-3 Z" fill="{left}"/>')
  svg.append(f'<path d="M{x+6},{y+3-h:.2f} l6,-3 v{h:.2f} l-6,3 Z" fill="{right}"/>')
  svg.extend(f'<path d="M{x},{y-k*scale:.2f} l6,3 l6,-3" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width=".5"/>' for k in range(1, n))
  svg.append(f'<path d="M{x},{y-h:.2f} l6,-3 l6,3 l-6,3 Z" fill="{top}" stroke="#ffffff" stroke-width=".5"/>')
  svg.append(f'<ellipse cx="{x+6}" cy="{y-h:.2f}" rx="2.1" ry="1" fill="{left}" opacity=".55"/>') if n else None
  svg.append("</g>")
svg.append(f'<text x="22" y="224" font-family="sans-serif" font-size="11" fill="#57606a">{start} – {days[-1][0]} UTC · unique SHAs on accessible branches</text>')
svg.append("</svg>")
path.write_text("\n".join(svg) + "\n", encoding="utf-8")
