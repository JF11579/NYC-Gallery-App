#!/usr/bin/env python3
"""
render_weekly_digest.py — Sends the weekly "new shows" email via Buttondown.

Reads data/galleries.json, finds galleries whose last_updated falls in the
past 7 days, and sends an email to all subscribers via the Buttondown API.
If nothing changed this week, it skips creating an email entirely rather
than sending an empty digest.

Requires the BUTTONDOWN_API_KEY environment variable (Settings > API in
the Buttondown dashboard). Intended to run weekly via GitHub Actions,
after scraper.py has updated data/galleries.json for the week.

    export BUTTONDOWN_API_KEY='...'
    python3 render_weekly_digest.py
    python3 render_weekly_digest.py --preview   # print the email, send nothing
"""

import hashlib
import json
import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import requests

from render_area_pages import assign_neighborhood, slugify
from render_digest_pages import load_new_titles, short
from site_common import gallery_anchor

DATA_PATH = Path("data/galleries.json")
API_URL = "https://api.buttondown.com/v1/emails"
SITE = "https://nycgallerytracker.com"
HIGHLIGHTS = 12


def build_digest(features, window_days=7):
    # Same 7-day window as the archive page (today and the 6 days before).
    cutoff = (date.today() - timedelta(days=window_days - 1)).isoformat()
    new_shows = [
        f["properties"] | {"coords": f["geometry"]["coordinates"]} for f in features
        if f["properties"].get("last_updated") and f["properties"]["last_updated"] >= cutoff
    ]
    new_shows.sort(key=lambda p: (p["borough"], p["name"].lower()))
    return new_shows


# Every link points at our own pages, tagged so GA4 can count email visits.
# Until 2026-12 each gallery linked straight to its own website, and the email
# sent ~5 visits a month to the site (GA4 "Email" channel).
def tracked(path, today):
    sep = "&" if "?" in path else "?"
    return (f"{SITE}{path}{sep}utm_source=digest&utm_medium=email"
            f"&utm_campaign=digest-{today}")


def area_of(props):
    """(label, path) of the page that lists this gallery: its neighborhood page if
    one exists, else its borough page."""
    hood = assign_neighborhood(props["coords"]) if props.get("coords") else None
    if hood and Path(f"galleries/{slugify(hood)}.html").exists():
        return hood, f"/galleries/{slugify(hood)}.html"
    borough = props.get("borough") or "Manhattan"
    return borough, f"/galleries/{slugify(borough)}.html"


# Headings that are about the gallery's shop, fundraising or fairs, not a show.
NOT_A_SHOW = re.compile(
    r"available|buy now|shop|sale\b|fundrais|campaign|donat|soir[eé]e|gala|benefit|"
    r"art basel|frieze|armory show|\bfair\b|subscribe|newsletter|on view through|"
    r"press|careers|hiring|holiday hours|closed|gift card|\bscope\b|\bnada\b|miami|"
    r"featured in|named in|power 100|raising|\$\d|\bcultured\b|young artists list|"
    r"events at this venue", re.I)


def highlights(new_shows, titles, today, limit=HIGHLIGHTS):
    """Up to `limit` galleries that posted a new heading this week, with it.
    Skips shop/fundraising/fair headings and press items ("Forbes: ..."), and
    takes them in turn from each area so one neighborhood can't fill the list.
    The order within an area changes each week."""
    by_area = {}
    for p in new_shows:
        heads = [h for h in (titles.get(p.get("url")) or [])
                 if ":" not in h[:30] and not NOT_A_SHOW.search(h) and len(h) > 3]
        if heads:
            by_area.setdefault(area_of(p)[0], []).append((p, heads[0]))
    for area, items in by_area.items():
        items.sort(key=lambda t: hashlib.md5((today + t[0]["name"]).encode()).hexdigest())
    queues = sorted(by_area.values(), key=len, reverse=True)
    out = []
    while queues and len(out) < limit:
        for q in list(queues):
            if q and len(out) < limit:
                out.append(q.pop(0))
            if not q:
                queues.remove(q)
    return out


def render_body(new_shows, titles=None, today=None):
    today = today or date.today().isoformat()
    titles = titles or {}
    n = len(new_shows)
    # The daily build writes this week's archive page before the email goes out;
    # if it was not published (e.g. a baseline reset), link the archive index.
    week_page = (f"/new-shows/{today}.html" if Path(f"new-shows/{today}.html").exists()
                 else "/new-shows/")
    lines = [
        f"This week, {n} NYC galler{'ies' if n != 1 else 'y'} changed something on "
        "their websites: new shows, new dates, new artists.",
        "",
        f"**[See this week's list]({tracked(week_page, today)})**",
        "",
    ]
    picks = highlights(new_shows, titles, today)
    if picks:
        lines += ["### New this week", ""]
        for p, head in picks:
            label, path = area_of(p)
            anchor = gallery_anchor(p["name"], p.get("address", ""))
            lines.append(f"- **[{p['name']}]({tracked(path, today)}#{anchor})**: “{short(head)}” ({label})")
        lines.append("")
    counts = {}
    for p in new_shows:
        label, path = area_of(p)
        borough = p.get("borough") or ""
        if label == borough:
            label = f"Elsewhere in {borough}"
        key = (borough, label, path)
        counts[key] = counts.get(key, 0) + 1
    lines += ["### Where things changed", ""]
    boroughs = {}
    for (borough, label, path), c in counts.items():
        boroughs.setdefault(borough, []).append((label, path, c))
    small = []
    for borough in sorted(boroughs, key=lambda b: -sum(c for _, _, c in boroughs[b])):
        areas = boroughs[borough]
        if len(areas) == 1 and areas[0][0].startswith("Elsewhere"):
            small.append((borough, areas[0][1], areas[0][2]))
            continue
        lines += [f"**{borough}**", ""]
        for label, path, c in sorted(areas, key=lambda t: (t[0].startswith("Elsewhere"), -t[2], t[0])):
            lines.append(f"- [{label}]({tracked(path, today)}): {c} galler{'ies' if c != 1 else 'y'}")
        lines.append("")
    if small:
        lines += ["**Other boroughs**", ""]
        for borough, path, c in small:
            lines.append(f"- [{borough}]({tracked(path, today)}): {c} galler{'ies' if c != 1 else 'y'}")
    lines += ["", f"[Open the full map]({tracked('/', today)})"]
    return "\n".join(lines)


def main():
    if "--preview" in sys.argv:
        geojson = json.loads(DATA_PATH.read_text())
        shows = build_digest(geojson["features"])
        today = date.today()
        titles = load_new_titles((today - timedelta(days=6)).isoformat(), today.isoformat())
        print(render_body(shows, titles, today.isoformat()))
        return
    api_key = os.environ.get("BUTTONDOWN_API_KEY", "").strip()
    if not api_key:
        print("BUTTONDOWN_API_KEY not set; skipping.", file=sys.stderr)
        sys.exit(1)

    geojson = json.loads(DATA_PATH.read_text())
    new_shows = build_digest(geojson["features"])

    if not new_shows:
        print("No new shows this week — skipping digest.")
        return

    subject = f"NYC Gallery Tracker: {len(new_shows)} new show{'s' if len(new_shows) != 1 else ''} this week"
    today = date.today()
    titles = load_new_titles((today - timedelta(days=6)).isoformat(), today.isoformat())
    body = render_body(new_shows, titles, today.isoformat())

    resp = requests.post(
        API_URL,
        headers={
            "Authorization": f"Token {api_key}",
            "Content-Type": "application/json",
            "X-Buttondown-Live-Dangerously": "true",
        },
        json={"subject": subject, "body": body, "status": "about_to_send"},
        timeout=30,
    )
    if not resp.ok:
        print(f"Buttondown API error {resp.status_code}: {resp.text}", file=sys.stderr)
    resp.raise_for_status()
    print(f"Sent: {subject} ({len(new_shows)} shows)")


if __name__ == "__main__":
    main()
