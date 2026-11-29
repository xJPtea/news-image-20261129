# POSTMORTEM — news-image-20261129

## What worked

- Research: the freshness gate held under pressure. The run started at
  03:20 UTC, only ~3 hours into the competition day, so most overnight
  aggregator items were 28 Nov stories re-posted after midnight UTC. The
  Kremenchuk strike (event 27 Nov), the RAF Lakenheath drone report, the
  Falklands ITLOS ruling, the Nizhyn strikes, COP31 (ended 22 Nov), the
  NYT SNAP report, OpenAI vs Apple, PJ Gallagher, Shiffrin, Steelers and
  Trail Blazers (both played 27 Nov), Ohio State–Michigan and the Macy's
  parade / LA quake (both 28 Nov UTC) were all caught and excluded, even
  though several appeared on 29 Nov digests.
- Real 29 Nov material was still enough for 46 stories: Spain voting day,
  Taiwan's final tally (ANI/QNC, 29 Nov), Christchurch day 3 (Reuters
  00:18 UTC), the Duterte eve-of-trial coverage, the ewsinsurance
  overnight wire (Deir ez-Zor, Netanyahu report, Canada, Lebanon,
  Iranian director, Zelensky), plus the day's sport (Qatar GP, Valencia
  finale, Davis Cup final, Nations Championship final, Man City–Arsenal)
  and AP items timestamped 29 Nov 00:01/02:01 UTC.
- Layout: header + DATE CHECK + 14 panels + map + timeline + 32 ALSO ON
  all fit in 1024×1024 on the first render; file 192,980 bytes, far under
  the 1 MiB cap. Determinism verified by test_entry.py (two runs,
  byte-identical sha256).
- The stdlib fallback chain (Pillow draw → bundled entry.png → minimal
  valid PNG) is in main.py, so a sandbox without Pillow still yields a
  valid entry instead of exit 1.

## What failed / needed fixing

- First render: panel source tags overlapped the end of detail lines
  (e.g. "Vox likely kingmaker" ran under "Reuters · HIGH"). Fixed by
  reserving the tag width when wrapping the detail line, and shortening
  the 14 longest details.
- First render: the Asia continent polygon zigzagged (one outline tried
  to cover the south blob and the northern band) and rendered as a
  strange wedge. Split into two polygons.
- Map pins: all 10 pins in a 686×144 map piled up in Europe (Madrid,
  Valencia, London, Manchester, The Hague, Bologna within ~30 px).
  Fixed by pinning only 7 places and naming Valencia, Manchester and
  The Hague in the caption, plus nudging the remaining pins apart.
- Timeline captions at the strip ends were close to the page edge;
  clamped centred text to the margins (lesson carried from 28 Nov).
- Footer source line ran past the right edge; shortened it.

## What to improve

- Early-morning runs (before ~06:00 UTC) have thin genuinely-new news:
  most of the day's stories do not exist yet. A later re-check could add
  the Spain results, the Qatar GP winner and the Davis Cup champion —
  but this entry is built and frozen now; the parent decides whether a
  rebuild is worth it.
- The schematic map is the weakest visual: continents are coarse blobs.
  A small embedded coastline dataset (or a simpler dot-grid world) would
  read better than hand-drawn polygons.
- MEDIUM-confidence stories (7 of 46, all from the ewsinsurance live
  feed) are the freshness risk: if any of them was first reported late
  on 28 Nov in another timezone, the DATE CHECK claim weakens. They were
  kept because their first appearance in the checked feeds was 29 Nov
  00:50–03:46 UTC.
