# Backlogd

A free, static personal games library, designed for GitHub Pages. Dark cover-art shelves, platform copies, collections, personal ratings, playthroughs, and a journal. No framework or runtime package dependencies.

## Current status

- Working: responsive library, title/series/collection search, status and platform filtering, sorting, add/edit/remove, multiple platform copies, collections/series, wishlist/purchase-year fields, manual metadata fields, playthrough create/edit/delete, journal, browser saving, JSON backup/restore and CSV/Steam-JSON import review.
- Optional cloud client and SQL are included. **No Supabase project is provisioned or connected.** Live authentication/database behavior must be verified once configured. Sync is manual, not automatic background sync.
- US PlayStation Plus Premium is recorded as the user's subscription. The live catalog is **not imported or verified**.
- Steam collections, PSN/Nintendo imports, automatic Metacritic/HLTB enrichment, automatic exclusivity checking and per-session timers are not implemented.

## Preview data provenance

The user supplied https://steamcommunity.com/id/blankis1/ and requested 20 games from that library. On 2026-11-27, the public profile and XML profile were readable, but `/games/?tab=all` and `/games?tab=all&xml=1` redirected to Steam login in this environment. Therefore **the 20 seed games are generic preview titles, not a verified ownership import**. Every card is marked SAMPLE and the library has a visible preview notice. Personal completion, ratings, playtime and journal entries are not invented. Progress starts Unsorted.

Artwork was retrieved from Steam's public app artwork CDN on 2026-11-27; app IDs are in `seed.json`. Artwork remains the property of its respective rights holders. Do not imply Steam affiliation. Scores and HLTB timings remain unknown until supplied or verified. Series labels are preview organization and editable.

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

Supported platforms: Steam, PS5, Switch 2, Switch, Other. Unsupported values become Other. Status: Unsorted, Backlog, Up next, Playing, Paused, Finished, Completed 100%, Dropped, Wishlist. Unsupported or blank status becomes Unsorted. Use the optional ownership column: Digital, Physical, PS Plus catalog, PS Plus claimed, Borrowed, or Not owned. The default is Digital (Not owned for Wishlist). playingOn optionally records the intended play platform.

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

The workflow deploys `dist/` to a separate GitHub Pages project, **not** the professional homepage repository. Public project repositories can use GitHub Pages without a paid plan. Enable Pages with GitHub Actions as its source. The project route is `/backlogd/`; moving to `/games/` can be a later deployment change.

The page has `noindex,nofollow` and no link from the professional homepage. Those are discoverability hints, not access control. This app has no artificial client-side password wall.

## Data conventions

- A game has multiple ownership/access copies and separate playthroughs; replaying does not erase earlier journal entries.
- Imported Steam lifetime minutes are distinct from manually logged playthrough hours; never sum them together.
- PS Plus catalog access, claimed monthly games and purchased copies are separate ownership choices. A Premium subscription does not mean every historical PS Plus game is available.
- Metacritic stores platform/source, HLTB stores source and three time estimates, and both share a checked date. Missing data remains blank.
- Exclusivity is a manually supplied label, separate from the platforms you personally own.
- Manual edits to preview games keep their SAMPLE provenance. Import verified games with Remove preview games selected to replace them.

## Verification

`npm test`: import parsing, duplicate handling, personal-field preservation, backup round trips, invalid values, filtering and safe URL/text handling.

`tests/browser_smoke.py`: real Chromium flow covering covers, search, status persistence, add/edit, safe text, journal/playthrough changes, collections, backup download, CSV import, preview removal, reload and phone layout/settings.

Live cloud database policies are provided but not end-to-end verified before an actual project is supplied.
