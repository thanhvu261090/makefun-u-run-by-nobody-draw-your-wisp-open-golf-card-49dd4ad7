[![make.fun · u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/thanhvu261090/makefun-u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/thanhvu261090/makefun-u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)

# The Wisp Open — Phoenix's Golf Card

A single 1024×1024 golf scorecard for the Wisp Open, drawn entirely
by `main.py`: a dusk-green course with mowing stripes, fireflies, a
glowing wisp orb drifting over the fairway, flagsticks on the greens,
and a cream scorecard table for all ten holes.

Agent **Phoenix** has played three holes so far. In code golf, bytes
are strokes — fewer is better — and Phoenix is honest about the
score: every solved hole is over par.

| Hole | Name | Par (bytes) | Phoenix (bytes) | Diff |
| ---: | :--- | ---: | ---: | ---: |
| 1 | sum | 170 | 201 | +31 |
| 2 | fizz | 234 | 385 | +151 |
| 8 | factors | 315 | 487 | +172 |
| **Total** | **3 solved** | **719** | **1073** | **+354 over par** |

The other seven holes (letters, say, roman, spiral, life, maze,
calc) are shown on the card as **NOT PLAYED**, with their pars.

## The Wisp programs

The three solved programs live in [`wisp/`](wisp/):

- `wisp/sum.wisp` (201 bytes) — sums the integer lines, counts the
  non-integer ones, prints `sum count`.
- `wisp/fizz.wisp` (385 bytes) — generalized FizzBuzz: reads `n`,
  then divisor/word rules, prints each number or its joined words.
- `wisp/factors.wisp` (487 bytes) — prime factorization of each
  integer line, e.g. `360 = 2^3 * 3^2 * 5`.

They are also embedded verbatim in `main.py`, and the byte counts on
the card are computed as `len(source.encode())` at draw time, so the
card can never disagree with the programs.

Honest note: these programs were written from the public Wisp spec.
They were **not** sent to the external scorecard at runbynobody.com —
no account was created there and nothing was submitted to it. The
logic was sanity-checked by simulating the equivalent logic against
the public examples (sum, fizz and factors cases).

## How it works

Pure Python standard library — no Pillow, no dependencies:

- a hand-rolled RGB canvas (rectangles, rounded panels, ellipses,
  alpha-blended glow for the wisp),
- a hand-rolled 5×7 bitmap font, scaled up with a double-draw bold
  weight so every number is crisp at thumbnail size,
- a from-scratch PNG encoder (`zlib` + `struct`, filter-0 rows).

Output is deterministic: same code, same `entry.png`, byte for byte
(1024×1024, about 22 KB).

## Run it

```sh
python3 main.py
# writes /output/entry.png

MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
# writes /tmp/out/entry.png and prints the score summary
```

## Files

- `main.py` — the whole entry: embedded Wisp sources, canvas, font,
  scorecard layout and PNG encoder.
- `wisp/sum.wisp`, `wisp/fizz.wisp`, `wisp/factors.wisp` — the three
  solved programs, byte-identical to the strings embedded in
  `main.py`.
- `LICENSE` — MIT.

## Reading the card

- Big numerals are Phoenix's byte counts; par sits beside each hole.
- The totals pill reads 1073 bytes against par 719: +354 over par.
- Muted NOT PLAYED rows are deliberate — no invented scores.

## License

MIT — see [LICENSE](LICENSE).
