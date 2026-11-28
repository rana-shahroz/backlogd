# Reviewed library import — updated 2026-11-28

The current seed has 880 distinct game/expansion records, including the separately sourced PS Plus catalog. The full 16-file PlayStation screenshot audit is in `playstation-screenshot-audit.csv`: 192 rows, 8 demo/bonus rows excluded, 2 repeated rows, 182 unique platform copies and 134 full-game titles. All screenshot games are owned per the user's explicit instruction, including PS Plus badges. Physical/code additions bring the owned PlayStation list to 143 titles. The Steam shortcut export excludes 37 Steam-library overlaps and imports 106 cards.

## Decisions applied

- User specifically requested FF14's long free trial as playable: included as **Free trial**, not paid ownership. FF16's demo remains excluded; the separate full FF16 game retains its user-confirmed Finished history from Backloggd.
- Backloggd screenshots show 37 Played and one Playing (Grand Theft Auto VI). No visible personal ratings, finish dates, or hours. Do not infer these from cover art or list position.
- Publisher-confirmed Life is Strange Collection has True Colors and Double Exposure on disc; Remastered, Before the Storm Remastered and Life is Strange 2 are delivered by digital code. User confirms codes not yet redeemed. All five games are included. Source: https://press.it.square-enix.com/ALL-FIVE-ICONIC-LIFE-IS-STRANGE-GAMES-DLC-RELEASING-IN-ONE-PACKAGE-ON-
- Final Fantasy I–VI physical collection is represented by six Pixel Remaster entries with a shared bundle label. Platform Switch, intended playing device Switch 2. Official bundle reference: https://www.nintendo.com/us/store/products/final-fantasy-i-vi-bundle-switch/
- Resident Evil 2/3/4 screenshot artwork identifies remakes; dated names prevent accidentally merging with the originals.
- Death Stranding and Director's Cut remain separate edition entries. Kingdom Hearts cloud collections and FF X/X-2 remain bundle entries. DQ I & II HD-2D Remake remains a compilation entry.
- Backloggd expansions retain a parent-game field and series; they are not collapsed into a base-game completion record.
- All screenshot full games are marked Digital owned per user confirmation on 2026-11-28. Catalog-only discoveries remain PS Plus catalog, separate from owned copies.
- Repeated boundary rows for GTA V and Darktide were consolidated. FC26 has distinct PS4 and PS5 copies; the earlier incorrect PS5 label on its first row was corrected.
- Series shelves are inferred from game titles, not claimed to be an exact export of the user's Steam collections.

## Review points

1. I Walk Among Zombies: volume number is not legible. Entry preserves uncertainty.
2. ZERO PARADES: Director's Cut: corrected from the earlier misread title using official Steam artwork.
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

All current covers use original-quality official Steam, PlayStation or Nintendo artwork. Screenshot crops are not published. Steam artwork on a console card does not imply Steam ownership. Sources are stored in `artwork-metadata.json` and each game record.

124 PC Metacritic values were supplied by Steam app metadata on 2026-11-27. These are critic scores, not the user's Backloggd ratings. HLTB estimates have now been verified from public game pages for 508 entries. Values are rounded to 0.1 hours from the published seconds, with category submission counts required. The three categories can have different coverage. Multiplayer-only entries and ambiguous editions are excluded; `hltb-missing.json` lists all remaining gaps. Discovery used exact-title catalog links from https://github.com/leinstay/steamdb plus reviewed public HLTB links; numeric estimates came directly from HLTB, not the catalog. Original search API access was denied, so protected search was not used. Successful public game-page responses are cached locally. No HLTB estimates were guessed.

Raw source images remain local and ignored. No professional-homepage files are edited.
