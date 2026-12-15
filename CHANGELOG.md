# Changelog

## 0.8.0 (first public PSP release, 2026-12-15)

- Packaged the verified 0.4.88 English PPSSPP HD build for the original Japanese v1.02 ISO. The game data and output checksum are unchanged.
- Added Retro Trans Automatic support for NPJH50747 and manual installation instructions. See the [release notes](docs/releases/v0.8.0.md).

## 0.4.88 (local PPSSPP HD, 2026-12-15)

- Centered “Not yet stabled” on the Results tab. The Stable field now measures the complete training base and trainer name before reducing the font width.
- Fixed the manager's surname in the 2014 introduction and matched the foal's name and year to the auction card. Reviewed all three versions of the secretary's reply. See the [horse card and manager checks](docs/v0488-stable.md).

## 0.4.87 (local PPSSPP HD, 2026-12-15)

- Translated the Payouts amounts to English yen with digit grouping. Gave the race number, weather and track condition separate space in the top strip.
- Separated jockey, horse and finishing position in the post-race menu. Positions now read “1st”, “2nd”, “3rd” and so on. See the [race result checks](docs/v0487-results.md).

## 0.4.86 (local PPSSPP HD, 2026-12-15)

- Changed the Paper's pedigree facts to horizontal English. The sire's top foal now uses its Latin name, and wins use the English race titles.
- Repeated runner numbers in the pedigree cells and labeled the Square button “Next horse” in the footer. See the [Paper controls and verification](docs/v0486-paper.md).

## 0.4.85 (local PPSSPP HD, 2026-12-15)

- Redrew all 11 Change Tactics headings at double resolution. White labels on dark olive and dark labels on the five colored cells replace the fuzzy outlines. See the [in-game comparison and checks](docs/v0485-tactics.md).

## 0.4.84 (local PPSSPP HD, 2026-12-15)

- Redrew the farm manager contract panel in the HD font. The training focus badge, four grades, names and fees now have separate space. Shortened the replacement option to “Swap.”
- Horse details and lists now use the same Latin club names as the other owner screens, including Thunder R. See the [contract and owner checks](docs/v0484-contracts.md).

## 0.4.83 (local PPSSPP HD, 2026-12-15)

- Translated all 11 farm districts on the Hokkaido map. Mukawa and the other selected districts now use bold dark lettering on a yellow highlight.
- Shortened district descriptions to fit the map panel and made the spelling of Mombetsu consistent with its label.
- Removed the second keyboard for the domestic farm name during setup, including the 2014 start. The game now derives the sorting entry from the confirmed name. See the [farm setup checks](docs/v0483-farm-map.md).

## 0.4.82 (local PPSSPP HD, 2026-12-15)

- Custom Latin names now use the variable-width font in dialogue, regular labels, the typing preview, race commentary and the newspaper. The cursor follows the typed letters.
- The display code reads existing fullwidth names without changing saved names or character limits. See the [custom name checks](docs/v0482-custom-names.md).

## 0.4.81 (local PPSSPP HD, 2026-12-15)

- Translated the domestic farm naming choices to “Ranch” and “Farm” in the same order as the question. Translated the editor's suffix choices too.
- Fixed the player's domestic farm name so the confirmation shows the chosen ending with a space. Both choices previously displayed “Farm”. See the [menu and confirmation checks](docs/v0481-farm-endings.md).

## 0.4.80 (local PPSSPP HD, 2026-12-15)

- Fixed the squeezed fractions on the Finish screen. Times and margins now start at the same position, and the results table and winner details use proportional letter spacing.
- Added space between horse names and origin marks. Shortened the two longest statuses to “Dist.” and “DNF” on this screen. See the [in-game examples and checks](docs/v0480-finish.md).

## 0.4.79 (local PPSSPP HD, 2026-12-15)

- Translated the newspaper's betting labels and horse origin marks. Moved the selection arrow beside the runner number to clear the origin mark.
- Balanced two-line names in the newspaper so “Par ci Par la” breaks after “ci”.
- Adjusted spacing in live commentary and centered camera captions using the width of the letters. See the [screens and checks](docs/v0479-paper-and-camera.md).

## 0.4.78 (local PPSSPP HD, 2026-12-15)

- Fixed Japanese horse names on the Turf and Dirt Course Records pages when a horse sets a new record during play. The display now uses the game's English horse names for existing saves as well. Checked the [nine Chukyo records and all eleven tabs](docs/v0478-course-records.md).

## 0.4.77 (local PPSSPP HD, 2026-12-14)

- Set the race title, horse, sire and dam horizontally on the original race newspaper. Each runner stays under its own tipster marks, odds and number.
- Added a Square button shortcut to cycle through visible runners. The triangle marks the selected horse and the footer repeats its name and pedigree in larger type. See the [in-game screens and verification notes](docs/v0477-newspaper.md).

## 0.4.76 (local PPSSPP HD, 2026-12-14)

- Formatted YTD Purse in yen on the Leading Owners and Leading Breeders pages, including zero earnings.
- Redrew the full Explosiveness heading in the stallion list and shortened Private Ownership to Private in the Status column so it clears the stud name.
- Added an [interactive horizontal racecard study](work/ui/v0476-racecard.html) for review. The in-game racecard is unchanged. See the [screen checks and design notes](docs/v0476-standings.md).
- Revised the mockup to match the printed race newspaper. It now includes two nine-runner pages, bracket shading, race badges, recent form and a separate page of predictions. This revision changes only the mockup and its documentation.
- Added a [separate comparison](work/ui/v0476-newspaper.html) that keeps the original tipster grid and tests two ways to read names horizontally. The ISO remains unchanged.

## 0.4.75 (local PPSSPP HD, 2026-12-14)

- Translated all 30 horse ability choices and redrew the option labels, grades and distance range on the racehorse and stallion panels.
- Translated the custom jockey's missing surname and given name prompts.
- Removed the Phonetic row from the trainer, owner and farm cards. Raised the trainer's traits, owner silks and farm information. Club and farm headings now use the English name catalog. See the [screen checks](docs/v0475-editor.md).

## 0.4.74 (local PPSSPP HD, 2026-12-14)

- Added English runner and rider names to the paddock, parade and finish table. The starting lineup and commentary use the same runner names. The winner panel shows the sire and dam in English.
- Replaced the wide gaps in live commentary with proportional letter spacing and word wrapping. Translated the camera and track captions and refreshed the paddock and finish labels.
- Switched the horse editor to English names and four-digit foaling years. Updated the stat labels, grades and chart lettering, and shortened Deep Close to Deep Cl. to keep it clear of Stride. See the [screen checks](docs/v0474-race-editor.md).

## 0.4.73 (local PPSSPP HD, 2026-12-14)

- Set foal ages in the project font and shortened Distance Fit labels so they clear the Temper column.
- Added English runner names to both halves of Win / Place Odds and to the vertical race paper alongside the sire, dam and race title. Adjusted reporter spacing and the venue heading.
- Redrew Place Bets and all five betting slips with sharper type and stronger contrast. Separated bet counts from the labels, removed a duplicate “yen” in the introduction and fixed the singular “1 bet”. See the [screen checks](docs/v0473-race-day.md).

## 0.4.72 (local PPSSPP HD, 2026-12-14)

- Redrew the jockey G1 Wins table, spaced the title and sharpened the Sire Lines legend. The four color keys now read Active, Retired, My Active and My Retired.
- Rebalanced the Horse and Leading submenus in Koei Sports so Next Starts, Owners and Jockeys use the same type as their neighbors.
- Switched the sire tables to Latin names. New Sires to Watch also has clearer numbers, yen fees and a wider Major Wins column. The news article now checks parent names against the English name catalog.
- Removed the Japanese counter from Foals Born and shortened Late Maturing to Very Late on the broodmare card. See the [screen checks](docs/v0472-racing-ui.md).

## 0.4.71 (local PPSSPP HD, 2026-12-14)

- Fixed the crash when opening Paper on race day. English reporter comments overflowed a 149-byte buffer sized for Japanese and corrupted the heap. The buffer now holds 1,024 bytes.
- Reporter comments now wrap at word boundaries across the full panel width, with spaces between sentences and Latin digits. Long comments use a slightly narrower type, and any remainder ends with an ellipsis. See the [crash analysis and checks](docs/v0471-paper-crash.md).

## 0.4.70 (local PPSSPP HD, 2026-12-14)

- Redrew all ten farm facility names and the upgrade panel. Costs and monthly upkeep use English yen amounts, build time uses weeks, and descriptions fit the three available lines.
- Separated the club report labels from the representative, balance and horse counts. Club funds now use the same currency format.
- Translated the breeding comparison, factor legend and Rating panel. Gave each parent's fee or value, age, coat and attributes room to fit. See the [May 1987 screen checks](docs/v0470-farm-panels.md).

## 0.4.69 (local PPSSPP HD, 2026-12-14)

- Active Siblings, broodmare Progeny and race tactics now read Latin horse names from the same records as Race Entry. Tactics uses the jockey surname directly. Existing saves keep their original names.
- Updated Overseas Cards pricing, dates, headings and row spacing. Reformatted sibling averages, stud fees, shares, sire rankings and progeny results.
- Separated coat colors from the shoulder prompt, left room for pedigree factors, and confined major wins to the area beside the distance chart.
- Redrew farm and stallion standings, removed Japanese rank suffixes, and separated Rapport from its value. See the [screen checks](docs/v0469-horse-cards.md).

## 0.4.68 (local PPSSPP HD, 2026-12-14)

- Mapped all 81 Versus keys to distinct letters, digits and symbols on the keyboard, input preview and horse card. The original two-byte codes and 48 positions stay unchanged.
- Centered each character in its own box, redrew the password heading and fixed six punctuation marks that the stock font displayed as @.
- Added Latin horse names and standard age digits to the Versus edit list. See the [key map and test notes](docs/v0468-versus-review.md).

## 0.4.67 (local PPSSPP HD, 2026-12-14)

- Matched the horse and jockey lookups in Race Entry to the race card. Translated the date, title and entry statuses, redrew the headings and buttons, and fixed jockey surnames in planned entries.
- Redrew Auto Advance, including the week picker, dates, event list and pause controls. Square now reads Switch Selection here and still reads Select Trait in the jockey editor.
- Switched starred foals to Latin names and separated birth years from dam names. Translated the owner and farm fields, formatted yen amounts and made room for the sire column.
- Applied the English sire-line list to the stallion table and fitted annual earnings inside the viewport. See [screenshots and verification](docs/v0467-entry-review.md).

## 0.4.66 (local PPSSPP HD, 2026-12-14)

- Stored the short Rotation presets separately. This restores the Turf label on race cards and protects other text that shares the end of a preset name.
- Shortened Set Weights to Set Wt on small cards so the fillies marker has room. Added [verification notes](docs/v0466-meet-review.md).

## 0.4.65 (local PPSSPP HD, 2026-12-14)

- Translated Entries, Results, the meeting picker, calendar regions and overseas headings. Switched the race card to Latin horse names, rider and trainer surnames, proportional dates, grades, distances and yen amounts.
- Redrew the month strip and column headings. Kept each stakes card's race, grade, weight rule and sex restriction within the card.
- Split merged Rotation names in existing English saves on display. Shortened presets for new careers and aligned the schedule list and details. Superseded by 0.4.66 after a missing Turf label was found in testing.

## 0.4.64 (local PPSSPP HD, 2026-12-14)

- Gave Major Wins two wider columns and added 129 compact race captions to the existing 16. Full race names remain in the race directory.
- Matched G1, G2, G3 and OP to the Results typeface and redrew finishing positions at double resolution. Aligned the horse header and attribute values.
- Updated the trainer and farm introduction cards with sharper labels and more room for the values. Added [layout checks and screenshots](docs/v0464-font-review.md).

## 0.4.63 (local PPSSPP HD, 2026-12-13)

- Translated the custom jockey commands, removed Reading from both custom menus and kept Auto Stats where available. The game now creates its sorting key from the name.
- Doubled surname and given name entry to six Latin characters each. Saved names reopen in the keyboard and display in given-name-first order. The save layout is unchanged.
- Aligned the three riding-style labels to the left of the rating controls, updated the HD command captions and changed the Square prompt to Select Trait.
- Added [editor checks](tools/check_generated_names.py) and [test notes](docs/v0463-text-review.md).

## 0.4.62 (local PPSSPP HD, 2026-12-13)

- Translated the remaining 385 Japanese messages in B59. All 408 entries and 58 script calls passed verification. The installed message scan found no Japanese text in any of the 17,998 rows.
- Added Latin display names for 2,173 owner records in both scenarios. Revised 160 jockey and trainer spellings, including single names that had been split and reversed. Switched to a sorted name table for faster lookups.
- Added Latin previews for partially edited Auto names and removed extra spaces between joined name parts. Preserved voice IDs and save fields. Added [name checks](tools/check_generated_names.py) and [review notes](docs/v0462-text-review.md).

## 0.4.61 (local PPSSPP HD, 2026-12-13)

- Added Latin horse and prefix entry, Latin voice choices and readable Auto names. Kept the game's name-part IDs for pronunciation and saves.
- Localized the seven corporate owners, representative and farm fields, active horses, regular jockeys, stable names and trainer dialogue lookups. Aligned ages, class badges, records, distances and yen amounts.
- Redrew the horse assessment, meet schedule and monthly accounts. Standardized the chart and attribute labels and separated the amounts from their headings.
- [Screen checks and limits](docs/v0461-text-review.md). The 385 remaining Japanese message rows in B59 are still open.

## 0.4.60 (local PPSSPP HD, 2026-12-13)

- Added 1,286 machine-assisted English horse biographies. All 1,474 historical entries now link to English text. Added ten cache pages and verified the logical row map and the new article contents.
- Centered 81 short trophy titles. Localized 457 sire-tree names across both starting scenarios and corrected the display field for marked sale horses.
- Redrew Display and Sound settings at 2×, aligned the race columns and reduced the smallest pedigree generation to seven pixels. Left space for the coat and class fields on horse cards.
- [Review and limits](docs/v0460-text-review.md). The remaining 385 Japanese message rows are in B59. Biographical details still need further editorial review.

## 0.4.59 (local PPSSPP HD, 2026-12-12)

- Translated 226 auction rows and revised five English rows. Kept all 257 auction script calls and checked 48 training-sale assessments.
- Widened the Horse Bios tab label. [Verified](docs/v0459-text-review.md) the auction dialogue, rebuilt message directories and exact patch reconstruction.

## 0.4.58 (local PPSSPP HD, 2026-12-12)

- Translated the remaining 162 jockey event rows and revised 18 earlier translations. Rebuilt both message directories and checked all 17,998 row locations.
- Aligned horse names and race titles in My Racehorses. Localized results, status, earnings, trainer, breeder and sale fields. Sharpened the tack preview labels.
- [Verified](docs/v0458-text-review.md) both list views at all 16 scroll positions, 34 newspaper pages and exact patch reconstruction. The scan now finds 1,897 Japanese-bearing script rows.

## 0.4.57 (local PPSSPP HD, 2026-12-12)

- Aligned the Auto Tack menu, titles and color captions. Revised four help entries to fit their box at a common size.
- Added checks for help overflow and font changes. [Verified](docs/v0457-text-review.md) five tack selections, six profile transitions, the silks preview and 34 newspaper pages.

## 0.4.56 (local PPSSPP HD, 2026-12-12)

- Kept the silks captions clear of all four color swatches, aligned seven menu buttons and used one type size for body and sleeve previews.
- [Verified](docs/v0456-text-review.md) 41 pattern selections in PPSSPP, the profile tabs and 34 newspaper pages. The separate tack editor still has overlapping captions.

## 0.4.55 (local PPSSPP HD, 2026-12-12)

- Translated the training partner and graph legend. Aligned the workout row, dates and grades and added 70 native profile cells.
- Added searchable panel captures. The [replay](docs/v0455-text-review.md) covers all profile tabs and identifies the silks menu and swatch collisions.

## 0.4.54 (local PPSSPP HD, 2026-12-12)

- Fixed the purchased horse's profile heading while keeping the original name ID and reserving space for its origin marker.
- Verified the name on all five profile tabs and replayed 34 newspaper pages. The [review](docs/v0454-text-review.md) records the remaining Japanese and compressed text in Graph.

## 0.4.53 (local PPSSPP HD, 2026-12-12)

- Fixed odd-length Latin names at confirmation. The Week 2 replay now keeps the original name IDs and uses the full spelling in dialogue.
- Verified both Results views, the trainer card, all 34 newspaper pages and the patch. The [review](docs/v0453-text-review.md) identifies a separate Japanese name path in the profile heading.

## 0.4.52 (local PPSSPP HD, 2026-12-12)

- Added 70 seasonal, racing and breeding labels. Fixed singular and plural purchase prompts, and unified result columns at 13/7/13.
- Verified eight prompt combinations, 16 run-style widths and 1,338 label references. The [confirmation trace](docs/v0452-text-review.md) shows why the horse name still lost its last letters after editing.

## 0.4.51 (local PPSSPP HD, 2026-12-12)

- Added 185 English race-day, scheduling and system labels. Unified weekend result rows and corrected the trainer panel and upcoming race entry.
- Verified 1,243 references and the decoded patch. The [review](docs/v0451-text-review.md) records the Week 3 replay, the name confirmation issue and the remaining candidate count.

## 0.4.50 (local PPSSPP HD, 2026-12-12)

- Matched the newspaper navigation frame to the rendered text. Aligned race card dates, unified table sizes and corrected grade and record units.
- Replayed 34 pages and verified the decoded patch. The [review](docs/v0450-text-review.md) documents the 184 corrected type warnings, all 39 aligned cards and the next two screens needing work.

## 0.4.49 (local PPSSPP HD, 2026-12-12)

- Restored the last letter of odd-length Latin names on the keyboard. Removed 71 duplicate yen suffixes and revised eight newspaper templates.
- Corrected standings names, rate headings, percentage symbols and race card dates. Checked 2,367 draws across 34 pages, 1,354 adjacent pairs and the decoded patch. The [review](docs/v0449-text-review.md) includes the remaining alignment issues.

## 0.4.48 (local PPSSPP HD, 2026-12-12)

- Fixed 20 alternate address loads, including the empty-record branch. Added English newspaper standings, payouts and record names. Checked 1,033 references and the decoded patch.
- The January week 2 replay reduced Japanese text draws from 252 to zero and compressed labels from 35 to three. The [screen review](docs/v0448-text-review.md) documents remaining visual issues.

## 0.4.47 (local PPSSPP HD, 2026-12-12)

- Translated 29 weekly racing labels and three autumn headings. Added English article wrapping, surname and digit display, and consistent font sizes for the Probables table. Included writable UI buffers in the linked section.
- Added an in-game news tab to the local search. Two runs of the January week 2 issue matched across 2,367 text draws. The [review](docs/v0447-text-review.md) identifies 252 Japanese draws and 35 compressed labels still to check. Validated 1,008 references and an exact xdelta round trip.

## 0.4.46 (local PPSSPP HD, 2026-12-12)

- Added 286 English labels, owner names and a newspaper masthead. Corrected fractional glyph positioning, weather columns and picture captions. Verified the owner and horse substitutions during the first career week.
- Checked 975 installed references, 1,824 authenticated install blocks and an exact xdelta round trip. The [career review](docs/v0446-text-review.md) records remaining news and keyboard issues.

## 0.4.45 (local PPSSPP HD, 2026-12-12)

- Found previously missed text with full-width spaces and trademark symbols. Added 88 English entries for save errors, travel, training, racing, payouts, betting and PS3 linking. Added exact grouping of referenced strings and four HR_LH name records to the local index.
- Aligned the four Series Mode headings to within one captured pixel of the first three rows and outlined the entry headings. Verified 62 track names, 468 series data draws, 559 string references, 1,826 authenticated cache blocks and an exact xdelta round trip. See the [review notes](docs/v0445-text-review.md).

## 0.4.44 (local PPSSPP HD, 2026-12-12)

- Added 149 news headings, labels and formats. Rebuilt 30 HD panel sprites, matched the Custom Race status line widths and widened the track and series race columns. Shortened three race names in lists.
- The [ISO check](tools/check_racing_ui.py) verified 448 references to 280 entries and measured 62 track and 32 series names. Muted PPSSPP confirmed all 62 track labels and 468 Series Mode data draws use the same font settings. The [captures](work/ui/v0444-text-review.json) show a small remaining heading offset and a low-contrast trainer heading. News layouts still need a career playthrough.
- Authenticated 1,826 changed cache blocks. The reconstructed ISO matched the build hash. No physical PSP test.

## 0.4.43 (local PPSSPP HD, 2026-12-12)

- Added English strings for Custom Race, Series Mode, replay and data management. Updated 16 Versus buttons and centered the five track headings. Matched the height of names, distances and Series Mode rows.
- Verified 131 strings at 138 references, unchanged password alphabets, 1,826 authenticated cache blocks and an exact xdelta reconstruction. Checked five track groups, all 32 series, exit prompts and the password keyboard in muted PPSSPP. The [review](docs/v0443-text-review.md) identifies remaining width changes.

## 0.4.42 (local PPSSPP HD, 2026-12-12)

- Translated 250 placements on 16 native pages covering five betting slips, Versus menus, tactics, race margins and the result boards. Matched 30 shared Versus labels across two palettes. Corrected Rulership in the biography index.
- Verified ISO page contents, the xdelta round trip and 1,827 authenticated cache blocks. Muted PPSSPP tests exposed additional Japanese and compressed text in the live Custom Race and Series Mode screens. See the [capture notes](work/ui/v0442-text-review.json).

## 0.4.41 (local PPSSPP HD, 2026-12-12)

- Counted 35,365 Japanese literal spans. Kept shorter matches outside parsed text in a separate local report with command hints and offsets.
- Added timelines for all 43 movies to the local review index. Linked the 207 known caption IDs to their draft or installed status and 775 OCR hits to their surrounding frames.
- Translated 67 labels across nine native pages for race entry, betting, results, scenarios, shares and status badges. Checked the shared font settings for 1,212 placements in 87 groups.
- Gave single race names the full line, balanced paired names by measured width and widened the positive and negative balance limits equally.
- Checked all ten biography tabs and one through four wins in muted PPSSPP. Verified the nine pages in the ISO, refreshed the search index and reproduced the ISO from the original disc image and xdelta. See the [review notes](docs/v0441-text-review.md).

## 0.4.40 (local PPSSPP HD, 2026-12-12)

- Alphabetized Horse Bios and linked all 1,474 display names to their original records and articles. Added horse and parent search to the offline index.
- Applied word wrapping to the 188 English articles, aligned the biography fields and converted the finance graph to yen.
- Verified the local patch, article pagination and both screens. The [review](docs/v0440-text-review.md) records two remaining width issues.

## 0.4.39 (local PPSSPP HD, 2026-12-12)

- Adjusted the widths of the farm earnings, horse, sire, dam and line columns. Long names keep their row height. Shortened common maiden and debut race labels on the Results tab.
- Added exact display-name matches for 44 breeding staff and 25 other personnel. Compared all populated staff and jockey names across both scenarios.
- Checked 25 farms and all 75 gift horses with prices and parent columns in PPSSPP. Verified both Results views, reran the Japanese inventory and compared the patched ISO with the local build. See the [review notes](docs/v0439-text-review.md) for limitations and hashes.

## 0.4.38 (local PPSSPP HD, 2026-12-12)

- Localized the gift list's starred horse names, prices and ages. Used proportional lettering for parents, sire lines and notable runners.
- Standardized the two race-history tables at a common row height. Added short jockey names, Roman dates and full distances with T or D for the surface.
- Added the native label size and baseline report to the local index. Checked referenced text starts after binary fields and found 92 additional executable candidates.
- Verified both history views for Sakura Gaisen. The reconstructed patch matched the ISO. A partially visible next column on the horse and farm lists still clipped some names.

## 0.4.37 (local PPSSPP HD, 2026-12-12)

- Centered ten cropped horse results headings in their actual draw widths and generated the sprite size filter from the HD layouts.
- Added 37 single-field jockey and trainer spellings. Corrected farm list earnings, owner and farm runner names, weekly race times and clearance around the origin mark.
- Added code and data pointer hints for Japanese text in the local search index. Verified the local patch by decoding it and comparing SHA-256 hashes.

## 0.4.36 (local PPSSPP HD, 2026-12-12)

- Applied shared HD type sizes to list headings, detail cards and status badges. Added English course headings, jockey names and horse names on the weekly results board.
- Added 224 breeder names, Latin horse titles, English earnings, week and race status fields to the horse card. Verified the first gift horse in PPSSPP.
- Expanded the local Japanese index to include 18 roster files and their kana readings. The local patch decoded to the same SHA-256 as the tested image.

## 0.4.35 (local PPSSPP HD, 2026-12-12)

- Removed forced horizontal expansion of single-letter sex markers on the Legends list.
- Adjusted the farm summary so the leading horse and race share one row above the list. Reused the farm name catalog, changed the earnings and count displays, and added HD farm captions.
- Added a searchable offline index for installed dialogue and candidate text in the executable, data tables, artwork and sampled movies. Reports stay in the ignored source directory.

## 0.4.34 (local PPSSPP HD, 2026-12-12)

- Added 139 horse and parent names for the 54 Legends entries, corrected the progress percentage and separated the status and birth year. Added English heading artwork and 11 alphabetical dictionary tabs.
- Added 47 native labels for pedigrees, race menus, setup, versus mode, odds and install settings. Inset the long Options label and moved the edit import prompt's line break.
- Localized new save descriptions. Existing save metadata stays as written by the earlier build.

## 0.4.33 (local PPSSPP HD, 2026-12-12)

- Grouped native labels by role for shared type sizes and baselines. Centered HD labels by their visible ink and retained text height when fitting long roster names into narrow columns.
- Rebuilt indexed atlases and their authenticated install cache from the stock ISO alongside the HD executable. Extended office menu coverage and translated Legends status strings.
- Detected the tab-delimited farewell in B62.112 and corrected punctuation in B59.164 and B59.212. Added direct ISO text scanning and export of additional texture formats and palettes.

## Unreleased

- Added the setup and handoff for a fresh clone, the v0.4.32 PPSSPP delta, and the v0.4.24 HD development base delta. The HD name builder now reads the English personnel catalog and recovers original name keys from the local stock ISO.

- Added an offline HTML specimen of the bundled Console Sans font for dialogue-spacing review. Chrome and Edge display the natural lowercase kj overhang.

- Drafted 28 captions in the Silence Suzuka, Taiki Shuttle, and T.M. Opera O event films.
- Drafted 36 captions in three more historical event videos.
- Drafted 80 captions from the first nine historical event videos and marked their source rectangles.
- Matched 673 executable horse-name strings to unique Latin spellings in the stock horse-name table.
- Extended the reviewed setup and event draft through the B64.000 archive marker. Added the first 273 race-response drafts through B12.319. B61.186 has a separate draft for text that continues into B61.187. The extractor recovers text after the original 1B 56 control.
- Added the Hotaka and Tezuka families, Yuri Aizawa, Shoji Nakata, Aya Amagi, Mika Kirishima, Ena Yuki, and Shuzaburo Isaka to the terminology glossary.
- Prepared the English horse-name catalog from all 15,846 stock Latin spellings. Drafted ten personnel names across both table copies and two startup screen translations.
- Mapped 38 sampled ending-credit positions and drafted their 22 distinct role labels, names, and company names.
- Identified and translated Mihono Bourbon's briefly visible opening epithet.
- Drafted another 157 script rows after 0.2.5. The reviewed catalogs extend through B05.264 and B16.333. The combined archive compiles 4,072 rows across 74 cache pages, including new overflow for B05 and B16.

## 0.4.32 · PPSSPP HD preview · 2026-12-11

- Localized the nine Records menu buttons, trophy rooms, stakes table and sort menu, course records, owner timeline, sire line picker and chart, and Nicks view. The labels use embedded 2× Segoe UI.
- Gave the stakes table separate columns for eligibility, full distances in metres, and course names. Localized Jpn grades, percentages, and trophy win counts.
- Mapped 158 stock course-record horse names across both scenario tables. Localized the eleven venue tabs and the turf, dirt, and outer-course labels. Timings use a minutes-and-seconds format.
- Added a space between the owner's names in the timeline heading, used ISO-style dates, and tightened the spacing of the Nicks stars so branch names have room.
- Verified the seven screens from a 1984 save in muted PPSSPP 1.17.1 with texture replacement disabled. Verified that the xdelta reconstructs the ISO byte for byte. The build uses the expanded-memory PSP profile. Physical PSP validation is pending.

## 0.4.31 · PPSSPP HD preview · 2026-12-11

- Set the horse-card tabs in shared 16 px Segoe UI and the eight ability-chart labels in shared 18 px Segoe UI at 2× resolution. The two longer pedigree line tabs share a 12 px size.
- Verified that all 17 label rasters fit their sprite cells. Compared the before and after horse card in muted PPSSPP 1.17.1 with texture replacement disabled. The xdelta reconstructs the ISO byte for byte.

## 0.4.30 · PPSSPP HD preview · 2026-12-11

- Localized the 12 office commands in embedded 2× Segoe UI. Preserved their icons and highlight states.
- Translated both Koei Sports launch announcements.
- Gave the racehorse card proportional titles, age and sex labels, and debut status. Localized the race record, tabs, and Auto Ride and Watch badges. The Training label now fits beside its gauge.
- Corrected the shared script-number formatter address and removed the age label's dependency on that formatter.
- Replayed the 1984 opening through Grove Jr.'s horse card, the office menu, and the first Koei Sports announcement in muted PPSSPP 1.17.1 with texture replacement disabled. Verified the xdelta byte for byte against the rebuilt ISO.

## 0.4.29 · PPSSPP HD preview · 2026-12-11

- Renamed the Latin keyboard option to Alphabet. Month abbreviations and day numbers in the birthday picker use a common Segoe UI size and baseline.
- Localized the opening foal sale's farm and bloodline names and redrew its column headers and pedigree factor legends at 2× resolution.
- Localized the live auction board, bidding controls, auctioneer dialogue, and sampled rival bidders. Foal-year suffixes, sex labels, and bidder names use proportional Segoe UI. Prices and funds use compact yen amounts.
- Translated the Big Foot Farm introduction, including Kazuaki Fujiyama and Meiner Louvre. Moved the representative horse name clear of the Horses Bred label.
- Played from owner registration through Grove Jr.'s auction and the Big Foot Farm visit in PPSSPP 1.17.1. Checked both scrolled auction columns and the corrected Inbreeding % header. The replay drew Shigeo Okazaki. Hirotoshi Usui's alternate reply was checked in the script.
- Verified that the xdelta reconstructs the ISO byte for byte from the original Japanese v1.02 ISO.

## 0.4.28 · PPSSPP HD preview · 2026-12-11

- Moved the jockey tactics and skill panel into the former phonetic row's space. All 16 skill tiles now fit above the roster bar, including Regional, International Experience, Dirt, and Pace.
- Verified the roster, its scrolled skill columns, and jockey details in muted PPSSPP 1.17.1 with texture replacement disabled. The xdelta reconstructs the ISO byte for byte from the original Japanese v1.02 ISO.

## 0.4.27 · PPSSPP HD preview · 2026-12-11

- Restored six-letter Latin surname and given-name entry in the Segoe UI build. Owner setup accepts a custom nickname of up to 12 Latin or 8 Japanese characters. New registrations can leave the phonetic field blank.
- Localized the Bellona Sport auction card, pedigree views, and bidding confirmation. The card shows the foal year in Latin digits, compact yen amounts, and Taihei Stud Farm. The auction list and pedigree use proportional Segoe UI with clearer 2× labels.
- Tested `MILLER`, `OLIVER`, and `MORNINGLIGHT`, then opened Bellona Sport's auction card, all three pedigree views, and the bid confirmation in muted PPSSPP 1.17.1 with texture replacement disabled. The xdelta reconstructs the ISO byte for byte from the original Japanese v1.02 ISO.

## 0.4.26 · PPSSPP HD preview · 2026-12-10

- Rendered Latin dialogue glyphs at their natural Segoe UI proportions with eight horizontal pixel phases. The tiles preserve glyph bearings, including the lowercase j overhang.
- Compared all 2,704 uppercase and lowercase letter pairs to the direct font metrics. At 960 × 544, 15 of 16 measured PPSSPP letter gaps match the simulation exactly and the remaining gap differs by one pixel.
- Verified the full carryover passage and the comparison text in muted PPSSPP 1.17.1 with texture replacement disabled. The xdelta reconstructed the ISO byte for byte.

## 0.4.25 · PPSSPP HD preview · 2026-12-10

- Restored natural Segoe UI proportions in jockey names, sex, and affiliation. Removed the displayed phonetic row from the roster and details.
- Redrew the green jockey labels at a consistent size and the enabled and disabled skill badges in native 2× Segoe UI.
- Extended English dialogue across the textbox and used fractional Segoe UI advances for line layout. The story-carryover passage fits on three lines with 34 pixels between baselines at 2×.
- Circle reveals a typing page. After release, a separate Circle press advances it. Triangle remains a reveal shortcut.
- Verified the jockey roster and details, the story-carryover passage, and Circle reveal and advance in muted PPSSPP 1.17.1 with texture replacement disabled. The xdelta reconstructed the ISO byte for byte.

## 0.4.24 · PPSSPP HD preview · 2026-12-10

- Switched dialogue and localized menu artwork to Segoe UI Regular. The Roman glyphs use Segoe UI's proportional advances and native 2× rendering in PPSSPP.
- Verified the title menu, welcome dialogue, Triangle reveal, and stallion screens in PPSSPP 1.17.1 with texture replacement disabled. The xdelta reconstructed the ISO byte for byte.

## 0.4.23 · PPSSPP HD preview · 2026-12-10

- Press Triangle while dialogue is appearing to reveal the rest of the current page. Press Circle to continue when ready.
- Switched dialogue and localized menu artwork to Bizin Gothic v0.0.4. The game draws the narrower outlines at their natural aspect ratio with variable-width Roman spacing and native 2× rasterization in PPSSPP.
- Localized the stallion list and the Stats, Progeny, Record, and Pedigree tabs. The display uses the game's Latin horse names, English stud and sire-line names, and compact yen amounts.
- Rebalanced the sire and race-name fields. Long names and traits fit using proportionally scaled text.
- Checked the title, welcome dialogue, Triangle reveal, stallion list, and all four stallion detail tabs in PPSSPP 1.17.1 with texture replacement disabled. The xdelta rebuilt the ISO byte for byte.

## 0.4.22 · PPSSPP HD preview · 2026-12-08

- Cleared the stale upper half of the script cursor when loading a row. The opening auction could otherwise read text outside its message page and overwrite the dialogue renderer's stack.
- Improved the contrast of the alphabet-picker labels with native 2× Console Sans. Localized the birthday calendar and sex choices, and separated the fields in the registration form's date.
- Reduced the form-of-address menu to surname, given name, and Other. New registrations use the selected name without a Japanese honorific.
- Localized the gameplay date, week, and balance display. Added Ranko Soma's English display name and used the translated secretary surname in the auction introduction.
- Replayed the 1982 auction with Aya and Satsuki in PPSSPP 1.17.1. Verified the final surname lookup for all five secretaries in the emulator. The xdelta reconstructed the ISO byte for byte.

## 0.4.21 · PPSSPP HD preview · 2026-12-07

- Widened the Name column in jockey and trainer lists. Long names use a smaller, proportionally scaled Console Sans size when needed to clear the affiliation column.
- Separated the sex and affiliation labels in jockey and trainer headers, including the two-base jockey affiliation.

## 0.4.20 · PPSSPP HD preview · 2026-12-07

- Rendered the Normal Type and Large Farm Type cards with native 2× Console Sans in the owner-type selector. Both descriptions fit on four lines at the same body size and preserve the font's natural proportions.
- Kept the existing card dimensions, selection frames, and English descriptions. The two scenario atlases share the owner-type page.
- Verified both selection states in PPSSPP with texture replacement disabled. The xdelta reproduced the test ISO byte for byte.

## 0.4.19 · PPSSPP HD preview · 2026-12-07

- Rendered the shared Yes and No prompt labels in 2× Console Sans with the original screen placement and controller icons.
- Applied sentence-aware English wrapping to the shared dialogue renderer, including text with substituted names and values. Short sentences move together when they fit on a fresh line. Longer sentences wrap at word boundaries, and authored line and page breaks retain their layout.
- Reworded the two Edit mode setup messages so they use complete sentences on separate lines.
- Verified the confirmation prompt in PPSSPP, including the new labels and both complete dialogue lines. A shared-renderer preview checked sentence and word breaks through a four-line scroll. The xdelta rebuilt the final ISO byte for byte.

## 0.4.18 · PPSSPP HD preview · 2026-12-07

- New owner registration skips the pronunciation prompt and leaves the Phonetic row blank. The review screen still supports editing the reading as an optional field, and the saved owner record layout is unchanged.
- Submitted the owner form in PPSSPP with two six-letter names and an empty reading. The xdelta reconstructed the ISO byte for byte.

## 0.4.17 · PPSSPP HD preview · 2026-12-07

- Expanded the surname and given-name fields in owner registration to six Latin letters each. Both fields use the existing Console Sans variable-width font for Latin text.
- Kept the seven-byte save fields. The registration keyboard counts one byte for a Latin letter and two for a Japanese character, allowing up to three Japanese characters in each field.
- Updated the registration prompts and confirmations to reflect the new limits. The separate Katakana reading still has twelve slots.
- Verified both six-letter names in muted PPSSPP with texture replacement disabled. Each field rejected a seventh letter, and the registration form displayed the two confirmed names with proportional spacing. The xdelta reconstructed the final ISO byte for byte.

## 0.4.16 · PPSSPP HD preview · 2026-12-07

- Localized the five secretary names in dialogue and portrait labels, including dynamic name insertions. Reflowed the contract, secretary confirmation, difficulty, and Edit-data setup prompts.
- Translated the name-entry labels and registration headings, and reduced the width of the printed Name label to clear the entry area. Four-choice name entry highlights Latin / Symbols first. The pronunciation field retains its Katakana keyboard and explains its 12-character limit.
- Added 822 stock jockey display names based on the roster's stored readings and covered all five copies of the shared “By %s” sort format. Jockey readings still use the stock field. Review of the full roster and its rendering paths is pending.
- Kept the 2× game-side Console Sans path for dialogue, title and Options labels, and secretary profiles. The preview uses PPSSPP's PSP-2000 memory mode. Physical PSP use is unverified.
- Verified the secretary confirmation and contract prompts, Latin and Katakana keyboard selection, and the registration label clearance in PPSSPP. The final ISO reached the title menu with texture replacement disabled, and the xdelta rebuilt it byte for byte from the original Japanese ISO.

## 0.4.15 · PPSSPP HD preview · 2026-12-07

- Extended the game-side HD font preview to the main and Options menu labels and all ten 1984 and 2014 secretary cards. The menu sprites keep their existing screen coordinates. Profile text keeps the same line breaks and is drawn across two textures inside the original card rectangle.
- Retained the 32 × 32 dialogue glyphs and the PSP-2000 memory request. PPSSPP texture replacement was disabled by the absence of a game texture pack in both test profiles.
- Verified the main menu, Options, and 2014 secretary selection in muted PPSSPP. Verified the experimental xdelta against the original ISO.

## 0.4.14 · PPSSPP HD experiment · 2026-12-07

- Added a game-side 32 × 32 Console Sans glyph path for the Roman bitmap font. The existing quad dimensions and per-character advances drive the draw.
- Compared four identical dialogue lines in PPSSPP at 960 × 544. Every line ends at the same measured position and the visible ink bounds differ by at most one framebuffer pixel.
- The separate experimental patch requests Slim memory. The 32 MB boot ran out of memory during thread creation.

## 0.4.13 · 2026-12-07

- Reflowed the ten English secretary profile cards for the 1984 and 2014 scenarios. Details use the left side of the card and biographies start below the portrait at the original text boundary. The English copy retains its existing wording.
- Opened the 2014 secretary selector in PPSSPP and checked the four available cards at gameplay scale. Captured Satsuki Yasuda with the portrait fully visible.
- Verified both updated texture archives within their original extents and rebuilt the authenticated install cache. Verified that the xdelta reconstructs the complete ISO.

## 0.4.12 · 2026-12-07

- Set four-line dialogue to a uniform 17 native pixels between baselines. A repeated-glyph PPSSPP capture measured 34 pixels between every line at 960 × 544, with the same first-line position.
- Compared the 2014 secretary profile with the original ISO. The original portrait sits on the card, the details stay to its left, and the biography starts below it. The overlap with English text is a profile layout issue.

## 0.4.11 · 2026-12-07

- Reflowed 1,106 translated dialogue rows at word boundaries and hand-wrapped the two scenario prompts. The automatic pass verified another 924 rows and deferred 11,662 rows with unresolved controls, format arguments, or page-fit limits.
- Displayed Satsuki Yasuda in the welcome dialogue and on the nameplate without writing into the fixed stock name buffer. The full name extends past the plate artwork. Eriko Kisaragi's alternate welcome still needs name localization.

## 0.4.10 · 2026-12-07

- Adjusted the dialogue pen for each neighboring uppercase or lowercase letter pair using the measured Console Sans glyph edges. The font artwork and the original textbox width and slot checks are retained.
- Captured all 2,704 ordered pairs in the New Game textbox in both 0.4.9 and 0.4.10. At 960 × 544, the average absolute gap error fell from 0.98 to 0.52 pixels and the largest fell from 4.35 to 1.22. The gap in hu measured 3.38 pixels against a 3.50-pixel reference.
- Rechecked el, ui, ur, and ou in the normal welcome dialogue. All four gaps match their v0.4.9 measurements. Full 34-character lines of W and i and a mixed punctuation page displayed in the textbox.
- Verified all 1,142 executable UI translations, the relocated dialogue call, the original ISO extents, and byte-for-byte reconstruction from the stock ISO and xdelta.

## 0.4.9 · 2026-12-07

- Adjusted the position of lowercase e, l, u, i, and r inside their Console Sans tiles. In the welcome dialogue, el, ui, and ur have more room and ou has less. Character advances and line breaks match 0.4.8.
- Measured all four pairs within half a framebuffer pixel of the direct font reference on the 960 × 544 PPSSPP welcome screen. Verified the two font copies and reconstructed the full ISO from the stock disc and xdelta.

## 0.4.8 · 2026-12-07

- Matched the Roman dialogue bitmaps to a direct Console Sans rendering of the welcome screen. Each tile now compensates for its own drawing width and preserves the font’s bearings. The reference uses one weight of 525 throughout.
- Captured the first dialogue through New Game in muted PPSSPP. At 960 × 544, the three lines end 5, 5, and 4 pixels earlier than the reference, respectively. The capital W and F match the reference height and differ in ink width by one pixel.
- Verified both font copies, the proportional width table, and the rebuilt install cache marker. The script archive matches 0.4.7 and the xdelta reconstructs the complete ISO.

## 0.4.7 · 2026-12-07

- Translated the story-load confirmation, its shared Yes and No artwork, and both Game Bonuses menu entries.
- Shortened the Edit entry message to “Checking for edit data...” so it fits on a single textbox line.
- Widened the Roman dialogue glyphs, strengthened the thin stems in `r`, `i`, `t`, and `f`, and retuned proportional spacing. Verified the two bitmap font copies, archive extents, and byte-for-byte xdelta reconstruction.
- Verified the story-load confirmation, the bonuses menu, and the single-line edit-data message through their normal PPSSPP menu paths. In a matching 960 × 544 textbox sample, the measured dark stems of `r`, `i`, `t`, and `f` gained one or two framebuffer pixels.

## 0.4.5 · 2026-12-04

- Adjusted the Console Sans textbox glyph proportions and proportional advances using the direct font comparison. Captured the same two-line test in PPSSPP. Its rendered width changed from 276 to 228 pixels on the first line and from 260 to 218 on the second, at 960 × 544.
- Verified both font copies, the proportional advance table, and byte-for-byte xdelta reconstruction.

## 0.4.4 · 2026-12-04

- Localized 58 B09 rows through B09.095, covering jockey introductions, riding strengths, career milestones, and New Year visits.
- Verified all original B09 calls, the two milestone tables, one-page B09 storage, the B09.066 PPSSPP scene preview, and byte-for-byte xdelta reconstruction.

## 0.4.3 · 2026-12-04

- Finished B08 with 63 rows covering horse features, race reports, imports, purchase warnings, and name suggestions.
- Verified one-page B08 storage, the original script calls and format substitutions, and byte-for-byte xdelta reconstruction. A wrapped B08 dialogue sample rendered in the PPSSPP scene preview.

## 0.4.2 · 2026-12-04

- Strengthened the textbox strokes of Console Sans `I`, `i`, `j`, and `l` at the game's bitmap resolution. In a matched 960 × 544 PPSSPP capture, the measured dark stems of `I`, `i`, and `l` grew from two to three pixels.
- Finished B01's sale, scheduling, turnout, and travel prompts, and localized four silent reactions in B61 and B62. Verified the stock script calls, both font copies, and byte-for-byte xdelta reconstruction.

## 0.4.1 · 2026-12-04

- Finished B45 with 56 farm-event rows and added the first 14 B46 horse biographies, including Symboli Rudolf, Suzu Parade, and Bizen Nishiki.
- Verified the original script controls, both B45 cache pages, the B45.332 PPSSPP scene preview, and byte-for-byte xdelta reconstruction.

## 0.4.0 · 2026-12-04

- Localized 81 B45 rows, including both pending rivalry results and farm scenes through B45.317. The rivalry results now display a placement label between the existing horse-name and rank fields.
- Verified the original result branches and cache-page remapping for B45.349–373. The xdelta reconstructed the ISO byte for byte.

## 0.3.99 · 2026-12-04

- Localized 77 B45 rows through B45.237, including the Gold Charm sale, rivalry rules and retirement reports, the celebration, the Charm Pack, and Yoshiko Ohara's introduction.
- Moved B45.373 into an overflow cache page and verified its original row ID and data. Verified the 77 translations, the PPSSPP autosave notice and B45.229 scene preview, and byte-for-byte xdelta reconstruction.

## 0.3.98 · 2026-12-04

- Localized 80 B45 rows through B45.157, including race rematches, form reports, the breeding tutorial, and charm trades.
- Verified the original B45 calls, both adjusted Console Sans font copies, the proportional advances, and byte-for-byte xdelta reconstruction.

## 0.3.97 · 2026-12-04

- Corrected the compressed appearance of Console Sans in gameplay by widening the Latin glyphs, reducing their height around the stock baseline, and updating proportional advances.
- Verified the boot notice and normal New Game dialogue in PPSSPP. Compared the font on the same boot screen at 960 × 544. The first T changed from 10 × 20 pixels to 12 × 18 pixels.
- Localized 67 B45 rows through B45.077, including manager succession, yearlings, visitors, and recovery updates. The xdelta reconstructed the ISO byte for byte.

## 0.3.96 · 2026-12-04

- Finished B44 with 81 rows covering the Hawaii meals and spa, the Acapulco scenes, and the holiday departures.
- Verified the original calls and all 25 relocated row IDs. B44.315 rendered in the PPSSPP scene preview. The xdelta reconstructed the ISO byte for byte.

## 0.3.95 · 2026-12-04

- Replaced 79 live Roman and symbol glyphs with PuzzylPiece's Console Sans v0.3, adjusted the proportional advances, and rebuilt the translated menu and texture labels in the same face.
- Verified both bitmap font copies, all 44 rebuilt texture members, the original archive extents, and the byte-for-byte xdelta reconstruction. Confirmed the main menu, autosave notice, and regular New Game dialogue in PPSSPP. Script coverage is unchanged from 0.3.94.

## 0.3.94 · 2026-12-04

- Localized 78 B44 rows through B44.239, covering the European farm reception and the overseas holiday invitations and Guam outing.
- Verified all original B44 calls, the destination and guest branches, and the byte-for-byte xdelta reconstruction. B44.230 rendered in the PPSSPP scene preview.
- Traced the Japanese guide display name to personnel record 2924 and recorded the existing buffer layout.

## 0.3.93 · 2026-12-04

- Finished B60's 36 remaining Japanese script rows. Localized district farm reports, owner setup prompts, and three G1 Jockey edition names.
- Localized 76 B44 rows through B44.159, covering overseas races, jockey workouts, and farm-opening receptions.
- Verified the installed English, branch calls, format arguments, and the byte-for-byte xdelta reconstruction. B44.142 rendered in the PPSSPP scene preview.

## 0.3.92 · 2026-12-04

- Localized 32 B60 rows through B60.035, including the club race-entry tutorial, member feedback, and startup autosave notice.
- Traced the autosave notice to B60.035 and confirmed that all five English lines and both trademark symbols render on a fresh PPSSPP boot. Confirm advances to the title screen. Offline checks verified the original script calls and a byte-for-byte xdelta reconstruction.

## 0.3.91 · 2026-12-04

- Localized 79 B44 rows through B44.079, covering trainers requesting horses, improvement reports, and the first overseas racing milestones.
- Verified the Maiden and Stakes Class rules, separate U.S. and Europe branches, original calls and live name fields. B44.040 rendered in the PPSSPP scene preview. The xdelta reconstructed the ISO byte for byte.

## 0.3.90 · 2026-12-04

- Finished B43 with 27 English rows through B43.314. They cover Takeo Mibu's farm visits, pedigree appraisals, and Classic win celebration.
- Verified all 16 row IDs in the B43 overflow page, the original script calls, and the live horse and race fields. The xdelta reconstructed the ISO byte for byte. B43.304 rendered in the PPSSPP scene preview.

## 0.3.89 · 2026-12-04

- Localized 43 B43 rows through B43.287, covering Kayano's foal appraisal, her three funding requests, and the exhibition results.
- Verified the original branches, the 100 million, 200 million and 400 million yen amounts, and the new B43 cache page. The xdelta reconstructed the ISO byte for byte. B43.272 rendered in the PPSSPP scene preview.

## 0.3.88 · 2026-12-04

- Localized 62 B43 rows through B43.244, covering overseas progeny wins, new bloodlines, Saeki's extra nomination, Hotaka's farm studies, and Kayano's first photography visit.
- Verified the installed rows, original calls, bloodline format arguments, and all five farm skill outcomes. The xdelta reconstructed the ISO byte for byte. B43.244 rendered in the PPSSPP scene preview. Recorded the Japanese autosave notice and guide name in the boot and New Game captures.

## 0.3.87 · 2026-12-04

- Localized 56 B43 rows through B43.180, covering the stallion import inquiry, the nurse mare, the race memorial, and Ena's white-foal offer.
- Verified the installed text, name substitutions, price multipliers, silver-item field and original calls. The xdelta reconstructed the ISO byte for byte. The scene preview accepted B43.152 in a dry run. In-game layout, timing, and branch behavior still need testing.

## 0.3.86 · 2026-12-04

- Localized 46 B43 rows through B43.118, covering the autumn race sweep, overseas stallion purchases and one-year leases, and the lease return reports.
- Verified the installed text, sale and lease fee fields, U.S. and Europe branches, stock script calls, and byte-for-byte reconstruction from the xdelta. A manually wrapped B43.094 sample passed the scene preview dry run. In-game layout, timing, and substitutions still need testing.

## 0.3.85 · 2026-12-04

- Localized 54 B43 rows through B43.054, covering the secretary handover and outfit choices, race-series results and bonuses, and repayment of Soma's loan.
- Verified the installed text, secretary gift argument, race and loan amounts, original calls, and byte-for-byte reconstruction from the xdelta. An outfit prompt text sample passed the scene preview dry run. In-game layout, timing, and branch behavior still need testing.

## 0.3.84 · 2026-12-04

- Localized B42's final 37 text-bearing rows through B42.210, covering the Hokkaido farm purchase, naming and handover, broodmares, and payment reminders. All 206 text-bearing B42 rows are now in English.
- Verified the installed text, cash and installment figures, original dispatch calls, and byte-for-byte ISO reconstruction from the xdelta. A manually wrapped purchase prompt passed the scene preview dry run. In-game layout, name entry, and branch behavior still need testing.

## 0.3.83 · 2026-12-04

- Localized 48 B42 rows through B42.170, covering the sibling matchup, a jockey's visit abroad, and the proposal to build a breeding farm.
- Verified the installed dialogue, sibling and region calls, the Farm command in all five secretary branches, and byte-for-byte ISO reconstruction from the xdelta. The scene preview accepted B42.126 in a dry run. In-game layout, timing, and branch behavior still need testing.

## 0.3.82 · 2026-12-04

- Localized all 54 B42 rows from B42.067 through B42.120. The scenes include the Ten Point and Tosho Boy debate, the Oaks and Derby foal branches, and farm manager candidates.
- Verified the installed dialogue, the name and facility fields, and byte-for-byte ISO reconstruction from the xdelta. The scene preview accepted B42.078 in a dry run. In-game layout, timing, and branch behavior still need testing.

## 0.3.81 · 2026-12-04

- Localized 66 more B42 rows through B42.066, covering three ownership handovers, the Otori contest branches, and Yukino's marriage announcement.
- Verified the installed dialogue, original calls, live names and gift field, and byte-for-byte ISO reconstruction from the xdelta. The scene preview accepted B42.010 in a dry run. In-game layout, timing, and branch behavior still need testing.

## 0.3.80 · 2026-12-04

- Localized B41's final 67 text-bearing rows through B41.415, covering the hot-spring trip, the full race sweep, and farm upgrade and comparison notices. All 308 text-bearing B41 rows are now in English.
- Verified the installed translations, farm dispatch and suffix calls, original format arguments, and byte-for-byte ISO reconstruction from the xdelta. The scene preview accepted a manually wrapped B41.402 text sample in a dry run. Full scene layout, timing, and runtime substitutions still need in-game testing.

## 0.3.79 · 2026-12-04

- Localized all 49 text-bearing rows in the Outstanding Breeder Award celebration through B41.346, including the Hokkaido breeding-farm feature, the guest speeches, and the conditional Outstanding Owner Award goal.
- Verified the installed translations, the original name fields and calls, and byte-for-byte reconstruction from the xdelta. The scene preview accepted B41.339 in a dry run. In-game layout, timing, and branch behavior still need testing.

## 0.3.78 · 2026-12-04

- Localized all 50 text-bearing rows in the Outstanding Owner Award celebration through B41.296, including the rival's remarks, the guest speeches, and the conditional Outstanding Breeder Award goal.
- Verified the installed translations, runtime substitutions, original script calls, and byte-for-byte ISO reconstruction from the xdelta. The scene preview accepted B41.286 in a dry run. In-game layout, timing, and branch behavior still need testing.

## 0.3.77 · 2026-12-04

- Localized all 50 text-bearing rows in the domestic G1 celebration through B41.243. It includes the last race reactions, congratulations from the guests, and the branch that sets the overseas G1 sweep as the next goal.
- Verified the installed translations, runtime name fields, original script calls, and byte-for-byte ISO reconstruction from the xdelta. The scene preview accepted B41.225 in a dry run. In-game layout, timing, and branch behavior still need testing.

## 0.3.76 · 2026-12-04

- Localized all 50 text-bearing rows in the overseas G1 celebration through B41.190. The scene includes guest speeches, interviews, and the branch for a player who completes the overseas sweep before the domestic sweep.
- Verified the installed translations, the stock player-name fields and script calls, and byte-for-byte reconstruction from the xdelta. The scene preview accepted B41.180 in a dry run. In-game layout, timing, and branch behavior still need testing.

## 0.3.75 · 2026-12-04

- Localized the 42 text-bearing B41 rows through B41.137. The twentieth anniversary scene includes reactions to the player's ranking, a first-win memory, returning guests, and goals for the next season.
- Verified the installed English, live player and farm references, the first-win format argument, and byte-for-byte ISO reconstruction. B41 fits on one cache page. The scene preview accepted a manually wrapped sample of B41.118 in a dry run. The complete scene still needs in-game testing.

## 0.3.74 · 2026-12-04

- Localized the last 38 B40 rows, covering club-horse debut reactions, first wins, retirement, and the first Kospo interview. All 275 text-bearing B40 rows are now in English.
- Verified the installed script, 23 relocated row IDs, nine calls to those rows, and byte-for-byte recovery from the xdelta. The scene preview accepted B40.267 and B40.272 in dry runs. Live cache switching, layout, and timing still need testing.

## 0.3.73 · 2026-12-04

- Localized 79 B40 rows through B40.239, including overseas race invitations, jockey standings, stallion retirement, and buying a share in a club horse.
- Split B40 at B40.268. Verified the installed text, all 10 relocated row IDs and two calls to them, the jockey and debut result fields, and byte-for-byte reconstruction from the xdelta. The scene preview accepted B40.166 in a dry run. Live cache switching, layout, and timing still need testing.

## 0.3.72 · 2026-12-04

- Localized 78 B40 rows through B40.159, covering share-sales reports, the apprentice jockey's training and debut, overseas G1 milestones, and the farm's hot spring.
- Verified the installed English, apprentice name and award callbacks, horse nickname and milestone substitutions, and byte-for-byte reconstruction from the xdelta. B40 remains on one cache page. The scene preview accepted B40.113 in a dry run. Live layout and timing still need testing.

## 0.3.71 · 2026-12-04

- Localized 80 B40 rows through B40.079, covering the club leadership handover, loans, membership offerings, race debuts, and first wins.
- Verified the new English, gift format arguments, loan, debut, and race fields, original B40 calls, and byte-for-byte reconstruction from the xdelta. B40 fits one cache page. In-game layout and timing still need testing.

## 0.3.70 · 2026-12-04

- Localized the final 82 untranslated B39 rows, including Buena Vista, Rose Kingdom, Love Michan, Dream Journey, and the final race reactions. All 356 text-bearing rows in B39 are now in English.
- Verified the installed text, both age variants, the race-name substitutions and four ending callbacks, and byte-for-byte reconstruction from the xdelta. B39 fits one cache page. The scene preview accepted B39.488 in a dry run. Live layout and timing still need testing.

## 0.3.69 · 2026-12-04

- Localized 49 B39 rows through B39.400, including Sleepless Night's naming story, the Kurihide pedigree discussion, and the narration leading into Buena Vista's profile.
- Verified the installed English, live horse-name and weight fields, original B39 calls, and byte-for-byte reconstruction from the xdelta. B39 remains on one cache page. The scene preview accepted B39.358 in a dry run. Live layout and timing still need testing.

## 0.3.68 · 2026-12-04

- Localized 57 B39 rows through B39.320, including the Classic-season filly preview and profiles for Tall Poppy, Goshawk Ken, and Matsurida Gogh.
- Verified the installed English, all eight Classic-season variants and their shared callbacks, and byte-for-byte reconstruction from the xdelta. B39 remains on one cache page. The scene preview accepted B39.267 in a dry run. Live layout and timing still need testing.

## 0.3.67 · 2026-12-04

- Localized 57 B39 rows through B39.239, including Reika's profiles, Isaka's misheard-name joke, pedigree commentary, and both versions of the love-poem scene.
- Verified the installed English, original B39 calls, five hobby branches, both poem variants, live weight fields, and byte-for-byte reconstruction from the xdelta. B39 remains on one cache page. The scene preview accepted B39.230 in a dry run. Live layout and timing still need testing.

## 0.3.66 · 2026-12-04

- Localized 57 B39 rows through B39.159, covering star-horse profiles, breeding commentary, and the Soccer Boy and Kane Hekili exchanges.
- Verified the installed English, original B39 calls, pedigree substitutions, joke pauses, and byte-for-byte reconstruction from the xdelta. B39 remains on one cache page. The scene preview accepted B39.108 in a dry run. Live layout and timing still need testing.

## 0.3.65 · 2026-12-04

- Localized 50 B39 rows through B39.079, covering the Satsuki Sho, Vodka's Derby entry, and pedigree and racing-style profiles.
- Verified all new text, stock B39 calls, runtime pedigree and weight substitutions, and byte-for-byte reconstruction from the xdelta. B39 remains on one cache page. The scene preview accepted B39.036 in a dry run. Live layout still needs testing.

## 0.3.64 · 2026-12-04

- Localized the last 82 B38 rows, covering owner and race data, save prompts, race schedules, farm financing and breeding, Overseas Horse Cards, and linked data from other games. All 445 text-bearing rows in B38 are now in English.
- Moved the B38 cache split to B38.428. Offline checks verified all 47 row IDs on the second page, all 309 original B38 script calls, the filename format arguments, and byte-for-byte reconstruction from the xdelta. The scene preview dry run accepted the story-data error prompt. Live layout and cache switching still need gameplay checks.

## 0.3.63 · 2026-12-04

- Localized 79 B38 rows through B38.392, including debut reactions, horse purchase offers, the coat-color rivalry, and the first owner-data prompts.
- Moved the B38 cache split to B38.436. Offline checks verified all 39 row IDs on the second page, all 309 original B38 script calls, and byte-for-byte reconstruction from the xdelta. Cache switching and dialogue layout still need gameplay checks.

## 0.3.62 · 2026-12-04

- Localized 75 B38 rows through B38.312, covering the race-entry results, condolence scenes, and the Derby feud between Otori and Shiramine.
- Split B38 across two cache pages. Offline checks verified the 17 relocated row IDs, all 309 original B38 script calls, and byte-for-byte reconstruction from the xdelta. Cache switching and assembled dialogue still need gameplay checks.

## 0.3.61 · 2026-12-04

- Localized 70 B38 rows through B38.232, covering the proposed race switch, the field draw and exclusions, and the rival reactions afterward.
- Verified the installed text and all 309 B38 script calls, including the shared race and course branches. The xdelta reconstructs the ISO byte for byte. The assembled dialogue still needs gameplay checks.

## 0.3.60 · 2026-12-04

- Localized 67 B38 rows through B38.149, covering Shiramine's and Otori's overseas race reactions, gifts, and alternate results.
- Corrected six B37 lines that used the shared first-person pronoun as an owner name.
- Verified the installed English, the optional overseas result calls, and the xdelta reconstruction. In-game timing and layout remain open for the assembled race results.

## 0.3.59 · 2026-12-04

- Localized 70 B38 rows through B38.079, including breeder visits, overseas travel arrangements, and reactions to a full-card sweep or partial result.
- Verified the installed English, the shared meet and gift text, and all 309 B38 calls. The xdelta reconstructs the ISO byte for byte. Long meet names and optional result branches still need gameplay checks.

## 0.3.58 · 2026-12-04

- Localized the final 67 B37 rows, including Otori's challenge, pre-race introductions, and head-to-head results. All 224 text-bearing B37 rows are now in English.
- Verified the installed dialogue, all 82 original B37 calls, and the xdelta reconstruction. Live layout checks remain open for rival and horse names with inserted placings.

## 0.3.57 · 2026-12-04

- Localized 78 B37 rows through B37.159, covering the retirement ceremony, jockey and trainer farewells, and rival race results.
- Verified the installed text, all 82 B37 calls, and the nickname and sibling substitutions. The xdelta reconstructs the ISO byte for byte. Ceremony timing and assembled dialogue still need gameplay checks.

## 0.3.56 · 2026-12-04

- Localized 79 B37 rows through B37.079. The new text covers command help, race scheduling, turnout, and post-race conversations with owners.
- Verified the installed English and original controller substitutions. All 82 B37 row calls survive the rebuild, and the xdelta reconstructs the ISO byte for byte. Controller glyph layout and assembled dialogue still need gameplay checks.

## 0.3.55 · 2026-12-04

- Localized the last 92 B36 rows. All 324 text-bearing rows in the bank are now in English, including the manga artist's follow-up, Christmas visits, fan letters, and year-end awards.
- Verified all 56 original B36 calls, the new format arguments, and the English text in the rebuilt ISO. The xdelta reconstructs the ISO byte for byte. The long-name and shared-quote joins still need gameplay checks.

## 0.3.54 · 2026-12-04

- Localized 78 B36 rows through B36.232, including night racing, Cafe Manhattan, the farm visitor, the Kospo editor handover, and the Ultra Racing farm visit.
- Verified the installed dialogue and all 53 original calls in B36.000–233. The xdelta reconstructs the ISO byte for byte. The pedigree joins and television feature still need gameplay checks.

## 0.3.53 · 2026-12-04

- Localized 78 B36 rows through B36.153, including the manga artist, Kospo reporter introductions and interviews, and the North American and European racing coordinators.
- Verified the 78 installed rows and the 21 original row calls in B36.000–153. The xdelta reconstructs the ISO byte for byte. The assembled scenes still need in-game layout checks.

## 0.3.52 · 2026-12-04

- Localized 48 B36 rows through B36.073, including the veterinary follow-up, the foal visit, and the first Ultra Racing interview.
- Verified all 48 rows and the 11 original row calls across the translated B36 range. The xdelta reconstructs the ISO byte for byte. The assembled dialogue still needs in-game layout checks.

## 0.3.51 · 2026-12-04

- Localized the last 48 B35 rows, bringing all 407 text-bearing rows into English. The new scenes cover the Conquistador Cielo comparison, Mr. Prospector's family, and Cosmo Bulk.
- Localized the first 20 B36 rows, including the visit from the Kospo editor and the beginning of the veterinary scene.
- Verified the new English, all 68 B35 overflow IDs, and the five original B36 calls in the translated range. The xdelta rebuilt the ISO byte for byte. The assembled dialogue and native PSP page switching still need live checks.

## 0.3.50 · 2026-12-04

- Localized 81 B35 rows through B35.384, including the Mainichi Okan, Dubai Millennium's naming, Ribot's Arc legacy, and the Born King scene.
- Verified the new English, all 68 row IDs on the B35 overflow page, and 117 calls to those rows. The xdelta rebuilt the ISO byte for byte. In-game dialogue joins and native PSP cache switching still need testing.

## 0.3.49 · 2026-12-04

- Localized 71 B35 rows through B35.295, including the Sunday Silence contenders, the Derby jockey's exchange, and the foal's recovery story.
- Verified the new English text, the 151 original calls through B35.295, and all 40 IDs on the new B35 overflow page. The xdelta rebuilt the ISO byte for byte. Cache switching and dialogue joins still need gameplay checks.

## 0.3.48 · 2026-12-04

- Localized 80 B35 rows through B35.208, including the Satsuki Sho preview, Hokuto Vega's switch to dirt, and the sprint rivalry preview.
- Verified the full English text, all 442 B35 row IDs, and 98 original calls in the translated range. B35 fits one 65,088-byte cache page. The xdelta rebuilt the ISO byte for byte. In-game checks for the stitched preview lines remain open.

## 0.3.47 · 2026-12-04

- Localized 80 B35 rows through B35.119, including the Oka Sho preview, Mejiro's Tenno Sho pedigree, and the naming of Genuine.
- Verified the English text, all 442 B35 row IDs, and 76 original calls in the first 120 row slots. B35 fits on one 60,992-byte cache page. The xdelta rebuilt the ISO byte for byte. Assembled previews and line wrapping still need in-game checks.

## 0.3.46 · 2026-12-04

- Localized the last 42 B34 rows, bringing all 483 text-bearing rows into English. The end of the bank covers the Autumn Triple Crown and the Meydan debrief.
- Localized 28 B35 rows through B35.029, including the race-preview templates and the story of two sprint rivals.
- Verified all 46 B34 overflow IDs and 29 stock calls in the first B35 range. The xdelta rebuilt the ISO byte for byte. Live checks remain open for the preview templates and the new dialogue.

## 0.3.45 · 2026-12-04

- Localized 86 B34 rows through B34.438, including Takamatsu's advice, the Hokuto Vega and Sakura Laurel scenes, and the Arc preview.
- Verified the English text and all 485 B34 row IDs. The executable lookup resolves the 46 IDs in the overflow page beginning at B34.439. The xdelta rebuilt the ISO byte for byte. Gameplay layout and native PSP cache switching still need testing.

## 0.3.44 · 2026-12-04

- Localized 82 B34 rows through B34.350, including Haiseiko's legacy, a Triple Crown celebration, and a jockey's long-awaited win.
- Verified the English text and all 485 B34 row IDs. Nine rows now use a 768-byte overflow page, and its executable lookup passed offline verification. The xdelta rebuilt the ISO byte for byte. In-game layout and PSP cache switching remain to be tested.

## 0.3.43 · 2026-12-04

- Localized 77 B34 rows through B34.259, including the Derby winner's backstory, Oguri Cap's back-to-back races, and Otori's visit.
- Verified all newly translated text, its two original row calls, and all 485 B34 row IDs in a single 62,976-byte page. The xdelta rebuilt the ISO byte for byte. The new dialogue still needs gameplay checks.

## 0.3.42 · 2026-12-04

- Localized 83 B34 rows through B34.173, including the rematch discussion, a trainer managing a horse with fragile legs, and the turf and dirt comparisons.
- Verified the full English text and all 485 B34 row IDs. The bank fits in one 59,776-byte page. The xdelta rebuilt the ISO byte for byte. The assembled dialogue still needs gameplay checks.

## 0.3.41 · 2026-12-04

- Localized 82 B34 rows through B34.086, including trainers visiting the farm, the retirement scenes, and the story of two young horses learning from each other.
- Verified the full English text and all 485 B34 row IDs. The bank fits in one 57,024-byte page. The xdelta rebuilt the ISO byte for byte. The assembled farm and race dialogue still needs gameplay checks.

## 0.3.40 · 2026-12-04

- Localized the last 81 B33 rows, bringing all 383 text-bearing rows into English. The new scenes cover Maruzensky's Derby story, Mr. C.B.'s retirement from stud, and a young jockey's first Grade 1 victory.
- Verified the complete English text, all 13 original calls in the new rows, and the new B33.337 cache boundary. The xdelta rebuilt the ISO byte for byte. The assembled dialogue and cache switching still need gameplay checks.

## 0.3.39 · 2026-12-04

- Localized 99 B33 rows through B33.316, including the Silence Suzuka breeding story, the Easy Goer and Sunday Silence rivalry, and Oguri Cap's final race.
- Verified the English text and all 10 original calls in the new rows. The new B33 overflow page retains 67 row IDs and all 38 calls to them. The xdelta rebuilt the ISO byte for byte. Cache switching and assembled text still need in-game checks.

## 0.3.38 · 2026-12-04

- Localized 91 B33 rows through B33.206, including the Mile Cup and Derby double, the McQueen and Teio rivalry, Narita Brian, and the spring Tenno Sho.
- Verified the complete English text, all 10 original calls in the new rows, and the single 65,536-byte B33 cache page. The xdelta rebuilt the ISO byte for byte. Historical scene joins and long lines still need gameplay checks.

## 0.3.37 · 2026-12-04

- Localized 105 B33 rows through B33.105, including Classic race bookings, Symboli Rudolf's farewell, Air Groove's early scenes, and the spring Tenno Sho narrative.
- Verified the complete English text, the 20 original calls in the new batch, and the single 59,264-byte B33 cache page. The xdelta rebuilt the ISO byte for byte. Scene joins and wrapping still need gameplay checks.

## 0.3.36 · 2026-12-04

- Localized the final 84 B32 rows through B32.409, including racing club launch, share prices, and the club farm and its upgrades. All 401 text-bearing B32 rows are now in English.
- Verified all 26 overflow rows and four original calls in the new batch. The xdelta rebuilt the ISO byte for byte. The new B32.384 boundary and club scenes still need gameplay and native PSP checks.

## 0.3.35 · 2026-12-04

- Localized 91 B32 rows through B32.325, including race milestones, overseas breeding reports, and the racing club application and naming scenes.
- Verified complete English text, 26 stock calls in the new rows, and the overflow lookup for B32.409. The xdelta rebuilt the ISO byte for byte. The two B32 cache pages still need gameplay and native PSP checks.

## 0.3.34 · 2026-12-04

- Localized 91 B32 rows through B32.228, covering overseas farm visitors, the American and European Triple Crowns, and Grade 1 milestones.
- Verified the full English text, seven original calls, and the single 61,376-byte B32 cache page. The xdelta rebuilt the ISO byte for byte. Name and prize substitutions and line wrapping still need gameplay checks.

## 0.3.33 · 2026-12-04

- Localized 132 B32 rows through B32.136, including overseas farm purchases, naming, manager appointments, and visits from Otori and Soma.
- Verified the complete English text, 13 original calls, and the single 58,112-byte B32 cache page. The xdelta rebuilt the ISO byte for byte. Dynamic substitutions and scene wrapping still need gameplay checks.

## 0.3.32 · 2026-12-04

- Localized the final 147 B31 rows, including bonus and password messages, trainer visits, Triple Crown scenes, and breeding recommendations. All 362 text-bearing B31 rows are now in English.
- Verified the exact English text, 22 original row calls in the new batch, and the single 53,376-byte B31 cache page. The xdelta rebuilt the ISO byte for byte. In-game checks for dynamic scene text and wrapping remain open.

## 0.3.31 · 2026-12-04

- Localized 133 B31 rows through B31.244, including trainer dialogue, Versus Race, replay messages, and Trial Race instructions, substitutes, and achievements.
- Verified the complete English text, original format slots and row call, and the single 47,680-byte B31 cache page. The xdelta rebuilt the ISO byte for byte. The in-game race messages still need layout and substitution checks.

## 0.3.30 · 2026-12-04

- Localized 80 B31 rows through B31.111, including breeding-season dialogue, the Nomination Sale tutorial, seasonal auctions, and farm expansion.
- Verified the 80 new English rows, no changes to their four original calls, and the single 45,888-byte B31 cache page. The xdelta reproduced the ISO byte for byte. Inserted text and wrapping still need gameplay checks.

## 0.3.29 · 2026-12-04

- Localized the final 34 historical horse profiles in B30.126 through B30.159. All 159 text-bearing B30 rows are now in English.
- Verified the complete English text in all 34 new rows, the single 59,328-byte B30 cache page, and byte-for-byte ISO reconstruction with xdelta. Profile pagination and line wrapping still need gameplay checks.

## 0.3.28 · 2026-12-04

- Localized 29 historical horse profiles in B30.097 through B30.125. Corrected Admire Fuji's sire to Admire Vega in B30.099 using the JBIS pedigree record.
- Verified the complete English text in all 29 new rows and the rebuilt 51,776-byte B30 cache page. The xdelta reproduced the ISO byte for byte. Long profile pagination still needs a gameplay check.

## 0.3.27 · 2026-12-04

- Localized 96 B30 rows through B30.096, covering race recap and preview headlines, the seasonal news index, and 11 historical horse profiles.
- Verified the reconstructed English in all 96 rows, their stock controls, and the 44,672-byte B30 cache page. The xdelta reproduced the ISO byte for byte. News and profile screens still need gameplay checks.

## 0.3.26 · 2026-12-04

- Localized the final 58 B29 rows, including debut assessments, career and ownership reports, and Global Sprint Challenge results. All 260 text-bearing B29 rows are now in English.
- Verified 23 original calls in the new rows and a single 45,248-byte B29 cache page. The xdelta reproduced the ISO byte for byte. Gameplay checks remain open for variable text joins and wrapping.

## 0.3.25 · 2026-12-04

- Localized 101 B29 rows through B29.230, covering jockey and trainer milestones, racing headlines, and debut reports.
- Verified all 42 original calls in the new rows, preserved the format arguments, and checked the rebuilt 42,176-byte B29 cache page. The xdelta reproduced the ISO byte for byte. In-game line wrapping and substitutions still need testing.

## 0.3.24 · 2026-12-04

- Localized 100 B29 rows through B29.115, including domestic and overseas farm openings, Hall of Fame selections, overseas victories, and jockey travel and licensing.
- Verified 53 original calls in the new rows and the rebuilt 37,824-byte B29 cache page. The xdelta reproduced the ISO byte for byte. In-game text placement and substitutions still need testing.

## 0.3.23 · 2026-12-04

- Localized the final 69 B28 rows, including the Grade 1 season review and pedigree features. All 286 text-bearing B28 rows are now in English.
- Verified all 418 original B28 script calls and its rebuilt 62,400-byte cache page. The xdelta reproduced the ISO byte for byte. The composed pedigree and headline layouts still need gameplay checks.

## 0.3.22 · 2026-12-04

- Added English for 114 B28 rows through B28.289. They cover summer form, previews and results for three major international races, and features on bargains and expensive horses.
- Verified 91 original calls in the added rows and the rebuilt 58,496-byte B28 cache page. The xdelta reconstructed the ISO byte for byte. In-game wrapping and text substitutions still need testing.

## 0.3.21 · 2026-12-04

- Added English for 103 B28 rows through B28.145, including the foal and broodmare sales, Japan Cup invitations, WRC standings, and breeding season previews.
- Verified 121 original calls in the new rows and confirmed that B28 fits one 51,392-byte cache page. The xdelta rebuilt the ISO byte for byte. In-game article layout and text substitutions still need testing.

## 0.3.20 · 2026-12-04

- Added the final 89 B27 translations, completing all 284 text-bearing rows. They include foaling reports, Grand Prix fan votes, sale previews, and Dubai World Cup selections.
- Verified all 428 original B27 calls and the revised range table for its overflow page. The xdelta rebuilt the ISO byte for byte. In-game layout and loading of both cache pages still need testing.

## 0.3.19 · 2026-12-04

- Localized another 90 B27 rows through B27.226, including international ratings, jockey and trainer title races, the Valentine's popularity poll, and divisional form reports.
- Verified 114 original calls and three format arguments in the added rows, plus six existing calls across the new B27 cache boundary. The xdelta rebuilt the ISO byte for byte. In-game layout and the cache transition still need testing.

## 0.3.18 · 2026-12-04

- Localized 105 B27 rows through B27.111, including the Japanese, U.S., and European year-end awards and profiles of newly licensed jockeys and trainers.
- Verified 143 original calls and 11 format arguments in the added rows. B27 uses a single 58,240-byte cache page, and the xdelta rebuilt the ISO byte for byte. In-game line breaks and substitutions still need review.

## 0.3.17 · 2026-12-04

- Added the last 64 B26 translations. They include middle-distance and dirt stakes previews, trainer quotes, race headings, and fitness and career-win variants. All 168 text-bearing rows in B26 are in English.
- Verified 269 original B26 calls, including 35 into the new overflow page. The xdelta reproduced the ISO byte for byte. The new cache transition, article wrapping, and name substitutions still need gameplay checks.

## 0.3.16 · 2026-12-04

- Added 101 English rows in B26.000–113 for Classic trials, Summer Series standings, juvenile stakes, and other prep races. This includes the 22 previously drafted headlines.
- Verified 132 original calls in the added rows, the rebuilt 62,464-byte B26 cache slot, and byte-identical xdelta reconstruction. In-game article wrapping and substitutions still need testing.

## 0.3.15 · 2026-12-04

- Added English for the final 124 B25 race-preview rows, completing all 225 rows with text. The new articles include juvenile Grade 1 races, the Oka Sho, the Satsuki Sho, both Tenno Sho races, and the year-end Grade 1 races.
- Verified all 459 original B25 calls, including 14 that cross into the new overflow page. The xdelta reproduced the ISO byte for byte. In-game cache transitions, article wrapping, and substitutions still need testing.

## 0.3.14 · 2026-12-04

- Added English for 101 B25 race-preview rows through B25.101. They include Grade 1 headlines and the Oaks, Shuka Sho, Japanese Derby, and Kikuka Sho articles.
- Verified 151 original calls in the new rows and byte-identical ISO reconstruction from the xdelta. Preview article wrapping and substitutions still need gameplay checks.

## 0.3.13 · 2026-12-04

- Added English for all 139 text-bearing B24 newspaper rows. They cover trials and stakes reports, Summer Series standings, trainer and jockey quotes, and career summaries.
- Verified all 224 original B24 row calls and the rebuilt 27,520-byte cache page. The xdelta reproduced the ISO byte for byte. In-game article layout and joins around variable text still need testing.

## 0.3.12 · 2026-12-04

- Added English for the final 127 newspaper rows in B23.190–326, bringing the bank to 307 translated rows. The new coverage includes the Arima Kinen, Japan Cup, late-season Grade 1 reports, and year-end achievements.
- Verified all 715 B23 row calls, including four across the revised cache boundary. The ISO uses 78 script cache pages and the xdelta reproduced it byte for byte. Newspaper layout, variable expansion, and cache transitions still need gameplay checks.

## 0.3.11 · 2026-12-04

- Added English for 79 newspaper rows in B23.106–189. The coverage includes the Kikuka Sho, sprint and mile Grade 1 races, both Tenno Sho races, and the two Grand Prix races.
- Verified all 715 calls in B23, including the two from B23.248 to B23.249 and B23.250 that cross the new cache boundary. The ISO now uses 78 script cache pages. The xdelta reproduced the ISO byte for byte. Newspaper layout and the new cache transition still need gameplay checks.

## 0.3.10 · 2026-12-04

- Added English for 101 newspaper rows in B23.000–105. They include the opening headlines, the two-year-old Grade 1 reports, and reports on the fillies' Classics, the Satsuki Sho and the Japanese Derby.
- Verified that all 237 subrow calls in the translated range retain their original destinations. The message archive and byte-identical xdelta reconstruction passed offline checks. Newspaper layout and variable-name rendering remain unverified.

## 0.3.9 · 2026-12-04

- Added 143 translations to complete B22, including Auto Advance, Overseas Horse Cards, farm succession, breeding stock and club registration.
- Verified all 314 text-bearing B22 rows and 175 original row calls in the rebuilt ISO. The bank occupies 63,872 bytes in one cache slot. The xdelta reproduces the ISO byte for byte. In-game checks remain open.

## 0.3.8 · 2026-12-04

- Translated 85 rows in B22.089–175. These cover horse purchases, names and prefixes, the trainer and jockey introductions, and instructions for silks and tack.
- Verified 161 subrow calls across B22.000–175, the message cache and the byte-identical xdelta reconstruction offline. The new dialogue, menu labels and interactive instructions still need gameplay checks.

## 0.3.7 · 2026-12-04

- Added 86 translated rows in B22.000–088, including the 44 historical and generic sire profiles and the farm appraisals assembled from multiple rows.
- Verified all 122 subrow calls in the translated range, all 17,998 script row IDs, and the byte-identical xdelta reconstruction. B22 fits its 64 KiB cache slot. Live profile dispatch and dialogue layout remain unverified.

## 0.3.6 · 2026-12-04

- Completed B21 with 77 new translations. The new scenes cover Ena Yuki's visit, the farm manager interviews, the first racehorse purchases, and the inherited breeding share.
- Verified all 200 text-bearing B21 rows in the ISO, the 77-page script archive, and the byte-identical xdelta reconstruction offline. The new tutorial and interviews still need in-game layout checks.

## 0.3.5 · 2026-12-04

- Translated another 80 B21 rows through B21.125. The new scenes cover the auction, the first year as a horse owner, and the search for a farm manager.
- Verified that the rebuilt script retains all 17,998 stock row IDs and fits 77 cache pages. The xdelta reconstructs the ISO byte for byte. The new dialogue still needs in-game layout checks.

## 0.3.4 · 2026-12-04

- Finished B20 with 60 new translations covering Versus files, replays, and the betting mark sheet. Two other rows retain earlier approved translations.
- Translated 43 B21 rows through B21.045. The new scenes cover the owner's first win, the gift of a red charm, five rainy-day outings, and the rival owner's offers to buy a horse.
- Verified the rebuilt script and executable, all 77 message cache pages, and the xdelta reconstruction offline. The new dialogue and betting prompts still need in-game layout checks.

## 0.3.3 · 2026-12-04

- Added English to 148 more script rows, including six reused translations. The champion-horse scenes reach B08.372 and the editor and Versus script reaches B20.210.
- Localized 317 interface labels across 366 cells of six shared list and report textures. Rebuilt and checked the disc and encrypted install archives.
- Verified all 17,998 script row IDs, 77 cache pages, three localized movie files, and the xdelta reconstruction offline. Gameplay and native PSP layout remain unverified.

## 0.3.2 · 2026-12-03

- Added English for 159 more script rows. The champion-horse scenes reach B08.292 and the editor script reaches B20.130.
- Added 67 interface translations across 78 artwork cells. These cover the weekend forecast, purchase cards, contract screens, standings, year-end reports, editor options, and the screen-brightness guide.
- Rebuilt the encrypted install archive with the new artwork. Verified all 18 edited texture pages, the script archive, the three localized movie extents, and the xdelta reconstruction offline.
- Gameplay and native PSP layout remain unverified. A previous install cache needs reinstalling to show the new artwork.

## 0.3.1 · 2026-12-03

- Added English for 129 more script rows. The champion-horse scenes reach B08.212, bank B19 is complete, and the editor script reaches B20.050.
- Replaced the opening genre card and the final title in Symboli Rudolf's Triple Crown film with English. Both PMFs retain their original file starts, sizes, presentation timestamps, and audio packets. The other captions in these films remain open.
- Extended the movie compiler and builder to handle multiple localized PSMFs. The ISO, localized movies, script payloads, install cache, and xdelta reconstruction were checked offline. PSP playback and layout remain unverified.

## 0.3.0 · 2026-12-03

- Added 120 translated script rows from the champion-horse scenes and post-race dialogue, including the linked B08.133 and B08.135 text and the B19.175 follow-up.
- Localized all eight mapped captions in the Champion Jockey preview and included the finished movie in the ISO. All 3,479 frame timestamps and the original audio packets match. The PSMF header and ISO file extent retain their original layout.
- Added a reproducible preview compiler that re-encodes the affected frame groups and fits them into the stock video packets. Offline verification covered the localized movie, script archive, install cache, and reconstructed xdelta. PSP video playback remains unverified.

## 0.2.9 · 2026-12-03

- Added 128 script translations. All 100 B07 horse profiles are covered, the B08 scenes extend through B08.052, and post-race remarks extend through B19.094.
- Localized 114 horse and personnel list labels, 42 editor and storage prompts, and 57 entries in a featured-horse name table. The executable reuses matching NUL-terminated string endings and stays within the stock file allocation.
- Verified the 5,405 script rows, 475 dictionary entries, 1,138 executable translations, install archive, and reconstructed patch offline. The new long profiles, dialogue, and list labels still need in-game layout verification.

## 0.2.8 · 2026-12-03

- Added English for 440 more text-bearing script rows. Completed the B06, B17, and B18 translations and added the B07 horse profiles through B07.072 and the B19 post-race remarks through B19.014.
- Added an English fallback for the previously empty branch in the B17.456 race-name lookup. Recovered Japanese after the lowercase 1B 6B text continuation in nine stock rows, including the B07.035 profile.
- Packed 5,277 script rows and 475 dictionary entries into 77 cache pages. The B06, B07, and B17 splits preserve whole rows and stay within the 64 KiB page limit.
- Gameplay, native PSP behavior, and the layout of the new profiles remain unverified.

## 0.2.7 · 2026-12-03

- Added English for 402 more text-bearing script rows. The awards and training draft extends through B06.307 and pre-race commentary through B17.319. This includes 106 checked repetitions of source packets elsewhere in the script. B17.157 adds the word "two" to a stock branch that leaves the number implicit.
- Packed 4,836 script rows and 475 dictionary entries into 76 cache pages. Verified all 17,998 original row IDs and the reconstructed xdelta image offline.
- Translated 41 editor labels across 64 cells for import, racehorses, trainers, and breeding.
- Rebuilt the encrypted install archive with the translated disc assets. The decrypted archive matches DATA.UNB byte for byte and all 434,396 block authentication records pass offline verification. The game compares a fingerprint of the patched archive when selecting an existing cache. Older installed game data needs reinstalling for use with this build.
- Gameplay and PSP hardware were outside this verification pass.

## 0.2.6 · 2026-12-03

- Added 361 reviewed script rows. Bank B05 and all 412 text-bearing rows in B16 are covered. The awards and training draft extends through B06.147, and the pre-race commentary draft extends through B17.159.
- The versioned ISO now includes all 4,433 reviewed script rows and 475 dictionary entries. The expanded archive uses 74 physical pages and a final ISO extent. All other ISO file starts are preserved.
- Added a 34-glyph limit to the stock dialogue renderer's wrap decision. A full line follows the original line-advance and pagination path.
- Translated 83 distinct artwork labels on the Grade 1 race panel, race results, ending records, silks editor, and farm map.
- Verified the English catalog payloads, atlas cells, and xdelta reconstruction offline. The expanded build and renderer change have no gameplay verification.

## 0.2.5 · 2026-12-03

- Translated 118 interface labels in the game settings, financial and club reports, farm facilities, and betting results. Applied the existing owner registration translation to its second atlas. The six archive members contain 151 changed cells across seven pages.
- Added 594 reviewed script rows since 0.2.4, including all 111 text-bearing rows in B00. The race-registration and event drafts extend through B05.184 and B16.253, and the pre-race commentary draft covers B17.000–079. The ISO integrates 21 additional rows, for 504 curated rows.
- The expanded script archive packs 3,915 reviewed rows into 72 pages. Its B00 tail uses a standard cache page, preserving bank zero's fixed extent.
- Confirmed the installed cache contains a byte-for-byte copy of the original DATA.UNB and traced its selection in the stock archive reader.
- Verified the changed texture cells, ISO extents, script archive, and xdelta reconstruction offline.

## 0.2.4 · 2026-12-03

- Translated 85 unique artwork labels across 108 cells on six texture pages. The pages cover owner registration, the horse memo, paddock and farm staff panels, and auto-advance settings.
- Added 358 reviewed script rows. Race registration and invitations extend through B04.139. The jockey and race-preview draft covers all of B15 and continues through B16.013. The ISO includes 483 curated script rows, with 2,838 more drafted. The expanded archive compiles all 3,321 rows in 71 cache pages.
- Added exact decoded-frame indexes and private-stream packet counts for PMF review. Mapped and translated ten more opening captions in the working catalog.
- Verified the changed texture cells, the ISO file starts, the script archive, and byte-for-byte xdelta reconstruction offline.

## 0.2.3 · 2026-12-03

- Translated 94 award plaques, history and statistics labels, and Grade 1 calendar entries. Added 12 English tack settings and options. The two atlases retain their original palettes, dimensions, and archive positions.
- Reviewed 320 more physical script rows with text and integrated 21 additional rows. The reviewed catalogs extend through B03.109 and B15.371. The curated script contains 468 rows, with another 2,495 drafted rows awaiting integration.
- Added an original-width check for literal replacements that fit their source byte counts and proportional glyph advances.
- Verified all changed texture rectangles, the curated script archive, and the xdelta reconstruction offline. The expanded archive compiles 2,963 reviewed script rows within 70 physical cache pages.

## 0.2.2 · 2026-12-03

- Translated 35 opening-sequence captions, ten secretary profiles in the two start eras, both farm-type descriptions, and 15 save, jockey, and race-entry header labels. The 84 English entries occupy 38 indexed texture pages. The atlas compiler preserves the original palette, dimensions, and archive offsets.
- Extended the reviewed script through B02.312, B14.300, and B15.051. Integrated 55 more rows, bringing the curated script to 447 rows. Another 2,196 mapped rows have drafts awaiting integration and 13,119 still need a draft.
- Added B02.247's exact trailing control to the script compiler. The expanded dry build uses 69 physical pages and keeps B02.247 beside its successor.
- Verified the changed texture regions, the curated archive, and the xdelta reconstruction offline.

## 0.2.1 · 2026-12-03

- Drafted 309 more script rows across race registration, international invitations, training reports, and racehorse titles. Integrated 120 into the curated build. The remaining count for mapped non-ASCII script rows is 13,564, including 13,473 containing kana or kanji.
- Drafted 194 executable labels and prompts for horse lists, personnel lists, and save media. Included 41 labels within the existing static width estimate. Updated the dictionary and linked heading to Short-Term License.
- Generalized the message-cache paging introduced for the dictionary. The builder can page oversized banks and place an expanded WP7MSG.DAT in a final ISO extent when enabled. Verified a scratch image with 2,198 script rows and 475 dictionary articles across 68 cache pages, including the continuations at B12.171 and B61.186.
- Built the curated ISO and xdelta with the original file starts. Verified the patch through an offline reconstruction of the ISO.

## 0.2.0 · 2026-12-03

- Completed all 1,020 race commentary rows. The full English stream uses 23,204 of the original 24,576 archive bytes with Zopfli. The row order, hard breaks, lookup bytes, and seven format arguments are preserved.
- Reviewed 240 race-registration rows from B01.080–319 and 230 race-response text rows through B13.209. Added 97 compatible registration rows to the ISO, for 272 localized script rows and 1,617 drafted rows pending integration. Another 13,882 mapped script rows still need an English draft.
- Built a local ISO and verified that decoding the xdelta reproduces it. All stock file and archive start offsets are unchanged. No emulator or PSP run was performed.

## 0.1.9 · 2026-12-03

- Completed the 4,076-record race-name table and the 62-record racecourse table. Verified the Prioress spelling against NYRA results.
- Decoded the race commentary script with 1,020 Japanese text rows and localized the first 317. The compiler preserves the original lookup bytes and hard line breaks.
- Added 27 script rows that fit the static dialogue checks, for 175 total. The reviewed catalogs hold another 1,244 rows awaiting integration.
- Added Private Ownership and Unregistered through five verified HI16 and LO16 references. Shared executable strings save 916 bytes in the patch pool.
- Created a local ISO and xdelta. No emulator or PSP run was performed.

## 0.1.8 · 2026-12-03

- Completed all 475 dictionary rows and updated the Horse Age headword. The dictionary uses two pages of the original message cache, with the original row IDs, links, and hard line breaks intact.
- Added 902 race labels, bringing the English catalog to 2,558. Identical race names share offsets within the original 78,848-byte load size. This restores the final 34 records that crossed the executable’s copy boundary in 0.1.7.
- Added 22 setup and event rows that fit in static layout analysis. The ISO contains 148 English script rows. The reviewed draft covers a further 706.
- Created a local ISO and xdelta. Runtime behavior of the new dictionary page and shared race offsets has no emulator or PSP run.

## 0.1.7 · 2026-12-03

- Added 105 setup and dialogue rows that fit the existing dialog dimensions in static analysis, bringing the ISO to 126 English script rows.
- Translated another 80 dictionary rows through B11.239, preserving the original links and hard line breaks. The dictionary bank occupies 62,464 bytes of its 64 KiB cache slot.
- Added 298 race-name labels, raising the English count to 1,656 within the original raw archive extent.
- Created a local ISO and xdelta. No emulator or PSP run was performed.

## 0.1.6 · 2026-12-03

- Translated another 80 dictionary rows through B11.159, preserving their link IDs and hard line breaks. The build contains 160 English dictionary rows.
- Added 290 race labels, raising the English race-name count to 1,358.
- Localized the genre and publisher labels on the title artwork in its original indexed palette and compressed archive extent.
- Created a local ISO and xdelta. No emulator or PSP run was performed for this build.

## 0.1.5 · 2026-12-03

- Added 80 dictionary rows from B11 and all 225 dictionary headwords. Preserved the original links and line-break controls in the translated articles.
- Added 88 race, breeding, and achievement labels. The executable catalog now contains 882 English strings.
- The string-pool builder now uses the original PSP relocation records to update every verified pointer to a shared label.
- Raised race-name coverage from 648 to 1,068 labels. The raw race table and all archive file starts stay within their original allocations.
- Created a local ISO and xdelta. No emulator or PSP run was performed for this build.

## 0.1.4 · 2026-12-03

- Added 455 translated executable labels for race conditions, horse profiles, training, farm management, racing silks, awards, and breeding. The executable catalog now has 569 entries. A further 137 drafts from this pass need storage or reference mapping.
- Added 648 English race labels, covering 324 full and abbreviated pairs. The rebuilt raw table keeps all 4,076 record IDs and fits within its existing archive extent.
- Created a local ISO and xdelta. No emulator or PSP run was performed for this build.

## 0.1.3 · 2026-12-03

- Localized ten texture-backed labels in the main menu and Options atlas. Verified the five main-menu labels and the three translated labels visible in the PSP Options menu.
- Added an indexed FTX atlas patcher. The menu texture and its compressed-size field fit in their existing archive extents.
- Decoded the Japanese and stock Latin spellings for all 15,846 horse IDs. Both fields round-trip byte for byte against the source table.
- Verified a fresh boot, New Game and a live scene preview on the build. Fixed project emulator commands that omit the image argument.
- Added live preview of rows directly from an English draft catalog and verified an unshipped opening narration line in the New Game dialog.

## 0.1.2 · 2026-12-03

- Localized ten more setup rows. Checked the Edit-mode warning, setup confirmation, scenario explanation, and owner-type prompt in PPSSPP.
- Added live previews for text-only rows and drafts using the game's New Game dialog. The tool verifies the bank and cursor and guards the tested Latin dialog size.
- Enabled relocation of growing cached message banks. Bank zero retains its fixed stock layout.
- Resolved all archive paths and indexed texture pages, encoded horse-name records, and local OCR candidates from textures and sampled movies.
- Prepared a reviewed 234-row English setup draft. Branches, runtime substitutions, and longer text still need fit or gameplay checks before inclusion.

## 0.1.1 · 2026-12-03

- Translated the first New Game dialog. Identified the row as B60.076 and preserved the guide-name substitution and character-mode controls.
- Extended message extraction through the known 1B 4B and 1B 48 mode switches so the text on either side remains editable.
- Preserved 0.1.0 as an xdelta. The current build contains 114 UI strings and 11 localized message rows.

## 0.1.0 · 2026-12-03

- Built the first local English preview for the PSP digital edition, NPJH50747 v1.02.
- Translated 114 executable UI strings and 10 message rows. The executable relocates 32 labels into a dedicated string pool.
- Hooked the shared Latin glyph advance routine. Verified proportional spacing on startup dialogs in PPSSPP 1.17.1.
- Indexed 65 message banks and verified 638 populated archive entries. Added a coverage scan for executable, script, and archive text candidates.
- Decoded a separate archive table containing 4,076 race-name records.
- Added portable muted emulator control, virtual input, framebuffer capture, debugger tracing, savestate inspection, and in-place UI hot reload.
- Kept this build local. The remaining scripts, graphics, movies, and real PSP compatibility are open.
