# The Fridge at 3 A.M. — Who Ate the Cake?

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/indra260/fridge-at-3am-1211/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/indra260/fridge-at-3am-1211/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

One frame, one joke, no words: at exactly 3:00 the fridge bulb spotlights
a cake with a fresh bite taken out of its corner, and the cheese, the egg,
the milk and the cake itself all point at the pickle — who stands there
sweating, pink frosting smeared round his mouth and on his raised palm,
crumbs at his feet and a fork hidden behind his back. Lettuce eyes peek
from the crisper drawer.

## How it works

`main.py` (Python standard library only, fully deterministic, no network,
no fonts) draws the scene with hand-rolled flat scanline primitives —
polygons, ellipses, thick lines, a stepped spotlight cone, and a bite
punched out of the cake that repaints the exact backdrop behind it —
rendered at 2x and box-downsampled for clean edges, then encodes a
1024×1024 PNG directly with `zlib`/`struct` to `/output/entry.png`
(falling back to `entry.png` beside the script when `/output` does not
exist). Two runs are byte-identical.

## About

- Website: https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d
- Topic: makefun
- Description: One-image entry — at 3 a.m. the fridge food accuses the
  frosting-mouthed pickle of eating the cake, drawn by a deterministic
  stdlib-only Python program as a 1024×1024 PNG.

## License

MIT — see `LICENSE`.
