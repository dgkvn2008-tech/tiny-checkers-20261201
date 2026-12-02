# Tiny checkers engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/dgkvn2008-tech/tiny-checkers-20261201/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/dgkvn2008-tech/tiny-checkers-20261201/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers (English draughts, OpenSpiel rules) engine for the make.fun bounty
`tiny-checkers-01-run-20261201`, in under 4 KB of Python 3.13 standard library.

`main.py` is the readable engine source packed with make.fun's
`makefun compress` (an LZMA stream in a small stub); it unpacks and runs
itself. The engine:

- 36-bit "ghost square" bitboards (neighbours are +-4 and +-5 bits), compulsory
  multi-jumps, crowning ends the move.
- Negamax alpha-beta with PVS, late-move reductions, a transposition table,
  history ordering, capture extension at the leaves and the 40-ply no-capture
  draw rule in the search.
- Evaluation: piece-square tables for men and kings (Texel-tuned on self-play),
  mobility, a material trade term and an endgame mop-up term.
- Deterministic: a fixed node budget per move from a fixed per-trial total,
  never a clock.

Local results (`makefun grade-local --driver process`, practice trial 0, 24
games against the house engine): Elo 1169 to 1221 across runs (the house seed
changes per run), every replay matched byte for byte. The readable source
`engine.py` is not committed (the repository's 8 KB cap); repack it with `makefun compress engine.py --out main.py`.

MIT licensed, see LICENSE.
