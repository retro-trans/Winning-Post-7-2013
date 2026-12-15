# Japanese text sources

Open the [local search page](../work/source/japanese-review/index.html) for source IDs and candidates. The [0.4.62 review](v0462-text-review.md) lists the latest checks. The [0.4.35 review](v0435-text-review.md) covers earlier screens and the build procedure.

The DATA.UNH directory has 654 records and 637 populated paths. All 638 populated records match a file path embedded in the decrypted executable. One populated path has two records. The filename hash at PSP address 0x08c2fc30 removes the DATA prefix and uppercases the remaining ASCII path. Eight assets contain an additional zlib stream. The named inventory is work/source/archive-files.json.

| Area | Mapped | Pending |
| --- | --- | --- |
| Executable UI | Null-delimited CP932 offsets and translated UI strings | Separate live strings from constants and binary coincidences, and localize the remaining screens |
| WP7MSG | 65 bank starts and 17,998 row offsets. Text starts, newline continuations and width switches | Further script operations, runtime substitutions, branches, choices and long-line layout |
| Race names | DATA/_ROOT/RC_NM.WP7. 4,076 entries and 3,208 distinct Japanese strings. All 4,076 labels in English in 0.1.9 | Historical spelling of Rogers Stakes is still provisional |
| Racecourses | DATA/_ROOT/RC_TK.WP7. All 62 fixed-width track names in English in 0.1.9 | Track labels embedded in UI graphics are mapped separately |
| Dictionary | B11 definitions and 225 executable headwords. All 475 B11 rows and 225 headwords are in English in 0.1.8. | Help outside the dictionary |
| Horse names | All 15,846 HR_HN entries, 467 preset names and 36,419 distinct prefixes checked. The [name checker](../tools/check_generated_names.py) bounds all two-part combinations. | Review spelling and in-game fit of imported names and unusual affixes. |
| Horse Bios | All 1,474 PH_HD entries link to English articles in B07, B30 and B46–B58. The [new catalog](../work/translation/en/horse-bios.en.json) covers B46.014–B58.099. | Check historical names and race details in the machine-assisted text |
| Sire Lines | Records uses a separate list in members 100 and 285. All 457 distinct Japanese names in those two starting tables have display mappings. | Later generated names, custom entries and imported saves |
| Personnel | 6,806 fields across two scenarios. Includes all 2,173 populated HU_DOW owner entries per scenario, 859 jockey and trainer records per scenario and seven owner companies. | Review transcriptions, edited names and less common display paths. |
| Broadcast | DATA/RACE/racemsg.wpr.zlib contains 1,023 commentary rows, with Japanese in 1,020. All 1,020 text rows are in English in 0.2.0. | Other broadcast assets need format review |
| Textures | 356 FTX files and 19,563 pages. OCR flagged 157 images across 19,891 palette variants and five disc PNGs | Check the 108 manually selected pages, OCR results and HD overlays in context |
| Videos | All 43 PMFs sampled at one-second intervals. Japanese OCR flagged 775 of 1,396 frames | Manually confirm timestamps and captions, including cards shorter than the sampling interval |
| Install cache | All 434,396 decrypted blocks of CACHE.DNS match the translated DATA.UNB in 0.2.7 | Runtime acceptance of the rebuilt cache has no PSP verification |

## Remaining translation

The 0.4.62 scan found zero Japanese literal spans in 17,998 installed message rows, including control-only records. The [B59 catalog](../work/translation/en/breeding-events.en.json) contains 392 rows with text. The other 16 are control-only rows. The scan tracks fullwidth symbols separately. Runtime substitutions, executable strings, artwork and movies still require in-game review.

## Working indexes

- work/source/coverage-candidates.jsonl contains heuristic text candidates, including false positives from binary resources.
- work/source/ftx-inventory.json and work/source/ftx-ocr.json contain page offsets and candidate word rectangles. The FTX exporter handles the standard indexed page layout and CLUT permutation.
- work/ui/ftx/layout.json maps the title and menu text to atlas rectangles. The English labels are in work/translation/en/title-graphics.en.json. The 0.1.9 ISO includes ten menu labels from member 84 and both title captions from member 503.
- work/ui/ftx holds the opening-captions, new-game-profiles, and list-headers layouts. The matching English catalogs cover 35 opening captions, ten secretary profiles and both farm-type cards, and 15 table headings. The 0.2.2 build updates 38 texture pages across ten archive members. The separate PMF artwork and Japanese lettering embedded in photo and scenery textures remain open. [JRA 1983 Triple Crown record](https://www.jra.go.jp/facilities/tc/miho/intro/pdf/pamphlet.pdf?version=2025#page=8) · [Koei Tecmo series history](https://www.gamecity.ne.jp/winningpost30th/chronicle.html)
- work/ui/ftx/awards.json and tack.json map the 94 awards and race calendar entries and 12 equipment labels in the 0.2.3 ISO. The awards plaques sample an unlettered horizontal strip to retain the gold gradient. The compiler retains the frame decorations, colors, and texture placement outside the mapped cells. [2013 JRA Awards](https://japanracing.jp/_pdf/news-photos/awards/jra/2013JRAAward.pdf)
- work/ui/ftx/owner-registration.json, horse-management.json, and auto-advance.json map 85 unique English labels across 108 cells on six indexed texture pages in 0.2.4.
- work/ui/ftx/settings.json, management-reports.json, farm-facilities.json, and bet-results.json add 118 labels in 0.2.5. The alternate owner registration form uses the same English catalog as the 0.2.4 form. The six newly edited archive members preserve their palettes, dimensions, and starting offsets. [JRA betting terminology](https://japanracing.jp/en/racing/go_racing/pdf/how_to_bet_en.pdf#page=5)
- work/ui/ftx/race-summary.json, silks.json, and farm-map.json add 83 labels across the Grade 1 calendar, race results, ending records, silks editor, and farm map in 0.2.6. The five edited pages have 112 changed cells. [JRA Hokkaido facilities](https://japanracing.jp/en/racing/go_racing/local_otbs.html) · [JRA Hidaka map](https://japanracing.jp/_pdf/news-photos/racing-journal/2010/JRJ2010_3.pdf#page=4)
- work/ui/ftx/editor.json maps 41 import and editor labels to 64 cells across six pages in member 305. The 0.2.7 ISO includes these cells in both the disc archive and the encrypted install archive.
- In 0.2.7 the registration and training catalog reaches B06.307 and the pre-race commentary catalog reaches B17.319. The duplicate catalog maps 106 byte-identical repetitions checked in their surrounding context. The B17.157 branch uses its existing empty literal for the spoken number "two".
- work/source/movie-ocr.json includes candidate rectangles for numbered frames under work/source/movie-frames-1s. The sampled frames include visible Japanese in the opening, ending, previews, and event movies.
- work/translation/en/previews-movie-draft.en.json translates eight captions in PREVIEWS.PMF, including the Champion Jockey title card and the notice on its North American footage. work/ui/movie-layout.json records the 480 × 272 source rectangles and the two exact decoded frame ranges, [0, 210) and [531, 725). The 0.3.0 ISO contains the English preview. Decoded samples are in work/ui/runs/v030-previews.
- work/translation/en/event-movies-draft.en.json covers 144 captions in EV01.PMF through EV15.PMF. The movie layout lists sampled source positions. The moving overlays still need exact timing and replacement artwork.
- The post-parade catalog covers all 134 mapped text rows in B18 and 13 post-race rows in B19.000–014. It includes the race introductions, closing announcements, weighing-room dialogue, injury reports, and jockey assignment prompts.
- 0.2.9 finishes the 100 B07 horse profiles and adds 34 B08 scene rows and 67 more post-race rows in B19.015–094.
- 0.3.0 adds 57 B08 rows and 63 B19 rows. The new text covers B08.053–132 and its linked .133 and .135, plus B19.095–175. B08.134 remains open.
- 0.3.1 covers the next 58 B08 rows through B08.212, the remaining 20 text rows in B19, and the first 51 editor rows in B20.000–050.
- 0.3.2 covers B08.213–292 and B20.051–130. B08.292 retains the previously approved greeting.
- 0.3.3 covers B08.293–372 and B20.131–210.
- 0.3.4 completes B20 and translates the first 43 text rows in B21.000–045.
- 0.3.5 translates another 80 B21 rows through B21.125.
- 0.3.6 completes all 200 text-bearing rows in B21.
- 0.3.7 covers B22.000–088, including 44 guarded sire profiles in B22.000.
- 0.3.8 covers B22.089–175.
- 0.3.9 completes all 314 text-bearing rows in B22.
- 0.3.10 covers 101 newspaper rows in B23.000–105.
- 0.3.11 adds 79 newspaper rows in B23.106–189.
- 0.3.12 adds the final 127 newspaper rows in B23.190–326. All 307 text-bearing B23 rows are in English in the ISO.
- 0.3.13 adds all 139 text-bearing B24 newspaper rows.
- 0.3.14 adds 101 English rows in B25.000–101, including Grade 1 preview headlines and four Classic race previews.
- 0.3.15 adds the remaining 124 rows in B25.102–225. All 225 text-bearing B25 rows are in English in the ISO.
- 0.3.16 adds 101 translations in B26.000–113, including the trial headlines and juvenile race previews.
- 0.3.17 adds the last 64 translations in B26.114–181. All 168 text-bearing B26 rows are in English in the ISO.
- 0.3.18 adds 105 B27 rows through B27.111, including the year-end awards and new jockey and trainer profiles. Of those, 83 contain kana or kanji in the source.
- 0.3.19 adds 90 B27 rows through B27.226, including international ratings, the Valentine's poll, and racing form reports. Of those, 83 contain kana or kanji in the source.
- 0.3.20 adds all 89 text-bearing rows from B27.256–364 and completes the 284 text-bearing B27 rows.
- 0.3.21 adds 103 B28 translations through B28.145, including the World Racing Championship, sale reports, Japan Cup invitations, and stallion profiles.
- 0.3.22 adds 114 B28 translations in B28.147–289, including summer form, international race previews and results, and purchase-value reports.
- 0.3.23 adds 69 B28 translations through B28.367 and completes its 286 text-bearing rows.
- 0.3.38 adds 91 B33 historical racing rows through B33.206, including the McQueen and Teio rivalry, Narita Brian, and Classic results.
- 0.3.39 adds 99 B33 rows through B33.316, including the Silence Suzuka story, the American Triple Crown rivalry, and Oguri Cap's final race.
- 0.3.40 adds the final 81 B33 rows through B33.415, including the Maruzensky, Shinzan, and young jockey scenes. All 383 stock text-bearing rows in B33 are in English.
- 0.3.41 adds 82 B34 rows through B34.086. The batch includes farm visits, stablemates training together, and the reaction to a rival's final race.
- 0.3.42 adds 83 B34 rows through B34.173. The batch includes a proposed rematch, injury precautions, and comparisons between turf and dirt form.
- 0.3.43 adds 77 B34 rows through B34.259. The batch includes the Derby backstory, Oguri Cap's back-to-back runs, and Otori's visit.
- 0.3.44 adds 82 B34 rows through B34.350. The batch includes Yukino's visit, the Triple Crown celebration, the jockey partnership, and an anticipated race between brothers.
- 0.3.45 adds 86 B34 rows through B34.438. The batch includes Takamatsu's advice, Hokuto Vega's shooting-star story, Sakura Laurel's charm, and the Arc preview.
- 0.3.46 completes all 483 text-bearing B34 rows and adds 28 B35 rows through B35.029, including the shared race-preview templates and the sprint-rival story.
- 0.3.47 adds 80 B35 rows through B35.119, including the Oka Sho preview, Mejiro pedigrees, Kikuka Sho and Tenno Sho scenes, and the naming of Genuine.
- 0.3.48 adds 80 B35 rows through B35.208, including the Satsuki Sho preview, Hokuto Vega's switch to dirt, a midseason review of gray horses, and a sprint rivalry.
- 0.3.49 adds 71 B35 rows through B35.295, including the Sunday Silence contenders, the Derby jockey's exchange, and the foal's recovery story.
- 0.3.50 adds 81 B35 rows through B35.384, including the Mainichi Okan, the naming of Dubai Millennium, Ribot's Arc legacy, and the Born King and Fairy King Prawn name jokes.
- 0.4.4 translates 58 B09 rows through B09.095 and maps the callers of the shared dialogue fragments.
- 0.4.3 finishes B08, including the last horse features, import decisions and naming suggestions.
- 0.4.2 finishes B01, including race scheduling, turnout and quarantine, and the remaining silent reactions in B61 and B62.
- 0.4.1 finishes B45 and begins the historical horse biographies in B46.000–013.
- 0.4.0 translates the B45.177–178 race results and the farm visits through B45.317, including Ohara's conditioning plan, Kakizaki's assessment, and Toyama's visit to the foals.
- 0.3.99 extends B45 through B45.237, including rivalry rules and retirement reports, the celebration, and the Charm Pack.
- 0.3.98 extends B45 through B45.157, including race rematches, form reports, the breeding tutorial, and charm trades.
- 0.3.97 extends B45 through B45.077, including manager succession, visitor reports and horse recovery.
- 0.3.96 completes B44 with 81 rows covering the Hawaii and Acapulco scenes.
- 0.3.94 extends B44 through B44.239, including the European farm reception and Guam holiday branches. B44 has 81 rows with non-ASCII literals remaining.
- 0.3.93 completes the mapped B60 script and extends B44 through B44.159, including the jockey workouts and farm-opening receptions.
- 0.3.92 adds 32 B60 rows through B60.035, including club race-entry feedback and the startup autosave notice.
- 0.3.91 adds 79 B44 rows through B44.079, including trainer visits and overseas race milestones.
- 0.3.90 completes B43 with 27 rows through B43.314, covering Takeo Mibu's farm visits and Classic celebration.
- 0.3.89 adds 43 B43 rows through B43.287, covering Kayano's exhibition and funding branches.
- 0.3.88 adds 62 B43 rows through B43.244, including bloodline announcements and visits from Saeki, Hotaka, and Kayano.
- 0.3.87 adds 56 B43 rows through B43.180, including the import inquiry, memorial, and white-foal offers.
- 0.3.86 adds 46 B43 rows through B43.118, including the autumn sweep and stallion sale and lease scenes.
- 0.3.85 adds 54 B43 rows through B43.054, including secretary changes, race-series results, and the Soma loan.
- 0.3.84 adds the last 37 B42 rows through B42.210, including farm purchase, naming, and repayments.
- 0.3.83 adds 48 B42 sibling race, overseas jockey, and farm proposal rows through B42.170.
- 0.3.82 adds 54 B42 farm introduction and recruitment rows through B42.120.
- 0.3.81 adds 66 B42 ownership and marriage announcement rows through B42.066.
- 0.3.80 adds the final 67 B41 rows through B41.415, including the hot-spring trip and farm upgrades.
- 0.3.79 adds all 49 B41 Outstanding Breeder Award rows through B41.346.
- 0.3.78 adds all 50 B41 Outstanding Owner Award rows through B41.296.
- 0.3.77 adds all 50 B41 domestic G1 celebration rows through B41.243.
- 0.3.76 adds all 50 B41 overseas G1 celebration rows through B41.190.
- 0.3.75 adds 42 B41 career anniversary rows through B41.137.
- 0.3.74 adds the final 38 B40 rows through B40.277, including retirement and the first Kospo interview.
- 0.3.73 adds 79 B40 rows through B40.239, including overseas invitations, jockey standings, and stallion and club-share scenes.
- 0.3.72 adds 78 B40 rows through B40.159, including club share sales, the apprentice jockey's debut, and overseas G1 milestones.
- 0.3.71 adds 80 B40 rows through B40.079, including club leadership, loans, debuts, and first wins.
- 0.3.70 completes B39 with 82 new English rows for historical horse profiles and race reactions.
- 0.3.69 adds 49 B39 rows through B39.400, including the Sleepless Night and Kurihide profiles.
- 0.3.68 adds 57 B39 rows through B39.320, including the Classic-season filly preview and historical horse profiles.
- 0.3.67 adds 57 B39 rows through B39.239, including the name puns, pedigree profiles, and the love-poem scene.
- 0.3.66 adds 57 B39 rows through B39.159, including the Soccer Boy and Kane Hekili exchanges.
- 0.3.65 adds 50 B39 rows through B39.079, covering historical racehorse profiles and pedigree commentary.
- 0.3.64 completes B38 with 82 new rows for owner data, saving, race schedules, farm setup, Overseas Horse Cards, and linked data.
- 0.3.63 adds 79 B38 rows through B38.392, covering debut reactions, purchase offers, the coat-color rivalry, and the first owner-data prompts.
- 0.3.62 adds 75 B38 rows through B38.312, covering the race-entry results, condolence scenes, and the Derby feud.
- 0.3.61 adds 70 B38 rows through B38.232, covering the race-entry negotiations and field outcomes.
- 0.3.60 adds 67 B38 rows through B38.149, covering Shiramine's and Otori's overseas race reactions.
- 0.3.59 adds 70 B38 rows through B38.079, covering breeder visits and the overseas sweep attempt.
- 0.3.58 completes all 224 text-bearing B37 rows, including the remaining rival challenge and race reactions.
- 0.3.57 adds 78 B37 rows through B37.159, covering the retirement ceremony, trainer introductions and rival results.
- 0.3.56 adds the first 79 B37 translations through B37.079, covering command help and owner conversations.
- 0.3.55 completes B36 with its final 92 rows, bringing all 324 text-bearing rows into English.
- 0.3.54 adds 78 B36 rows through B36.232, covering night racing, Cafe Manhattan, farm visits and the Kospo editor handover.
- 0.3.53 adds 78 B36 rows through B36.153, covering the manga artist, Kospo reporters and overseas racing coordinators.
- 0.3.52 adds 48 B36 rows through B36.073, covering the veterinary follow-up, foal visit, and first Ultra Racing interview.
- 0.3.51 completes all 407 text-bearing B35 rows and adds 20 B36 rows through B36.023, including the Kospo introduction and the start of the veterinary visit.
- 0.3.37 adds 105 B33 Classic and historical racing rows through B33.105. One row normalizes punctuation and contains no kana or kanji.
- 0.3.36 finishes all 401 text-bearing B32 rows with club launches, share prices, and club farm construction.
- 0.3.35 adds 91 B32 rows through B32.325 for race milestones, overseas breeding reports, and racing club setup.
- 0.3.34 adds 91 B32 overseas visitor and race celebration rows through B32.228.
- 0.3.33 adds 132 B32 overseas farm and rival dialogue rows through B32.136.
- 0.3.32 finishes all 362 text-bearing B31 rows with 147 bonus, trainer, and racing event translations.
- 0.3.31 adds 133 B31 translations through B31.244, including Versus Race, replays, and Trial Race. One row normalizes full-width question marks and has no kana or kanji.
- 0.3.30 adds 80 B31 breeding and auction dialogue rows through B31.111.
- 0.3.29 finishes all 159 text-bearing B30 rows with the final 34 historical profiles.
- 0.3.28 adds 29 historical horse profiles through B30.125.
- 0.3.27 adds 96 B30 translations through B30.096, including race headlines, the seasonal news index, and 11 historical horse profiles.
- 0.3.26 finishes all 260 text-bearing B29 rows, including the Global Sprint Challenge feature.
- 0.3.25 adds 101 B29 translations through B29.230, covering career milestones, racing headlines, and debut reports.
- 0.3.24 adds 100 B29 translations through B29.115, including farm openings, Hall of Fame selections, and overseas racing reports.
- B29.116–148 have 28 English drafts for jockey and trainer milestones.
- work/ui/ftx/report-cards.json maps 365 unique labels to 418 cells across 18 pages. Its 0.3.3 additions cover shared lists, pedigrees, schedules and traits. The extended editor and settings layouts add 19 entries across six further pages. The edited artwork is compiled into both the disc and install archives. In-game crop and layout remain unverified.
- The opening genre card and the final Triple Crown title in the first event film are in the 0.3.1 ISO. work/ui/movie-layout.json records the compiled frame intervals and work/ui/runs/v031-movies contains decoded English stills.
- work/source/race_names.json and work/source/name-tables.json contain structured race and personnel text and both horse-name spellings. The horse-name packer and decoder are at PSP addresses 0x088c0a94 and 0x088c0eb4.
- The related HR_HNA.WP7 member 520 has 15,846 six-byte records, the same record count as HR_HN.WP7. Its three 16-bit fields contain numeric values and 0xFFFF sentinels. Their uses still need tracing before changing the name-table selection.
- work/translation/en/intro-reviewed-draft.en.json holds 1,134 regular reviewed setup and event rows through B64.000. The extractor retains 1B 56 and its observed timed ellipses while recovering the surrounding text. B61.186 is translated in work/translation/en/script-boundary-draft.en.json and remains on the same page as B61.187. The race-response catalog covers 545 text-bearing rows through B13.256. The race-registration and invitation catalog contains 1,336 rows through B06.147. The racehorse title and debrief catalog covers all 301 rows of B14. The race-preview tips and jockey events cover 869 text rows through the end of B16. The shared script catalog covers all 111 text-bearing rows in B00. The pre-race commentary catalog covers 125 text-bearing rows in B17.000–159. The default build reads these reviewed catalogs and applies the curated work/translation/en/message.en.json entries for rows that have them.
- work/translation/en/ui-racing-draft.en.json contains 648 executable strings keyed by hex offsets. It covers race conditions, horse attributes, training, farm facilities, racing silks, awards, breeding, and achievements. The 0.1.5 ISO includes 543 of these entries through the curated UI catalog. Some shortened tokens and facial-marking labels still need context. The going labels use the turf scale. Dirt-specific display paths still need mapping. [JRA racing programme](https://japanracing.jp/_pdf/information/jra-race-programme/howto.pdf) · [JRA race symbols](https://www.jra.go.jp/keiba/rules/)
- work/translation/en/ui-horse-lists-draft.en.json and ui-personnel-lists-draft.en.json cover 155 executable list labels and traits. The 0.2.1 build includes 41 labels whose English widths fit the corresponding source estimates. work/translation/en/ui-save-media-draft.en.json covers 39 media and save prompts. The PSP paths for those prompts still need confirmation. [Koei Tecmo breeding terminology](https://www.gamecity.ne.jp/manual/B1quTsE0/jp/4700.html)
- 0.2.9 integrates the remaining 114 horse and personnel list labels, 42 editor and edit-data strings at ELF offsets 0x4678d0–0x467da8, and 57 featured horse names at 0x467ecc–0x4682c4. The name pointers were verified and all 57 names fit their original string slots. Layout of labels wider than the source remains unverified. [JRA horse profiles](https://www.jra.go.jp/gallery/3minmeiba/horse3/index.html) · [JBIS Daiwa el Cielo record](https://www.jbis.jp/horse/0000731030/) · [2005 JRA Awards](https://japanracing.jp/_pdf/news-photos/racing-journal/2006/200603.pdf#page=6)
- work/translation/en/race-names.en.json contains all 4,076 labels in 0.1.9. Full and abbreviated labels retain their separate stock IDs. Rogers Stakes remains provisional. [JRA Milestone Sho result](https://www.jra.go.jp/JRADB/accessS.html?CNAME=pw01sde1007201201011020120303%2F36) · [NYRA Prioress Stakes result](https://www.nyra.com/saratoga/racing/results/?day=2025-08-30&limit=results&race=7) · [Churchill Downs Arch Ward record](https://www.kentuckyderby.com/wp-content/uploads/sites/2/2026/01/Prep-Races-Derby-Starters-2026.pdf#page=1) [JRA Wakataka Cup result](https://www.jra.go.jp/JRADB/accessS.html?CNAME=pw01sde1005201302121120130526%2FF3) · [Deutscher Galopp race programme](https://www.deutscher-galopp.de/gr/renntage/13493631) · [Breeders' Cup historical results](https://www.breederscup.com/results/2012?tab=results) · [JRA race names](https://japanracing.jp/_pdf/news-photos/racing-journal/2011/JRJ2011_6.pdf#page=5) · [Gran Premio del Jockey Club](https://www.ippodromisnai.it/press-releases/milano-galoppo-dylan-mouth-vince-il-gran-premio-del-jockey-club/) · [JRA Singapore race names](https://japanracing.jp/_news2015/150514.html)
- work/translation/en/race-tracks.en.json covers all 62 names in the 48-byte records. The track name occupies the first 24 bytes. [JRA racecourses](https://japanracing.jp/en/racing/go_racing/guide/course.html) · [Jockey Club racecourses](https://int.thejockeyclub.co.uk/about-us/our-present/racecourses/)
- tools/race_commentary.py extracts the WPR text and byte positions to work/source/race_commentary.json. The cue tables use consecutive audio byte offsets and lengths. Each of the five tables covers its corresponding KVS file end to end. RcBrdMsg includes 809 direct cue references in the 1,098-entry race audio table.
- work/translation/en/dictionary.en.json covers B11.000–474 and uses double-braced hexadecimal tokens for the original linked terms. tools/dictionary_rows.py compiles each English section around the existing controls. work/translation/en/dictionary-headwords-draft.en.json records the translated executable offsets. [JRA racing glossary](https://www.jra.go.jp/kouza/yougo/index.html) · [Tokyo City Keiba glossary](https://www.tokyocitykeiba.com/guide/beginners_guide/glossary/)
- work/translation/en/opening-movie-draft.en.json covers 33 labels observed in WP7OP.PMF. The 1,560-frame movie uses 480 × 272 pictures. work/ui/movie-layout.json records the caption rectangles and decoded frame references. The opening genre caption appears on frames 3–109. Mihono Bourbon's moving epithet is visible near frames 747–750. The English captions are working translations for the original PMF artwork. Exact display intervals for most captions remain open. [JRA Narita Brian profile](https://www.jra.go.jp/gallery/3minmeiba/horse17/index.html) · [JRA historical sire rankings](https://japanracing.jp/_pdf/news-photos/racing-journal/2009/JRJ2009_2.pdf#page=8) · [BTC training bulletin](https://www.b-t-c.or.jp/img/pdf/btcn/btcn111/BTCNEWS_111.pdf#page=21)
- work/translation/en/ending-movie-draft.en.json covers 22 distinct role labels and verified names at 38 sampled rectangles in WP7ED.PMF. The credits roll from approximately 14 to 106 seconds. Several personnel names, their exact display intervals, and replacement artwork remain open. [Koei Tecmo entertainment brands](https://www.koeitecmo.co.jp/e/business/entertainment/) · [Koei Tecmo group companies](https://www.koeitecmo.co.jp/e/company/group/index.html) · [Hiroaki Miura](https://www.aoni.co.jp/search/miura-hiroaki.html) · [Yoshihiko Yano](https://www.tcp-artist.com/introduction/490/) · [Fontworks Inc.](https://www.ndc.co.jp/en/projects/fontworks-brand-site/) · [KBS Kyoto](https://www.kbs-kyoto.co.jp/corp/outline/)
- PSP_GAME/INSDIR/CACHE.DNS has a 144-byte PGD header, 444,821,504 payload bytes, and 434,396 authentication records. The PPSSPP PGD reader opened the header in mode 2. All 434,396 decoded payload blocks match the stock DATA.UNB byte for byte. The archive reader loads its install-data flag at PSP address 0x08C2B540 and selects SAVEDATA/ULJM06238CACHE/CACHE.DNS at 0x08C2B558 when that flag is set for the primary archive. With install data off it builds the regular .UNB path at 0x08C2B574. The 0.2.5 ISO localizes the disc archive and carries the original install cache. [PPSSPP 1.20.4 PGD reader](https://github.com/hrydgard/ppsspp/blob/v1.20.4/ext/libkirk/amctrl.c)
- work/ui/v0388-startup.json records the screenshot locations of the Japanese autosave notice and the Satsuki Yasuda nameplate and name substitution. The autosave notice is B60.035 and renders in English in 0.3.92. The guide name is still Japanese. Its display copy was traced to personnel record 2924 in the two secretary data tables.
- work/translation/en/horse-names.en.json holds the stock Latin spellings keyed by horse ID. work/translation/en/executable-horse-names-draft.en.json maps 673 executable name strings to unique stock Latin equivalents. The table at 0x464578 includes split names whose spacing needs context. work/translation/en/personnel-draft.en.json covers five secretaries, Yu Hotaka, and Minami Tezuka in both stored copies. work/translation/en/startup-screen-draft.en.json records the publisher logo caption and autosave wording. The shipped autosave translation is in post-parade-draft.en.json.
