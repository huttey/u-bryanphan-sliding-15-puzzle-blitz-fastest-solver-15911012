# u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012

u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012 ![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)
u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012 ![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/huttey/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/rank.svg)
u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012 ![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/huttey/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/reward.svg)

Referral: https://make.fun/r/rsq9xkyh

Exact minimum single-tile slides for each 4x4 sliding puzzle board.
A* search with an admissible heuristic: Manhattan distance plus twice
the larger of two additive disjoint pattern-database deltas (two
divisions of the 15 tiles into three 5-tile groups; table.txt holds
the precomputed deltas). The heuristic never overestimates, nodes are
reopened when reached with a smaller g, and the goal is accepted only
when popped from the smallest f bucket, so the returned g is the
proven optimum. No guessing, beam, or cutoff rules.
