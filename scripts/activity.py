"""Run python3 scripts/activity.py to refresh the public GitHub snapshot."""
import json
import re
from collections import Counter
from html import escape
from pathlib import Path
from urllib.request import urlopen

repos = []
for page in range(1, 101):
    url = f"https://api.github.com/users/Anshweknow/repos?type=owner&per_page=100&page={page}"
    with urlopen(url, timeout=20) as response:
        batch = json.load(response)
    repos.extend(r for r in batch if not r["private"] and not r["fork"])
    if len(batch) < 100:
        break

with urlopen("https://github.com/users/Anshweknow/contributions", timeout=20) as response:
    calendar = response.read().decode()
counts = dict(re.findall(r'for="(contribution-day-component-[\d-]+)"[^>]*>(No|[\d,]+) contributions? on', calendar))
days = sorted(re.findall(r'data-date="([\d-]+)" id="(contribution-day-component-[\d-]+)"', calendar))
if not repos or not 365 <= len(days) <= 371 or len(counts) != len(days):
    raise ValueError("Incomplete GitHub response")
values = [int(counts[key].replace(",", "").replace("No", "0")) for _, key in days]
current = longest = 0
for count in values:
    current = current + 1 if count else 0
    longest = max(longest, current)

languages = Counter(r["language"] for r in repos if r["language"]).most_common(3)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 358" role="img" aria-labelledby="title">',
       '<title id="title">GitHub activity snapshot</title>',
       '<rect width="800" height="358" rx="18" fill="#091326"/>']


def label(x, y, message, size=23, color="#c5d6f4"):
    svg.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}">{escape(str(message))}</text>')


label(28, 39, f"GitHub   /   {days[0][0]}   –   {days[-1][0]}", 24, "#62eaff")
for i, (name, value) in enumerate([("Public originals", len(repos)), ("Contributions", sum(values)),
                                   ("Streak · days", current), ("Best · days", longest)]):
    label(28 + 194*i, 91, value, 38, "#ffffff")
    label(28 + 194*i, 122, name)
label(28, 173, "Weekly contributions", 22)
weeks = [sum(values[i:i+7]) for i in range(0, len(values), 7)]
for i, total in enumerate(weeks):
    height = round(77 * total / max(1, max(weeks))) + 3
    color = ["#61e2ff", "#719eff", "#aa92ff"][i * 3 // len(weeks)]
    svg.append(f'<rect x="{28+i*14}" y="{265-height}" width="10" height="{height}" rx="2" fill="{color}"/>')
label(28, 302, "Top primary languages · public repositories excluding forks", 22)
label(28, 336, "     /     ".join(f"{name} ({n})" for name, n in languages), 24, "#80dfff")
svg.append("</svg>")
Path(__file__).resolve().parents[1].joinpath("assets/activity.svg").write_text("\n".join(svg) + "\n")
