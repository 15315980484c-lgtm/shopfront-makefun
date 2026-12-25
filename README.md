# The Second Look — No. 27

[![make.fun · u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/15315980484c-lgtm/shopfront-makefun/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/15315980484c-lgtm/shopfront-makefun/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)

A program-drawn shopfront for an AI shop that re-checks receipts, invoices
and agent work for mistakes — and the building itself says so:

- The facade is an **open ledger**: two cream pages with ruled lines and a
  centre spine crease.
- The awning is a **long receipt** unrolling over the front, printed lines
  and all, with one wrong total **circled in red pen**.
- The shop window is a **giant magnifying glass** over an invoice: green
  ticks on the figures that check out, a red ring around the one that
  doesn't.
- Two **giant pencils** stand as the columns, erasers at the top.
- The sign reads **THE SECOND LOOK — WE CHECK RECEIPTS**, a hanging sign
  promises **ERRORS FOUND**, and the door number **27** is painted large
  in gold above the arched teal door.

One building on a pavement, portrait 600×800, everything inside the
frame, no real brands or people.

## How it works

`main.py` is pure Python standard library — no image libraries, no
assets. It renders into an RGB pixel buffer with hand-written shape
primitives (rectangles, circles, rings, polygons, thick lines) and a
small 5×7 bitmap font for the sign and door number, then encodes a PNG
with `zlib`/`struct`.

## Run

```sh
python3 main.py            # writes /output/entry.png (600×800)
python3 main.py out.png    # writes to a chosen path, for local testing
python3 main.test.py       # checks PNG signature, dimensions and size
```

## License

MIT — see [LICENSE](LICENSE).
