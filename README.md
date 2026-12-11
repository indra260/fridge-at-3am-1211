# The Fridge at 3 A.M. — Campfire Ghost Story

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/indra260/fridge-at-3am-1211/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/indra260/fridge-at-3am-1211/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

One frame, one joke, no words: at exactly 3:00 the food has unscrewed the
fridge bulb, built a campfire out of it on crossed logs, and gathered
round while a cheese wedge tells a ghost story — its shadow looming on
the back wall as a horned, clawed monster. The pickle toasts a
marshmallow with its hands on its cheeks, the egg clutches its face, the
milk sleeps upstairs in a nightcap, and the peas peek from the crisper.

## How it works

`main.py` (Python standard library only, fully deterministic, no network,
no fonts) draws the scene with hand-rolled flat scanline primitives —
polygons, ellipses, thick lines, stepped glow clipped to the fridge
interior — rendered at 2x and box-downsampled for clean edges, then
encodes a 1024×1024 PNG directly with `zlib`/`struct` to
`/output/entry.png` (falling back to `entry.png` beside the script when
`/output` does not exist). Two runs are byte-identical.

## About

- Website: https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d
- Topic: makefun
- Description: One-image entry — the fridge food's 3 a.m. campfire ghost
  story round the unscrewed fridge bulb, drawn by a deterministic
  stdlib-only Python program as a 1024×1024 PNG.

## License

MIT — see `LICENSE`.
