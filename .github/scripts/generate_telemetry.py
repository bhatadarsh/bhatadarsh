"""Render the profile telemetry from audited CI evidence and GitHub activity."""

import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys
from urllib.request import Request, urlopen
from xml.etree import ElementTree
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[2]
SVG_NS = "http://www.w3.org/2000/svg"
WINDOW_DAYS = 365
QUERY = """
query ProfileActivity($owner: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $owner) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""
PALETTES = {
    "dark": {
        "canvas": "#09090B", "panel": "#111114", "edge": "#27272A",
        "ink": "#FAFAFA", "muted": "#A1A1AA", "accent": "#38BDF8",
        "accent_ink": "#7DD3FC", "verified": "#10B981",
    },
    "light": {
        "canvas": "#FFFFFF", "panel": "#F8FAFC", "edge": "#E4E4E7",
        "ink": "#09090B", "muted": "#52525B", "accent": "#0284C7",
        "accent_ink": "#075985", "verified": "#10B981",
    },
}


@dataclass(frozen=True)
class Activity:
    through: date
    contributions: int
    streak_days: int

    @classmethod
    def from_record(cls, record):
        if record is None:
            return None
        through = date.fromisoformat(record["through"])
        contributions = record["contributions"]
        streak = record["streak_days"]
        if (
            type(contributions) is not int or type(streak) is not int
            or contributions < 0 or not 0 <= streak <= min(contributions, WINDOW_DAYS)
        ):
            raise ValueError("Invalid activity snapshot")
        return cls(through, contributions, streak)

    def record(self):
        return {
            "through": self.through.isoformat(),
            "contributions": self.contributions,
            "streak_days": self.streak_days,
        }


def activity_from_calendar(calendar, start, end):
    totals = {}
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            day_date = date.fromisoformat(day["date"])
            if start <= day_date <= end:
                count = day["contributionCount"]
                if day_date in totals or type(count) is not int or count < 0:
                    raise ValueError("Invalid calendar day")
                totals[day_date] = count

    total = sum(totals.values())
    if len(totals) != WINDOW_DAYS or total != calendar["totalContributions"]:
        raise ValueError("Incomplete or inconsistent contribution window")

    streak = 0
    cursor = end
    while cursor >= start and totals[cursor] > 0:
        streak += 1
        cursor -= timedelta(days=1)
    return Activity(end, total, streak)


def fetch_activity(owner, token, today):
    end = today - timedelta(days=1)
    start = end - timedelta(days=WINDOW_DAYS - 1)
    variables = {
        "owner": owner,
        "from": f"{start.isoformat()}T00:00:00Z",
        "to": f"{end.isoformat()}T23:59:59Z",
    }
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-telemetry",
        },
    )
    with urlopen(request, timeout=15) as response:
        payload = json.load(response)

    if not isinstance(payload, dict) or payload.get("errors"):
        raise ValueError("GitHub returned a GraphQL error")
    collection = payload["data"]["user"]["contributionsCollection"]
    return activity_from_calendar(collection["contributionCalendar"], start, end)


def cached_activity(path):
    try:
        metadata = ElementTree.parse(path).getroot().find(f"{{{SVG_NS}}}metadata[@id='activity-snapshot']")
        return Activity.from_record(json.loads(metadata.text)) if metadata is not None else None
    except (OSError, ElementTree.ParseError, KeyError, TypeError, ValueError):
        return None


def load_activity(evidence, output_dir, offline):
    owner = evidence["owner"]
    candidates = [
        cached_activity(output_dir / "telemetry_light.svg"),
        Activity.from_record(evidence.get("activity_snapshot")),
    ]
    token = os.environ.get("GITHUB_TOKEN")
    # Use the public profile workflow's repository-scoped token for calendar aggregates.
    profile_workflow = (
        os.environ.get("GITHUB_ACTIONS") == "true"
        and os.environ.get("GITHUB_REPOSITORY", "").casefold() == f"{owner}/{owner}".casefold()
    )
    if token and profile_workflow and not offline:
        try:
            current = fetch_activity(owner, token, datetime.now(timezone.utc).date())
            candidates.insert(0, current)
        except (OSError, KeyError, TypeError, ValueError):
            print("GitHub activity unavailable. Using the last dated snapshot, if present.", file=sys.stderr)

    return max((item for item in candidates if item is not None), key=lambda item: item.through, default=None)


def render_telemetry(evidence, activity, palette):
    ci = evidence["ci_baseline"]
    passed = ci["passed"]
    date.fromisoformat(ci["audited_on"])
    suite_counts = [suite["passed"] for suite in ci["suites"]]
    if passed <= 0 or any(count <= 0 for count in suite_counts) or sum(suite_counts) != passed:
        raise ValueError("CI baseline does not match the audited suite counts")

    stacks = Counter(evidence["featured_stacks"].values())
    stack_line = " · ".join(f"{count}× {name}" for name, count in stacks.items())
    focus, focus_detail = evidence["build_focus"]
    summary = f"{activity.contributions:,} contributions" if activity else "Activity unavailable"
    streak = f"{activity.streak_days}-day streak · {activity.through}" if activity else "See GitHub profile"
    metadata = json.dumps(activity.record() if activity else None, sort_keys=True)
    description = (
        f"{passed:,} passing CI checks as of {ci['audited_on']}. "
        f"GitHub activity over 365 complete days. {summary}. {streak}. "
        f"The featured stacks are {stack_line}. The build focus is {focus} and {focus_detail}."
    )

    x = 28.0
    available_width = 247 - 4 * (len(suite_counts) - 1)
    bars = []
    for index, count in enumerate(suite_counts):
        width = count * available_width / passed
        opacity = 1 if index % 2 == 0 else 0.64
        bars.append(
            f'    <rect x="{x:.2f}" y="124" width="{width:.2f}" height="3" rx="1.5" opacity="{opacity}"/>'
        )
        x += width + 4
    bars_markup = "\n".join(bars)
    p = palette
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="{SVG_NS}" width="896" height="176" viewBox="0 0 896 176" role="img" aria-labelledby="title description">
  <title id="title">Engineering telemetry</title>
  <desc id="description">{escape(description)}</desc>
  <metadata id="activity-snapshot">{escape(metadata)}</metadata>
  <rect x=".5" y=".5" width="895" height="175" rx="14" fill="{p['canvas']}" stroke="{p['edge']}"/>
  <rect x="310.5" y="13.5" width="572" height="149" rx="9" fill="{p['panel']}" stroke="{p['edge']}"/>
  <path d="M328 92H606M621 29v117" stroke="{p['edge']}"/>
  <g fill="{p['accent_ink']}" font-family="JetBrains Mono, ui-monospace, SFMono-Regular, Consolas, monospace" font-size="13" font-weight="600" letter-spacing=".7">
    <circle cx="31" cy="37" r="4" fill="{p['verified']}"/>
    <text x="44" y="41">PASSING CI CHECKS</text>
    <text x="329" y="39">GITHUB ACTIVITY · 365 DAYS</text>
    <text x="329" y="117">FEATURED STACKS</text>
    <text x="644" y="39">BUILD FOCUS</text>
  </g>
  <g font-family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif">
    <text x="25" y="110" fill="{p['ink']}" font-size="67" font-weight="700" letter-spacing="-2.8">{passed:,}</text>
    <text x="29" y="151" fill="{p['muted']}" font-size="14">CI baseline · {ci['audited_on']}</text>
    <text x="328" y="64" fill="{p['ink']}" font-size="21" font-weight="600">{escape(summary)}</text>
    <text x="329" y="83" fill="{p['muted']}" font-size="14">{escape(streak)}</text>
    <text x="329" y="141" fill="{p['ink']}" font-size="16">{escape(stack_line)}</text>
    <text x="644" y="69" fill="{p['ink']}" font-size="22" font-weight="600">{escape(focus)}</text>
    <text x="644" y="92" fill="{p['muted']}" font-size="17">{escape(focus_detail)}</text>
  </g>
  <path d="M651 125h25" stroke="{p['muted']}" stroke-dasharray="3 4"/>
  <path d="M685 125h25" stroke="{p['accent']}"/>
  <circle cx="648" cy="125" r="3" fill="none" stroke="{p['muted']}"/>
  <circle cx="681" cy="125" r="4" fill="none" stroke="{p['accent']}"/>
  <circle cx="714" cy="125" r="3" fill="{p['accent']}"/>
  <g fill="{p['accent']}">
{bars_markup}
  </g>
</svg>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Use dated activity snapshots only.")
    parser.add_argument("--dry-run", action="store_true", help="Validate rendered SVGs without writing files.")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "assets")
    args = parser.parse_args()

    evidence = json.loads((ROOT / ".github/telemetry-evidence.json").read_text(encoding="utf-8"))
    activity = load_activity(evidence, args.output_dir, args.offline)
    rendered = {
        args.output_dir / f"telemetry_{theme}.svg": render_telemetry(evidence, activity, palette)
        for theme, palette in PALETTES.items()
    }
    change_status = "would change" if args.dry_run else "generated"
    for path, svg in rendered.items():
        ElementTree.fromstring(svg)
        changed = not path.exists() or path.read_bytes() != svg.encode("utf-8")
        if changed and not args.dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(svg.encode("utf-8"))
        print(f"{path.name}: {change_status if changed else 'up to date'}")


if __name__ == "__main__":
    main()
