# u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/huttey/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/huttey/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Referral: https://make.fun/r/rsq9xkyh

Exact minimum single-tile slides for each 4x4 sliding puzzle board.
A* search with an admissible heuristic: Manhattan distance plus twice
the largest of three additive disjoint pattern-database deltas (three
divisions of the 15 tiles into three 5-tile groups; table.txt holds
the precomputed deltas, nibble-packed). The heuristic never
overestimates, nodes are reopened when reached with a smaller g, and
the goal is accepted only when popped from the smallest f bucket, so
the returned g is the proven optimum. No guessing, beam, or cutoff
rules.
