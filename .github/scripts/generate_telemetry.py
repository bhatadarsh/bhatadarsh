"""Render the profile telemetry from audited CI evidence and GitHub activity."""

import argparse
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
    "dark": {"paper": "#171b2a", "ink": "#faf3e7", "accent": "#ffd16e"},
    "light": {"paper": "#f8f3e8", "ink": "#161b2a", "accent": "#ffd16e"},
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

    metadata = json.dumps(activity.record() if activity else None, sort_keys=True)
    contributions = f"{activity.contributions:,}" if activity else "Unavailable"
    window = f"365 days to {activity.through}" if activity else "No dated snapshot"
    streak = f"{activity.streak_days}-day streak at window end" if activity else ""
    # One segment per audited suite, in evidence order.
    left = 22
    bars = []
    for index, count in enumerate(suite_counts):
        width = 248 * count / passed
        bars.append(
            f'<rect x="{left:.2f}" y="98" width="{width:.2f}" height="7" '
            f'opacity="{1 if index % 2 == 0 else 0.55}"/>'
        )
        left += width + 3
    segments = "\n".join(bars)
    return f"""<svg xmlns="{SVG_NS}" width="600" height="148" viewBox="0 0 600 148" role="img" aria-labelledby="title desc">
  <title id="title">Test bench</title>
  <desc id="desc">{passed:,} passing CI checks. GitHub contributions: {contributions}. {window}. {streak}.</desc>
  <metadata id="activity-snapshot">{escape(metadata)}</metadata>
  <rect width="600" height="148" rx="12" fill="{palette['paper']}"/>
  <rect width="305" height="148" rx="12" fill="{palette['accent']}"/>
  <g font-family="Segoe UI, Arial, sans-serif" fill="#261e29">
    <text x="22" y="31" font-size="15" letter-spacing="1">PASSING CI CHECKS</text>
    <text x="19" y="85" font-family="Georgia, serif" font-size="57">{passed:,}</text>
    {segments}
    <text x="22" y="130" font-size="16">Baseline · {ci['audited_on']}</text>
  </g>
  <g font-family="Segoe UI, Arial, sans-serif" fill="{palette['ink']}">
    <text x="326" y="31" font-size="15" letter-spacing="1">GITHUB CONTRIBUTIONS</text>
    <text x="324" y="83" font-family="Georgia, serif" font-size="44">{contributions}</text>
    <text x="326" y="108" font-size="16">{window}</text>
    <text x="326" y="130" font-size="16">{streak}</text>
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
