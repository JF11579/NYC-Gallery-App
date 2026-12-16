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
- **2026-12-03:** a reader emailed 11/25 (hello@, landed in Promotions) with fixes.
  **+14, -1 -> 970.** Added: Grey Art Museum, times (151 Lafayette), Gallery 456 /
  CAAC, Olney Gleason (509 W 27th + 297 10th Ave), Marge (stairwell, 4 Cortlandt
  Alley), Mmuseumm (weekend-only), Printed Matter (Google calls it a bookstore), and
  second/third locations for Zwirner (533 W 19th, 537 W 20th), Hauser & Wirth
  (542 W 22nd, 443 W 18th), Pace (510 W 25th), Shainman (513 W 20th), LOMEX
  (89 Walker #2R). Removed O'Flaherty's (website now redirects to an unrelated
  business). D Lan and Mignoni were already in from the 11/24 run.
  Map bug fixed: pins at the same point but with different address spellings
  ("105 Henry St 5 Basement" vs "Store 5") drew two stacked pins and only the top
  one was clickable. buildingKey now strips "basement", and groupByBuilding also
  merges pins at identical coordinates (2 stacked pins -> 0).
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
**Not posted yet.** 12/2: the long 11/30 draft (~10 topics, ~400 words) was replaced
by a short one with two things: the open-today map (useful to locals, and it shows
off the site's improvements) and the "what's missing?" ask. Thanksgiving, Christmas-week
closures (unverified: no data yet), the tree/Bryant Park items and the holiday page
link were dropped. Post **Fri 12/4 or Sat 12/5 morning** so it's useful for that Sunday.
Check r/nycart's self-promotion rules first.

> **Title:** Most NYC galleries are closed Sundays and Mondays, so I made my map show
> which ones are open today
>
> I run a free map of NYC's walk-in galleries (nycgallerytracker.com), about 950
> across the five boroughs.
>
> Something I kept running into: on a Sunday only about 3 in 10 are open, and on a
> Monday about 1 in 3. So the map now shows galleries that are open today as solid
> dots and closed ones as hollow rings, based on the hours each gallery lists on
> Google. Green means a new show went up in the past week.
>
> If you know a gallery that's missing, or one whose hours are wrong, tell me and
> I'll fix it.

12/2: removed the holiday page's unverified "most galleries close Christmas to New
Year's" claims (intro, What to expect, and the "assume many galleries will be closed"
placeholders). After the Dec 18/26 runs, the page can say what galleries actually did.
Still general knowledge, not data: the December and January lines in "What to expect".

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

## Weekly digest email (changed 2026-12-03)

The Monday email used to list every changed gallery (200-300) with a link to its
own website, and sent ~5 visits a month to our site. Now every link points to our
pages, tagged `utm_source=digest&utm_medium=email&utm_campaign=digest-YYYY-MM-DD`:
this week's archive page at the top; "New this week": up to 12 galleries with a new
show title (shop/fair/fundraising/press headings filtered out, one per area in turn);
then counts per neighborhood, each linking its area page. Highlight links jump to the
gallery itself: area pages give each gallery `id=gallery_anchor(name, address)`
(site_common.py, name slug + street number) and highlight it with `:target`. The workflow waits 120s
before sending so the archive page is deployed. Preview without sending:
`python3 render_weekly_digest.py --preview`. Check GA4 (Traffic acquisition,
source "digest") after the 12/7 send.

**2026-12-09: weekly email and archive missed 11/30 and 12/7.** GitHub starts the
noon-UTC schedule 8-13 hours late; both Mondays' runs began after midnight UTC
(Tuesday), and the old rule only published on a UTC Monday. Now the archive
publishes on the first run of each Monday-anchored week, and the email sends only
from the run whose build created a new weekly page (workflow compares the
new-shows/ listing before and after the build), so a late start can't skip it and a
second run can't resend it. Email window aligned with the page (7 days incl. today).

## Site email (hello@)

- **2026-12-16:** hello@ moved to Google Workspace (Business Starter). Domain verified;
  MX now Google only, SPF `include:_spf.google.com` (ImprovMX removed). Reason: Gmail ends
  "Send as" for outside addresses in Jan 2027. Outreach drafts now come from hello@ directly.
- [ ] **~Dec 18-19:** DKIM (Google needs 24-72 h after Gmail activation), then add the
      `google._domainkey` TXT in Netlify DNS and start authentication.
- [ ] Remove old "Send as hello@" from the personal Gmail; cancel ImprovMX.
- [ ] Put hello@ on the About page.

## Gallery outreach

- Log of who has been emailed: check Gmail `in:sent` from hello@ before drafting.
- **11/17:** 10 Brooklyn galleries. Replies: KAJE, Field of Play, The Ritual Division
  (curator will link to us; tips: Gallery 198, Gowanus Dredgers
  boathouse, Judgy Baby opening 2027, Arts Gowanus directory).
- **11/24 SENT:** 5 galleries with new shows (Krause, Ki Smith, Equity, AMR Art
  DUMBO, 14BC) + replies to Ritual Division and Field of Play. All 7 went from the
  personal address, not hello@. Ubu Gallery got a second copy of the 11/17 email.
- **12/9 SENT** from hello@ (asked for installation images for the new Instagram @nycgallerytracker): 10 galleries with new shows in the
  12/9 roundup: Van Der Plas, Dashwood Projects, CHART, Chozick Family, apexart,
  Alexander Gray, DC Moore, Lincoln Glenn, Berry Campbell, Gallery Henoch.
- **12/16 check:** no replies to the 12/9 batch. Dashwood bounced (bad address); dropped.
- Gallery 198 (198 24th St): Google lists it as an event venue with no hours, so
  the search misses it. Add by hand if it keeps regular walk-in hours.

## Google Analytics (GA4)

**2026-12-03 — tracking bug found and fixed (bff5c19, 1ea3636).** Every page except
the homepage had sent nothing to GA4 since the 10/23 tagging: `gtag/js?id=G-2Q4K9KZL0R`
returns 404 now that the GA4 and Ads tags are one combined Google tag. The homepage
worked only because it loads gtag.js by `AW-18248246550` and calls `config('AW-…')`
before `config('G-…')`. All pages now do the same (`GA_HEAD` in site_common.py;
hand-made pages patched). Verified live: routes/chelsea.html sends page_view to
G-2Q4K9KZL0R. Side effect: Ads remarketing now sees every page. Inner-page data
(area pages, holiday page, routes) starts 12/3; everything earlier is homepage only.

**28 days Nov 5 – Dec 2 (homepage only):** 1,301 users, ~20 returning (first_visit
1,281). Sessions: Direct 875 (11s; 11/10–12 Reddit spike, iPhone app hides the
referrer), Cross-network ads 419 (6s), Organic Social 125 (23s), Organic Search 33
(42s, 79% engaged, the best traffic). What visitors do: 29% move the map, 12% click
pins (5 each), 33% scroll past the map, 4% click out to a gallery site, 18 digest
sign-ups. New map features barely used (area_filter 3 users, locate_me 2,
legend_toggle 2). Last 7 days: ~43 users from NJ data-centre towns (Piscataway,
Clifton, North Bergen, Secaucus) and a run of European visitors — check Ads
location targeting. Digest email drives ~0 visits: it links gallery sites directly.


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
- **2026-12-02 check (last 30 days, ~Nov 2 - Dec 1):** $31.82 spent, 474 clicks
  (~$0.07 each), 44.7K impressions, Performance Max, Maximize conversions, $1/day,
  "Limited by budget". Asset group "Eligible" (was Limited in Oct); all 6 sitelinks Eligible.
- **The 10/23 conversion fix never reached bidding.** Change history: on 2026-07-14 the
  GA4-imported `user_engagement` event was made the Primary conversion and our site tag
  ("Page view") set to Secondary (observe only). `user_engagement` fires for almost any
  visit of a few seconds, so Ads reports 326 conversions / 68% conv. rate and optimizes
  for that. Our site tag (real gallery interactions) recorded **3 in 30 days** (last Nov 15),
  i.e. ~$10 per real interaction from ads.
- 2026-12-02: renamed the site tag "Page view" -> **"Gallery interaction"** (ID 7652011865).
  Still Secondary. Bidding not changed, decision pending with Joe.
- Sitelink text is out of date: "Filter by Borough" / "Filter by borough, style, or hours"
  (now a neighborhood menu, no style filter) and "300+ locations" (now ~950).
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

**Session 2026-12-03 summary:** 5 Brooklyn outreach emails sent; reader fixes (+14
galleries, map stacked-pin bug, 970 total); homepage count now "more than 950";
outreach spreadsheet rebuilt (local file, 970 galleries, 20 sent); GA4 fixed on all
pages; weekly digest links to our pages (gallery anchors + UTM); Ads YouTube goals
removed. Next:
- [ ] **Mon 12/7 onward:** GA4 traffic from source `digest`: did the new email bring visits?
- [ ] Next outreach batch from the spreadsheet (162 unsent Wave 1); mark Sent column.
- [ ] Any reply from the reader who sent fixes (thank-you sent 12/3)?
- [ ] ~12/17: GA4 Pages report, first real numbers for area/holiday/route pages; which
      countries engage (consider excluding junk countries in Ads).

- [x] 2026-12-02: short r/nycart post is up (open-today map + location button + missing-galleries ask).
- [ ] **~2026-12-03/04:** read r/nycart replies; add missing galleries, fix wrong hours.
- [x] 2026-12-03: new map features barely used so far (area_filter 3 users, locate_me 2).
- [ ] **~2026-12-17:** GA4 Pages report — first real numbers for area pages, holiday page, routes.
- [ ] **~Dec 18 holiday-hours run:** consider also saving opening times, so the map can
      show "open now" instead of "open today".

- [x] 2026-11-24: push notifications had been broken since the 10/12 domain move
      (OneSignal Site URL was still the netlify.app address). Fixed in OneSignal →
      Settings → Push & in-app → Site setup; icon set to /icons/icon-256.png. Verified:
      no OneSignal error on the live homepage. Old netlify.app subscribers likely need
      to opt in again.

- [ ] **~2026-10-30:** read GA4 Reports → Engagement → Events with a week of real
      data. What do engaged visitors do? Which galleries/boroughs? Map or list?
- [x] 2026-12-02: Google Ads checked (see Google Ads section). Asset group + sitelinks
      Eligible; conversion action renamed "Gallery interaction".
- [ ] Ads decision: bidding optimizes for GA4 `user_engagement` (weak signal); only 3 real
      interactions/month from ads. Options: keep, switch primary to Gallery interaction, or pause.
- [x] 2026-12-03: campaign goals set to campaign-specific Engagements (Website source only);
      YouTube follow-on views and YouTube-hosted engagements removed. Location option left
      at "Presence or interest" on purpose (keeps visitors abroad planning NYC trips).
      Budget is $1/day.
- [ ] AdSense rejected `nycgallerytracker.com` 2026-11-06 ("Low value content").
      Hold the re-review until indexing, inbound links and returning visitors improve.
- [x] 2026-12-02 Search Console (data to 11/26): **29 indexed** (was 3 on 10/23), 22 not.
      20 are "Discovered - not indexed" and never crawled: bronx, bushwick, dumbo,
      east-village, manhattan, soho, staten-island, tribeca, upper-east-side, williamsburg
      area pages; /new-shows/ index + 7 weekly pages; privacy; routes/williamsburg.
      2 are "alternate with canonical" (fine). All 20 are in sitemap.xml and linked from
      the homepage, so it's crawl priority, not a site bug.
      Search, last 28 days: 104 clicks, 2.84K impressions, avg position ~11.
      Top pages: holidays page 38 clicks (Thanksgiving spike 11/26-27), galleries/chelsea 24,
      home 19, routes/chelsea 5, routes/soho 5.
      2026-12-02: requested indexing (URL Inspection) for galleries/soho, tribeca, bushwick,
      williamsburg, dumbo. All 5 accepted. Sitemap last read 12/1, 49 pages, Success.
- [ ] Re-check Search Console ~2026-12-16: did the 20 waiting pages get crawled? If the 5
      requested ones went in, request the next batch (east-village, upper-east-side, manhattan,
      bronx, staten-island, /new-shows/).
- [ ] Review the homepage as a first-time visitor (phone) — why do people leave in seconds?
- [x] 2026-10-23: homepage Queens note claimed "nearly as many galleries as Brooklyn";
      data showed 5 vs 55 (data correct, no mis-tagged boroughs). Rewrote the note.
