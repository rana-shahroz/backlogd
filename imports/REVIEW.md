# Reviewed library import — 2026-11-27

The import has 281 distinct game/expansion entries and 320 recorded platform/access copies. These are not 281 purchases: historical play, subscription entitlements, bundle contents and the FF14 trial are included. Native-platform counts overlap across the same game.

## Decisions applied

- User specifically requested FF14's long free trial as playable: included as **Free trial**, not paid ownership. FF16's demo remains excluded; the separate full FF16 game is recorded as Played from Backloggd.
- Backloggd screenshots show 37 Played and one Playing (Grand Theft Auto VI). No visible personal ratings, finish dates, or hours. Do not infer these from cover art or list position.
- Publisher-confirmed Life is Strange Collection has True Colors and Double Exposure on disc; Remastered, Before the Storm Remastered and Life is Strange 2 are delivered by digital code. User confirms codes not yet redeemed. All five games are included. Source: https://press.it.square-enix.com/ALL-FIVE-ICONIC-LIFE-IS-STRANGE-GAMES-DLC-RELEASING-IN-ONE-PACKAGE-ON-
- Final Fantasy I–VI physical collection is represented by six Pixel Remaster entries with a shared bundle label. Platform Switch, intended playing device Switch 2. Official bundle reference: https://www.nintendo.com/us/store/products/final-fantasy-i-vi-bundle-switch/
- Resident Evil 2/3/4 screenshot artwork identifies remakes; dated names prevent accidentally merging with the originals.
- Death Stranding and Director's Cut remain separate edition entries. Kingdom Hearts cloud collections and FF X/X-2 remain bundle entries. DQ I & II HD-2D Remake remains a compilation entry.
- Backloggd expansions retain a parent-game field and series; they are not collapsed into a base-game completion record.
- Screenshot platform versions are not proof of purchase. PS Plus badges do not establish catalog versus claimed monthly access. Current access has not been checked.
- Exact duplicate GTA V, Darktide and FC26 rows were consolidated; distinct PS4/PS5 licenses were retained.
- Series shelves are inferred from game titles, not claimed to be an exact export of the user's Steam collections.

## Review points

1. I Walk Among Zombies: volume number is not legible. Entry preserves uncertainty.
2. ZERO PARADOX: Director's Cut: cover title transcribed literally; exact Steam app identity is unverified.
3. Path of Exile: cover's seasonal subtitle does not unambiguously distinguish the numbered sequel. Confirm app identity.
4. Nobunaga's Ambition: Sphere of Influence is a tentative subtitle read from the small cover.
5. Nintendo Kingdom Hearts Melody of Memory cover identification is tentative; the other two Kingdom Hearts items are cloud collections.
6. Nintendo digital Pokémon Legends: Z-A and Final Fantasy Tactics: The Ivalice Chronicles do not show the native edition. Switch 2 is provisional from the user's device context, not verified from a label.
7. The Xenoblade Chronicles 2 digital screenshot uses base cover art; its native edition is unverified. The separately reported physical Switch 2 Edition is retained.
8. Breath of the Wild and Tears of the Kingdom physical package generation needs confirmation. Kept under Switch 2 as supplied by the user, with explicit notes.
9. PSN Ghost of Tsushima and Skyrim subtitles are not legible in the text listing; variants were grouped with the corresponding Steam game and ambiguity noted.
10. Life is Strange code entries belong to the PS5 retail package; native PS4 versus PS5 application versions are not independently verified.
11. Ratings: provide screenshots with visible stars or a CSV/export. Backloggd's live profile is protected by a bot challenge; no access-control bypass was attempted.

## Artwork and metadata

Screenshot crops are used as a reliable fallback. Higher-resolution cover art is used when an exact Steam title match or an official Nintendo product page is available. Steam artwork on a console card does not imply Steam ownership. Sources are stored in `artwork-metadata.json` and each game record.

Eight PC Metacritic values were supplied by Steam app metadata on 2026-11-27. These are critic scores, not the user's Backloggd ratings. HLTB estimates have now been verified from public game pages for 200 entries. Values are rounded to 0.1 hours from the published seconds, with category submission counts required. The three categories can have different coverage. Multiplayer-only entries and ambiguous editions are excluded; `hltb-missing.json` lists all remaining gaps. Discovery used exact-title catalog links from https://github.com/leinstay/steamdb plus reviewed public HLTB links; numeric estimates came directly from HLTB, not the catalog. Original search API access was denied, so protected search was not used. Successful public game-page responses are cached locally. No HLTB estimates were guessed.

Raw source images remain local and ignored. No professional-homepage files are edited.
