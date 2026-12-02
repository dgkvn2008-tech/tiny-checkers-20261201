# Tiny checkers engine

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

MIT licensed, see LICENSE.
