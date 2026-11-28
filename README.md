# Backlogd

A free, static personal games library, designed for GitHub Pages. Dark cover-art shelves, platform copies, collections, personal ratings, playthroughs, and a journal. No framework or runtime package dependencies.

## Current status

- Working: responsive library, title/series/collection search, status and platform filtering, sorting, add/edit/remove, multiple platform copies, collections/series, wishlist/purchase-year fields, metadata fields and reviewed PC critic scores, playthrough create/edit/delete, journal, browser saving, JSON backup/restore and CSV/Steam-JSON import review.
- Optional cloud client and SQL are included. **No Supabase project is provisioned or connected.** Live authentication/database behavior must be verified once configured. Sync is manual, not automatic background sync.
- US PlayStation Plus Premium is recorded as the user's subscription. Screenshot PS Plus entries are imported; the complete live catalog is **not imported or verified**.
- Exact Steam collection export, ongoing PSN/Nintendo account sync, scheduled HLTB refreshes, automatic exclusivity checking and per-session timers are not implemented.

## Current personal-library import

The library contains 880 game/expansion records: the reviewed personal library plus 619 PS Plus catalog titles (overlaps merged). Sony’s US Game Catalog, Classics Catalog and Ubisoft+ Classics feeds were checked on 27 November 2026. Availability is a dated snapshot, not a live entitlement check; PS3-only cloud titles absent from those feeds and previously unclaimed monthly games are not inferred.

- 187 Steam entries, including the explicitly requested FINAL FANTASY XIV free trial.
- PS4 and PS5 entitlements retain their native platform labels; all PlayStation screenshot games are recorded as owned Digital copies per the user’s 2026-11-28 confirmation, including PS Plus-badged entries. Separately browsed catalog access remains PS Plus catalog.
- Switch titles and Switch 2 editions are distinguished where visible or user-reported; uncertain editions are noted.
- 37 Backloggd entries are Finished per the user’s confirmation; all other imported games are Backlog. A one-time migration preserves 100% completion, notes, ratings and journals. **The supplied screenshots contain no visible ratings or dates**, so none are invented.
- Life is Strange Collection is expanded into its five games. Three code-delivered games are owned but unredeemed, per user confirmation. The other two are on disc.
- FINAL FANTASY I–VI Collection is expanded into six game entries; those six physical entitlements are not six cartridge purchases. Other compilations are retained as collections when individual contents have not been mapped.
- 124 Metacritic scores are supplied by Steam’s public metadata and labelled PC (Steam source), including on cards. Console scores remain unknown. HLTB estimates are populated for 508 entries. Original publisher artwork replaces screenshot crops; 45 illustrated collection cards use representative series artwork. I Walk Among Zombies uses representative Vol. 1 artwork while its owned volume remains unconfirmed.
- Historical entries without ownership evidence have platform Unspecified and ownership Unknown. No platform is inferred from a game's availability.

Every imported entry has source references and import notes accessible in its detail view. `imports/` contains reviewed transcriptions, a JSON backup, a CSV, a summary, and the remaining review points. Raw screenshots and fetched raw HTML/API responses are ignored and are not deployed. Extracted/official artwork remains the property of its rights holders.

Existing browsers can click **Add imported library**. This saves a recovery snapshot under `backlogd-library-v1-before-curated-import`, replaces untouched demo data, merges confirmed platform copies, and preserves personal ratings, progress, notes and playthroughs. Export JSON first for an independent backup. New browser profiles load the reviewed library by default. This is a website-content update, not cloud synchronization.

Rebuild the reviewed import locally with `python scripts/compile-library.py` (requires Pillow and the locally supplied screenshots). Do not re-run metadata network fetches just to build the static site. `npm run build` uses committed reviewed data and artwork.

## Local development

Requires Node 18+ and Python 3. No npm install required.

```sh
npm test
npm run build
npm run dev
```

Open http://127.0.0.1:4173. If the port is occupied, use `python3 -m http.server 44871 --bind 127.0.0.1` and open that port. Run `BACKLOGD_URL=http://127.0.0.1:44871 python tests/browser_smoke.py` with Python Playwright/Chromium installed for the browser regression check.

`npm run build` copies only application files and assets into `dist/`. All URLs are relative, so the build supports `/backlogd/` on GitHub Pages. No root website changes are required. Browser storage belongs to the browser and origin: local development data does not automatically transfer to GitHub Pages. Export/import a backup to move it.

## Import your library

Use **Import your games** or **Settings → Import file**. Review the titles before confirming. Remove preview games is checked by default. Reimporting protects existing progress, ratings, notes and playthroughs; it adds platform copies and updates Steam lifetime minutes. IDs, Steam app IDs, or exact case-insensitive titles identify duplicates. Different editions with identical names should be renamed before merging.

Accepted formats:

1. Backlogd v1 JSON backup. Merge by default, or explicitly replace the entire library.
2. Steam Web API GetOwnedGames JSON (`{"response":{"games":[...]}}`). Name/app ID/playtime are imported. Collections are not available in this payload. No API keys belong in the file.
3. CSV with `title` (or `name`) and optional `platform`, `ownership`, `playingOn`, `status`, `collections`, `series`, `rating`, `purchaseYear`, `cover` columns. Collections use semicolons within the cell. See `examples/import-template.csv`.

Supported platforms: Steam, PS5, PS4, Switch 2, Switch, Unspecified, Other. Unsupported values become Other. Status: Backlog, Up next, Playing, Paused, Finished, Completed 100%, Dropped, Wishlist. Unsupported or blank status becomes Backlog; legacy Played imports become Finished. Use the optional ownership column: Digital, Physical, PS Plus catalog, PS Plus claimed, PS Plus (unverified), Library access, Bundle code, Bundle code (unredeemed), Free trial, Unknown, Borrowed, or Not owned. The default is Digital (Not owned for Wishlist). playingOn optionally records the intended play platform.

Screenshots, saved HTML and physical-case photos need conversion before app import; send them to the project assistant rather than uploading them to the app. Do not send Steam/PSN/Nintendo cookies or passwords. A public Steam profile does not guarantee anonymous game-library access.

## Optional free cross-device syncing

GitHub Pages hosts static files; it cannot persist edits from your browser to a database by itself. Browser localStorage does **not** sync across devices. The optional Supabase connection supplies authenticated storage, using only its Free plan. There is no payment or upgrade code in this app.

1. Create a **Free** project at https://supabase.com/dashboard. Do not upgrade or enable paid add-ons.
2. Run `supabase/schema.sql` once in its SQL editor. This creates one JSON library per authenticated user with row-level security and a revision-checked save function.
3. In Authentication → Users, create your own email/password user (confirm it through the dashboard if necessary). Disable public signups if this project is only for you. No email delivery service is required for dashboard-created, confirmed users.
4. Find the project's URL and **publishable** key (or legacy **anon** key) in project settings. Never use a secret/service-role key in the browser or repository.
5. On Backlogd, open Settings & sync; enter URL, public key and your email/password. These credentials are used directly against your Supabase project. The password is cleared after login; the auth session remains only in memory and you sign in again after reload. Configuration is not published to GitHub.
6. On the first device, click **Save to cloud**. On another device, connect to the same project/account and click **Load from cloud**. Export local work before loading a different snapshot.
7. Subsequent saves check the revision last loaded/saved on that device. If another device has saved since then, the server rejects an outdated write. Export local data, load cloud, then import the local backup with Merge to preserve both sets of games. For conflicting edits to the same game, merge keeps the loaded cloud record's personal fields; reconcile those manually.

Do not treat this as real-time collaborative editing. Browser tabs share local storage; different devices use manual cloud save/load. Anyone finding the public page can use their own browser library but cannot edit your database rows without your account. The SQL is owner-scoped even for other authenticated users. App code and preview artwork are public; your edited local library is not automatically published into the repository.

Free-plan limits and idle pausing can change. As checked on 2026-11-27, Supabase lists 500 MB database storage and pauses free projects after a week of inactivity: https://supabase.com/pricing . Keep JSON exports; automated backups are not included in this setup. If paused, resume the project in its dashboard. Local saving continues while cloud is unavailable.

### Cloud verification after setup

- Save library on device A; load on B; verify a playthrough and rating match.
- Save a change on A; ensure B's stale save is rejected.
- Verify unauthenticated requests cannot read the table.
- With a second test user, verify it cannot read or modify the first user's row.
- Export before experimenting with conflict resolution or changing projects.

## Publishing

The workflow deploys `dist/` to a separate GitHub Pages project, **not** the professional homepage repository. Public project repositories can use GitHub Pages without a paid plan. Pages publishes from the root of the `gh-pages` branch; the Actions workflow updates that branch after tests pass. The project route is `/backlogd/`; moving to `/games/` can be a later deployment change.

The page has `noindex,nofollow` and no link from the professional homepage. Those are discoverability hints, not access control. This app has no artificial client-side password wall.

## Data conventions

- A game has multiple ownership/access copies and separate playthroughs; replaying does not erase earlier journal entries.
- Imported Steam lifetime minutes are distinct from manually logged playthrough hours; never sum them together.
- PS Plus catalog access, claimed monthly games and purchased copies are separate ownership choices. A Premium subscription does not mean every historical PS Plus game is available.
- Metacritic stores platform/source, HLTB stores source and three time estimates, and HLTB has a separate checked date. Missing data remains blank.
- Exclusivity is a manually supplied label, separate from the platforms you personally own.
- Manual edits to preview games keep their SAMPLE provenance. Import verified games with Remove preview games selected to replace them.

## Verification

`npm test`: import parsing, duplicate handling, personal-field preservation, backup round trips, invalid values, filtering and safe URL/text handling.

`tests/browser_smoke.py`: real Chromium flow covering covers, search, status persistence, add/edit, safe text, journal/playthrough changes, collections, backup download, CSV import, preview removal, reload and phone layout/settings.

Live cloud database policies are provided but not end-to-end verified before an actual project is supplied.

### Sorting and HowLongToBeat

Use the library sort menu for title A–Z/Z–A, recently added, personal rating, Metacritic, or shortest/longest main story, main + extras, and completionist estimates. Missing numbers sort last in either direction; ties use natural title order. Bulk imports share an added date. A message explains when a selected sort has no recorded values. Your sort choice is saved on this browser.

HLTB estimates are all-platform community estimates, distinct from personal Steam/playthrough hours. Each imported estimate links to its public game page and records its own checked date. No time is inferred from an unrelated edition or from a multiplayer playtime average. Missing data remains blank. On refresh, existing libraries receive missing estimates for matching games; personal values, progress, notes, and journal entries are retained.

To refresh the reviewed metadata locally: `python scripts/enrich-hltb.py` (requires BeautifulSoup), then `python scripts/compile-library.py`. The first command uses cached successful game pages; add `--refresh` to re-fetch. Public page links in `imports/hltb-mapping.json` are only discovery hints and title identity is verified independently. Protected search endpoints are not used. `imports/hltb-review.json` lists unresolved matches. Raw pages remain ignored. The normal website build requires no scraping, API keys, paid services, or live HLTB requests.

For manually supplied estimates, import a CSV such as:

```csv
title,main,extra,complete,hltbUrl,hltbChecked
Your exact game title,12.5,20,35,https://howlongtobeat.com/game/123,2026-11-27
```

These numbers are illustrative. Metadata-only rows without platform/app ID update matching games only and never add a fictional Steam copy. Leave unknown hours empty. Existing manually entered estimates are preserved; use Edit details to change them.

Deployment runs tests and builds static files, then updates only the `gh-pages` branch of this repository and requests a Pages build. Pages is configured to publish that branch. This avoids the failed Actions artifact lookup; it does not touch the professional website repository.

## Platform combinations and release dates

The platform picker supports any combination (PS4 + Switch means either platform). Platform selection combines with search, access, status and collection filters. Clear filters restores all platforms. Release-year sorting works oldest/newest first, with unknown years last. 811 entries have a primary-store release year; these are the listed edition’s release dates, not necessarily the original title’s debut. Years can be edited manually or imported using releaseYear.

Catalog refresh tools: `scripts/import-psplus.py`, `scripts/enrich-release-years.py`, and `scripts/compile-library.py`. Keep source transcripts and raw responses local. Steam enrichment stops on rate limiting or access restrictions. The build publishes only referenced covers and collection artwork, plus the static icon and hero; screenshot inputs and unused crops are excluded.

## PlayStation CSV and Steam shortcuts

`python scripts/audit-playstation.py` audits all 16 screenshot files, then `python scripts/export-playstation.py` regenerates the downloadable bundle. The screenshots contain 192 rows: 134 distinct full games / 182 distinct platform copies, with 8 demo/bonus rows and 2 repeated rows excluded. EA SPORTS FC 26 in screenshot 16 has both PS4 and PS5 versions. Every screenshot full game is owned Digital per the user’s confirmation, including PS Plus-badged rows.

The 143 owned PlayStation titles (including physical/code additions) are compared with the 187 reviewed Steam screenshot entries. 37 overlaps are excluded from the Steam shortcut export, leaving 106 cards. Four explicit same-game edition aliases are recorded in `imports/steam-overlap-aliases.json`; remakes, expansions and distinct remasters are not indiscriminately collapsed. Backlogd itself retains both platform copies. The ZIP includes all-owned, excluded-overlap and row-audit CSVs, original-quality art and instructions for macOS/Windows.

The importer previews replacement of recognized previous Backlogd PlayStation shortcuts, backs up the complete shortcut file, and then writes the rebuilt list atomically. Recognition requires the Backlogd game launch URL plus its tag or a PlayStation/PlayStation5/PS5 suffix. Similar names alone never authorize deletion. Normal Steam games and unrelated shortcuts are preserved. Retained cards keep app IDs, tags and custom art; orphaned old art is left intact. Cards open `?game=library-ID` detail pages; they do not grant PC licenses or launch console games. Run separately on each computer. Steam may show cards under Uncategorized: search `[PlayStation]`, select all results, and add them to a collection.

`tests/steam_export_test.py` validates replacement of the previous 63-entry import with 106 entries on synthetic macOS/Windows profiles, excluded Steam duplicates, unrelated-shortcut preservation, backups, repeated imports, active-client refusal and file-race protection. Actual Steam client rendering/launch needs checking on the target computers.
