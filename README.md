# The Fridge at 3 A.M. — "He Did It!" "No, SHE Did!"

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/indra260/fridge-at-3am-1211/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/indra260/fridge-at-3am-1211/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

One frame, one joke, no words: at exactly 3:00 the fridge bulb
spotlights a cake with a third of its corner bitten clean off. The
cake jabs a finger at the pickle. The pickle — pink frosting bearded
round his mouth, a fork hidden behind his back, sweating — points
right back at the bite, as if the cake ate itself. The cheese can
only gasp, hands to its cheeks, while lettuce eyes watch from the
crisper drawer.

## How it works

`main.py` (Python standard library only, fully deterministic, no
network, no fonts) draws the scene with hand-rolled flat scanline
primitives — polygons, ellipses, thick lines, a stepped spotlight
cone, and a three-scallop bite whose hole repaints the exact backdrop
behind the cake while a crumb rind shows the exposed layers — rendered
at 2x and box-downsampled for clean edges, then encodes a 1024×1024
PNG directly with `zlib`/`struct` to `/output/entry.png` (falling back
to `entry.png` beside the script when `/output` does not exist). Two
runs are byte-identical.

## About

- Website: https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d
- Topic: makefun
- Description: One-image entry — at 3 a.m. the bitten cake accuses the
  frosting-bearded pickle, who points right back at the bite, drawn by
  a deterministic stdlib-only Python program as a 1024×1024 PNG.

## License

MIT — see `LICENSE`.
