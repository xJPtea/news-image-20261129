# The World Today — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/xJPtea/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/xJPtea/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A make.fun bounty entry for
[news-image-20261129](https://make.fun/bounty/news-image-20261129):
"Sum up 29 November's world news in one image."

One 1024×1024 PNG, drawn entirely in code with Pillow — no network, no
external assets, fully deterministic. It packs **46 stories** from Sunday
29 November 2026 into a single newspaper-style page:

- **14 illustrated panels** — one flat-illustration tile per top story
  (Spain votes, Taiwan's final count, Akash Deep's concussion, Qatar GP,
  Marquez's farewell race, Davis Cup final, Nations Championship final,
  Man City vs Arsenal, Duterte's trial eve, Deir ez-Zor attack,
  Netanyahu's 4-months report, Canada backs Syria, Lebanon's maritime
  fear, Zelensky's war-crimes talks), each with a source tag.
- **ALSO ON — 32 more one-line stories**, from Spain's 100,727-strong
  security deployment to the Sunday papers.
- **A pinned world map** marking 7 panel-story locations (3 more European
  stories named in the caption to keep the pins readable).
- **A UTC timeline strip** following the day from the overnight wires to
  Spain's polls closing.
- **A DATE CHECK box**: every story happened or was first reported on
  29 November 2026 only; items first reported 28 November were excluded
  (full log in `NEWS.md`).

## Run

```sh
python3 main.py            # writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png)
python3 test_entry.py      # gate checks: size, dimensions, PNG validity, determinism, story counts
```

Requires Python 3.12+ and Pillow (`pip install pillow`). DejaVu Sans fonts
are used from the system font directory. If Pillow or the fonts are missing,
`main.py` falls back to the bundled `entry.png`, and then to a minimal
stdlib PNG, instead of failing.

## Files

- `main.py` — the entry program (draws the image)
- `test_entry.py` — local gate checks
- `NEWS.md` — research log: every story with source and confidence, plus
  the yesterday-exclusion list
- `POSTMORTEM.md` — what worked, what failed, what to improve
- `LICENSE` — MIT

## License

MIT — see `LICENSE`.
