# BUILD LOG — news-image-20261129

- 10:19 WIB — Task received. Kit tarball downloaded from
  https://make.fun/c/news-image-20261129/kit (16,843,887 bytes);
  competition.yaml + RULES.txt read. Entry: program/v1, main.py or
  main.ts, writes /output/entry.png, max 1 MiB, max 1024×1024, runs
  twice, bytes must match.
- 10:20–10:50 WIB — News research (8 search rounds). Yesterday's
  NEWS.md (news-image-20261128-build) read for the exclusion list.
  46 stories kept, all first reported 29 Nov 2026 (UTC date of first
  report); ~25 candidate items rejected as 28 Nov or earlier (see
  NEWS.md exclusion list).
- 10:50–11:34 WIB — main.py written from scratch (Pillow, DejaVu Sans),
  run, revised twice (panel tag overlap, Asia polygon, map pin pile-up,
  footer clip), re-run. test_entry.py written and passing.
- Final numbers: 14 panels + 32 ALSO ON = 46 stories; entry.png
  192,980 bytes, 1024×1024 PNG, deterministic
  sha256=70d24c27c404b5a1150a81f16f53d9e0350c41f180be9aecddd100410af2a65f.
- Repo: https://github.com/xJPtea/news-image-20261129 (created, pushed,
  About + topics set; `makefun` topic verified via GitHub API).
  Final commit: 016dd4665464d50364632ed872ce4cc016a6fc0a (main).
- NOT submitted by this builder: parent runs bundle/check/submit.
