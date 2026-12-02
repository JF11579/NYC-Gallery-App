# NYC Gallery Tracker — Project Notes

A running log of decisions, findings, and follow-ups that aren't obvious from the
code or the commit history. Newest status first within each section. Update this
file when something changes rather than starting a new one.

**Next check-in: ~2026-10-30** — see [Open follow-ups](#open-follow-ups).

---

## Where things stand (2026-10-23)

The site has one core problem, not two: it doesn't yet give a visitor enough reason
to stay. Google's indexing decisions and visitor behaviour are both measuring that.

- **Google Search:** sitemap accepted, but only 3 of ~33 pages indexed.
- **Visitors:** ~470/month, almost all new, ~12s average engagement, about half from paid ads.
- **Tracking:** until 2026-10-23 only the homepage was tracked and nothing on it
  beyond page loads, so the numbers above understate real engagement. Full tracking
  is now live — the first week of real data is the next thing to read.

---

## Gallery coverage (2026-11-10)

- Reddit (r/lowereastside) reader: "only 17 galleries on the UES? There are that
  many in the Fuller Building alone." Correct — the site had 1 there. Cause: the old
  Places fetch ran one search per neighbourhood, and Google caps a search at 60.
- Fixed with `discover_galleries.py` (tiled search + per-building search) and
  `merge_candidates.py` (walk-in only). **235 -> 763 galleries; Fuller Building 1 -> 9.**
- Policy: **walk-in galleries only** (regular hours 3+ days/week on Google).
  By-appointment dealers are left off on purpose.
- Google doesn't list every tenant (commenter says ~17 in the Fuller Building).
  Add missing ones as readers report them: building address -> `BUILDINGS` in
  discover_galleries.py; one-offs -> set `"approve": true` in data/candidates.json.
- Map shows one numbered pin per building (`buildingKey` in index.html). Second
  street addresses for the same building go in `BUILDING_ALIASES`, names in
  `BUILDING_NAMES`.
- **2026-11-17:** Reddit reader said Gowanus was missing (pointed at the Arts
  Gowanus Open Studios map; that's mostly studios, not walk-in galleries). Gowanus
  had never been a search district. Added `gowanus` to `DISTRICTS`: 11 galleries
  added (**763 -> 774**), new page galleries/gowanus.html with its own write-up.
  Policy refinement: weekend-only galleries (Sat + Sun walk-in hours) are approved
  by hand, since you can walk in. 4 of the 11 (Field of Play, haul gallery,
  Ortega y Gasset, KAJE).
- **2026-11-17 (later):** searched the rest of Brooklyn that had never been a
  district (Red Hook, Fort Greene/Clinton Hill, Park Slope/Prospect Heights, Crown
  Heights, Bed-Stuy, Sunset Park): **+33 -> 807 galleries**. Found that Google
  drops results for big boxes well under the 60 cap (Bed-Stuy whole = 18, its
  quarters = 25), so tiles now split at 20 (`SPLIT_AT`). Manhattan districts were
  searched with the old rule and may be worth re-running.
- **2026-11-24:** re-searched all of Manhattan with SPLIT_AT=20 and added the
  never-searched areas as districts (`village`, `midtown`, `uws`, `fidi`,
  `uptown`). **+149 -> 956 galleries.** Big misses found: Paula Cooper, Tanya
  Bonakdar, Karma (2 spaces), Tina Kim, Hales, White Columns, Fort Gansevoort,
  Gordon Robichaux, carriage trade, CUE, EFA Project Space. Took 347 Places calls
  (~$12 list price); a full run needs `--max-calls` 400+. Rejected by hand: Norr
  Cohan (= James Cohan, same address), an office, a public sculpture, a brand
  pop-up, two showrooms. 222 "check" candidates (no regular hours on Google) were
  left off per the walk-in rule; some may be real galleries with missing hours.
- Places key lives in `.env` (git-ignored), Google Cloud project Data11579,
  Places API (New).
- Follow-up: reply on Reddit with the update and ask what's still missing.

## Holiday hours page (2026-11-24)

`/nyc-art-galleries-holidays.html`: which galleries are open Thanksgiving to New
Year's, weekday open rates, and galleries within 10 minutes of the Rockefeller tree
and the holiday markets. Built daily by `render_holiday_page.py` from
`data/holiday_hours.json`; no API calls in the build.

Google only shows holiday hours 7 days ahead, so **run `python3
fetch_holiday_hours.py` locally on ~Dec 18-19 (Christmas) and ~Dec 26-27 (New
Year's)**, then commit + push. One run = ~956 Place Details calls (Enterprise SKU).
First run: Thanksgiving 112 closed / 0 open; Black Friday 79 closed / 3 open.
Normal week: open Fri 97%, Thu 96%, Sat 80%, Mon 35%, Sun 29%.
Indexing requested 11/24. Linked from homepage, footer, visitor guide, sitemap.
Promotion: r/nycart post drafted 11/24 (lead with the Thanksgiving numbers, link the page, ask what galleries are missing); post ~11/25.
**Not posted as of 11/30.** Redrafted 11/30 for December, map paragraph added 12/2 (Thanksgiving as a finding, then
what to expect). Joe wants it up before Thu 12/3. Check r/nycart's self-promotion
rules first. Draft:

> **Title:** I tracked holiday hours for 956 NYC galleries. On Thanksgiving, not one
> said it would be open. Here's what to expect for the rest of December.
>
> I run a free map of NYC's walk-in galleries (nycgallerytracker.com). A week ago I
> pulled the holiday hours every gallery posts on Google, to see what's actually open
> between Thanksgiving and New Year's.
>
> Thanksgiving was clear-cut:
> - **112 galleries said they were closed. 0 said they were open.** (The other ~840
>   hadn't posted anything.)
> - Black Friday: 79 closed, 3 open (303 Gallery, Rafael Gallery, Westwood).
>
> Some things that might help for December:
> - **The next three weeks are the best time to go.** Shows are up, openings have
>   slowed down, and the rooms are quiet. Many shows close around mid-month, though.
> - **Christmas to New Year's is when the most galleries are closed.** Some shut for
>   the whole week. Google only shows holiday hours about a week ahead, so I'll update
>   the page around Dec 18 for Christmas and Dec 26 for New Year's.
> - **Normal week:** Thursday (96%) and Friday (97%) are your best days. On Sunday
>   (29%) and Monday (35%), most galleries are closed.
> - **If you're dragging visitors to the Rockefeller tree:** 53 galleries are within
>   a ten-minute walk, mostly up around 57th St. Bryant Park has 13 nearby (most are
>   upstairs in office buildings, so check the lobby directory).
>
> The full page lists every gallery by holiday:
> https://nycgallerytracker.com/nyc-art-galleries-holidays.html
>
> The map itself now shows which galleries are open today (closed ones are hollow
> rings), so on a Sunday or Monday you can see at a glance where to go. You can also
> jump straight to a neighborhood like Chelsea or Bushwick, and tap the location button
> to see what's near you.
>
> Two questions for this sub:
> 1. Which galleries am I missing? Readers here have already caught the Upper East
>    Side being undercounted and Gowanus being left out entirely, and both are fixed.
> 2. If you work at a gallery and know your holiday schedule, post it here. Lots of
>    galleries never update Google, and I'd rather list the real hours.

## Map improvements from Joe's own phone test (2026-11-30)

All in `index.html` (plus the menu builder in `render_area_pages.py`), all live.

- **Location dot:** Mapbox GeolocateControl. First time = tap the button (asking on
  page load gets "Block" taps the site can't undo). Once permission is granted, the dot
  turns on automatically each visit; it won't move the map off a saved view, or to a
  spot outside NYC. Phones show a "Tap to see where you are" bubble under the button
  (max 3 page loads, stops once used, skipped if permission granted/denied).
- **Open/closed today:** from `open_days` + holiday `special` dates in
  `data/holiday_hours.json` (days only, no times, so "today" not "right now").
  Pins: colour = new show (green) / no change (grey); **hollow ring = closed today**
  (faded dots were tried first; faded green and grey looked the same). 2x2 legend.
  List: closed cards dimmed and sorted after open ones; count line shows "N open today".
  Galleries added after 11/24 have no hours yet, so they're never shown as closed until the next
  `fetch_holiday_hours.py` run (~Dec 18). Saving opening *times* in that run would allow
  "open now".
- **Gallery website links** in map popups now open a new tab (in the installed app there
  was no way back). Map view + chosen area saved in sessionStorage and restored.
- **Phones:** no +/- or compass buttons (pinch to zoom; rotation disabled so the map
  can't get stuck twisted); bigger location button; legend folds into a "Map key" pill
  (remembers if left open); menu label hidden so it can't hit the location button.
- **Neighborhood menu replaced the borough buttons** (84% of galleries are in
  Manhattan, so the borough filter did little and didn't move the map). Picking an area
  filters pins + list and fits the map to it. `render_area_pages.py`
  (`inject_area_menu`) writes the menu and the centroid table into index.html
  (STATIC:AREAMENU), so the map uses the same nearest-centroid rule as the area pages.
  ~70 galleries are in no listed neighborhood; they show under their borough.
- **New GA4 events:** `locate_me`, `locate_hint_tap`, `area_filter` (replaces
  `borough_filter`), `legend_toggle`.
- Not yet checked on a real phone: the hint bubble, the 44px button, the Map key pill
  (tested in phone-sized frames only). Joe confirmed the location button shows on his
  phone (Chrome).

## Google Search Console / indexing

**Property:** `https://nycgallerytracker.com/` (URL-prefix, verified via Google Analytics).
The old `nyc-gallery-app.netlify.app` property will fade out as Google follows the
301 redirects in `netlify.toml`.

| Date | Sitemap | Indexed | Not indexed | Notes |
|---|---|---|---|---|
| 2026-11-24 (data to Nov 15) | 47 | 21 (+6 live, see notes) | 27 | 19 discovered-not-indexed, 6 "crawled – not indexed", 2 alt canonical. The 6 "crawled" pages are the ones requested 11/17; URL Inspection shows gowanus + about.html ARE on Google now, so the report lags. Real count ~27. Same day: Request Indexing on midtown, greenwich-village (most new galleries) and new-shows/2026-11-23 (was unknown to Google) |
| 2026-11-09 (data to Nov 5) | — | 7 | 29 | 28 discovered-not-indexed; 1 alternate canonical = homepage with digest-email UTM params (harmless). Indexed: home, Chelsea, LES, Queens, visitor guide, new-shows 10-19 & 10-26. Same day: Request Indexing on all 9 route pages (8 neighborhoods + routes/) — all accepted |
| 2026-10-23 | Success, last read Oct 19, 33 discovered | 3 | 30 | All 30 = "Discovered – currently not indexed" |
| 2026-10-12 | Submitted on new domain; "Couldn't fetch" (normal for a new property) | — | — | Moved to nycgallerytracker.com |
| 2026-10-12 (old domain) | Last read Oct 11, 32 discovered | 3 | 36 | 29 discovered-not-indexed, 7 alternate canonical |
| 2026-09-25 (old domain) | Resubmitted — Google hadn't re-read it since Jul 29 | 3 | 23 | Discovered jumped 18 → 31 immediately |

**Read on it:** nothing is technically broken — robots.txt allows everything, no
noindex, pages return 200, sitemap is valid. "Discovered – currently not indexed"
means Google knows the pages exist and is choosing not to crawl them. That is a
site-quality/priority judgement, the same one behind the AdSense "low value content"
rejection.

**What would help:** more original, page-specific writing on the area, route and
new-shows pages; Request Indexing on a few key pages (daily quota); inbound links
from other sites.

---

## Email digest (Buttondown)

- **2026-11-24:** 22 non-family sign-ups: 15 confirmed, 6 never confirmed, 1
  unsubscribed (9/9). Only 4 joined Jul–Oct; 18 joined 11/9–11/19 (the Reddit posts).
  Several sign-ups are from gallery staff.
- Double opt-in can't be turned off on the free plan, and the "After subscribing"
  redirect doesn't save either (11/24). So the homepage form now swaps itself for
  an inline "check your email" reminder after submit. `check-your-email.html`
  exists too, unused unless Buttondown redirects ever work.

## Gallery outreach

- Log of who has been emailed: check Gmail `in:sent` from hello@ before drafting.
- **11/17:** 10 Brooklyn galleries. Replies: KAJE, Field of Play, The Ritual Division
  (curator will link to us; tips: Gallery 198, Gowanus Dredgers
  boathouse, Judgy Baby opening 2027, Arts Gowanus directory).
- **11/24 SENT:** 5 galleries with new shows (Krause, Ki Smith, Equity, AMR Art
  DUMBO, 14BC) + replies to Ritual Division and Field of Play. All 7 went from the
  personal address, not hello@. Ubu Gallery got a second copy of the 11/17 email.
- Gallery 198 (198 24th St): Google lists it as an event venue with no hours, so
  the search misses it. Add by hand if it keeps regular walk-in hours.

## Google Analytics (GA4)

**Baseline, 28 days Sep 25 – Oct 22, 2026** (before full tracking):

- 471 active users, 469 new — about 2 returning
- 12s average engagement per user, 39% engagement rate
- Sessions by channel: Cross-network (ads) 244 · Direct 203 · Organic 19 · Paid Search 17 · Referral/social/AI/email 12
- ~100 users from New York; ~97 from Council Bluffs / Ashburn / Boardman / Glenview
  (Google/AWS data-center cities — very likely bots)
- Only 18 users clicked out to a gallery site; 15 scrolled to the bottom
- Email digest drove 1 session in the month

**Caveat on that baseline:** only `index.html` had the GA tag. A visitor who went
from the homepage to any other page vanished from Analytics and could be counted as
a bounce. Visitors landing directly on an inner page were never counted at all.

### Tracking added 2026-10-23 (commit a93b8d7)

- GA4 tag on all pages. Generated pages get it from `GA_HEAD` in `site_common.py`
  (used by `page_shell` and `render_area_pages.py`). `about.html`, `privacy.html` and
  the already-published `new-shows/YYYY-MM-DD.html` pages were tagged by hand —
  new digest pages pick it up automatically.
- Homepage custom events (`track()` in `index.html`):

| Event | Fires when | Params |
|---|---|---|
| `map_move` | first user pan/zoom of the map | — |
| `map_pin_click` | gallery pin clicked | gallery_name, borough, new_show |
| `gallery_card_click` | directory card clicked | gallery_name, borough, new_show |
| `gallery_website_click` | "Visit website" clicked | gallery_name, borough, new_show, source (`map_popup` / `directory_card`) |
| `borough_filter` | borough button or dropdown | borough |
| `scroll_past_map` | visitor scrolls below the map | — |
| `digest_signup` | email form submitted | — |
| `install_click` / `app_installed` | PWA install prompt | — |
| `notify_click` / `notify_enabled` | push-notification opt-in | — |

- GA4 custom dimensions registered (Admin → Custom definitions, event scope):
  **Gallery name** (`gallery_name`), **Borough** (`borough`), **Click source** (`source`).
  These only apply to data from 2026-10-23 on.

---

## Google Ads

- **2026-10-26:** Google emailed a "Destination mismatch" policy notice. Cause: the
  asset group's Final URL and all 6 sitelinks still pointed at
  `nyc-gallery-app.netlify.app`, which 301s to the new domain since 2026-10-12.
  The asset group was "Eligible (Limited)" and impressions had fallen to near zero
  from ~Oct 20. Updated every URL to `https://nycgallerytracker.com/…` (the "About
  the App" sitelink now goes to `about.html`; it had pointed at `privacy.html`).
  All are back under review. **After any future domain change, update the URLs in
  Ads as well.**
- **2026-10-23 (commit 8de553f):** the conversion used to fire on every homepage
  load, so Ads was optimizing for page loads — consistent with the 12-second visits
  and bot traffic. It now fires once per page view on the visitor's first real
  action: `map_pin_click`, `gallery_card_click`, `gallery_website_click`,
  `digest_signup`, `notify_enabled`, or `app_installed`. Same conversion label as
  before; only when it fires changed.
- Expect reported conversions to drop sharply (from ~490/month to dozens) and
  automated bidding to relearn for a week or two. Avoid other campaign changes
  meanwhile.
- In the Ads UI the conversion action is still named "Page view conversion" —
  worth renaming (e.g. "Gallery interaction"). Bidding strategy not yet reviewed.
- Earlier (July 2026): targeting fixed; landing page changed so the map leads and
  signup asks only appear after the visitor scrolls (addressing an ~89% instant bounce).

---

## AdSense

- **2026-06-15:** first application rejected (reason unspecified). Likely cause: the
  gallery directory was rendered entirely by JavaScript, so crawlers saw an empty
  page. Fixed 2026-07-01 by baking static gallery cards into `index.html`
  (`render_gallery_html.py`, runs in the daily build).
- **2026-07-15:** second rejection — "Low value content." A content-depth problem,
  not a code bug.
- **2026-07-16:** added `about.html` and per-borough write-ups on the homepage. Since
  then: walking routes, visitor guide, area pages, and the weekly new-shows archive.
- Re-reviews were requested repeatedly: rejected again 2026-07-30, 08-17, 09-15 and
  10-09, every time for `nyc-gallery-app.netlify.app` ("Low value content").
- **2026-10-26:** that entry could no longer pass review: since the domain move it
  301s away, so AdSense shows ads.txt "Not found". Added `nycgallerytracker.com` as
  a new site (verified via the AdSense code snippet already in `<head>`; ads.txt is
  live there) and requested review → status **"Getting ready."** The old
  netlify.app entry was deleted the same day.
- **2026-11-06:** `nycgallerytracker.com` rejected — **"Low value content"** again
  (seventh rejection overall, first on the new domain; confirmed on AdSense → Sites
  2026-11-09, status "Needs attention"). The wording now stresses more than content:
  a site must "provide substantial unique value, establish a consistent presence on
  the web, and show a level of user interest that supports a commercial advertising
  partnership", and before resubmitting should "exhibit ongoing curation and
  structural maintenance" and "generate and sustain genuine user interest."
  Read: Google is also judging traffic and reputation (≈all-new 12s visits, 3 pages
  indexed, 0 inbound links), not just page text — resubmitting before those move is
  likely to fail again.
- **2026-11-24:** still "Needs attention — Low value content" (last updated Nov 5).
  Ads.txt still shows "Not found" in AdSense; live file re-checked OK (200, text/plain,
  correct pub ID). Recommendation: request re-review ~early Dec, once the Manhattan
  expansion pages are indexed.
- Monetization ideas parked until approval: paid gallery sponsorships (pinned/starred
  listing, ~$50/month) and featured-artist banner slots.

---

## Open follow-ups

- [ ] **By Thu 2026-12-03:** post the r/nycart holiday draft (in "Holiday hours page" above).
- [ ] **~2026-12-07:** in GA4, check whether people use the new map features
      (`locate_me`, `locate_hint_tap`, `area_filter`, `legend_toggle`).
- [ ] **~Dec 18 holiday-hours run:** consider also saving opening times, so the map can
      show "open now" instead of "open today".

- [x] 2026-11-24: push notifications had been broken since the 10/12 domain move
      (OneSignal Site URL was still the netlify.app address). Fixed in OneSignal →
      Settings → Push & in-app → Site setup; icon set to /icons/icon-256.png. Verified:
      no OneSignal error on the live homepage. Old netlify.app subscribers likely need
      to opt in again.

- [ ] **~2026-10-30:** read GA4 Reports → Engagement → Events with a week of real
      data. What do engaged visitors do? Which galleries/boroughs? Map or list?
- [ ] **~2026-10-30:** check Google Ads spend, CPC and conversions after the
      conversion change.
- [ ] **~2026-10-28:** confirm the asset group and 6 sitelinks passed review
      (Assets → status column) and impressions recovered.
- [ ] Rename the Ads conversion action; review the campaign's bidding strategy.
- [ ] AdSense rejected `nycgallerytracker.com` 2026-11-06 ("Low value content").
      Hold the re-review until indexing, inbound links and returning visitors improve.
- [ ] Re-check Search Console indexed count.
- [ ] Review the homepage as a first-time visitor (phone) — why do people leave in seconds?
- [x] 2026-10-23: homepage Queens note claimed "nearly as many galleries as Brooklyn";
      data showed 5 vs 55 (data correct, no mis-tagged boroughs). Rewrote the note.
