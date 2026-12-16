# u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/afox63375-maker/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/afox63375-maker/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fastest Python shortest paths for the make.fun bounty "32 Road Networks":
given up to 32 directed road maps, each with up to 5,000 nodes, 25,000
roads and 10 dispatch hubs, report per map how many nodes are reachable
from some hub and the sum of their shortest distances from the nearest
hub. Ranking is by CPU time, so the program is built for speed.

## How it runs

`python3 -P -s main.py` (Python 3.13, standard library only). It reads
the single file in `/input` (`MAKEFUN_INPUT_DIR` overrides the folder
for local grading) and writes the answer lines to `/output/<id>.out`
(`MAKEFUN_OUTPUT_DIR` likewise).

## Approach

- **Parse once, in C.** All integers come from `list(map(int,
  data.split()))` — measured faster than a comprehension, and parsing
  is the single biggest cost on large tests.
- **One Dijkstra per map**, seeded with every hub at distance 0, so
  each reachable node settles exactly once with its nearest-hub
  distance. The reachable count and distance sum accumulate as nodes
  settle; the search stops as soon as every node has settled.
- **Packed integers instead of tuples.** A map has at most 5,000 <
  8,192 nodes, so a road packs into `(weight << 13) | target` and a
  heap entry into `(distance << 13) | node`. Heap entries are pushed
  only when they improve a distance, and outdated entries are skipped
  by comparing against the settled distance. The heap functions come
  from `_heapq` (the C implementation) directly, because compiling
  the pure-Python `heapq.py` costs about 0.01 s per run on the
  grader's read-only filesystem.
- **Shape chosen by density.** Sparse maps (at most 3 roads per node)
  keep plain `(target, weight)` tuples, which benchmarked faster
  there; denser maps use packed roads. Extremely dense maps (more
  roads than 8 × nodes², so most roads duplicate another ordered
  pair) first collapse parallel roads to the cheapest per pair —
  worth it at 30 nodes / 25,000 roads, a loss at 300 nodes, hence
  the threshold.
- Adjacency is built by zipping strided slices of the flat integer
  list (`nums[pos:end:3]` and friends), which beat index arithmetic
  and also beat flat counting-sort arrays in local benchmarks.

Parallel roads, self-loops, zero-length roads and unreachable parts
need no special handling beyond the above.

## Local benchmarks

Measured on a slow shared VM with Python 3.12 (the grader runs
3.13), best of repeated runs, whole process including interpreter
start, cap is 0.75 s per test:

| case | time |
|---|---|
| kit `p1-practice` (20 maps) | ~83 ms |
| largest map 5,000 nodes / 25,000 roads / 10 hubs | ~60 ms |
| two near-largest maps (~49,000 roads) | ~89 ms |
| dense parallel 300 nodes / 25,000 roads | ~50 ms |
| dense parallel 30 nodes / 25,000 roads | ~45 ms |
| chain + shortcuts 4,000 nodes / 20,000 roads | ~51 ms |
| zero-weight 3,000 nodes / 20,000 roads | ~50 ms |
| 32 maps, ~64,000 roads | ~104 ms |

Variant comparison (in-process, summed best times over nine
synthetic cases shaped like the hidden tests): tuple edges +
`heapq.py` 274 ms → packed roads/heap 256 ms → plus zip-slice build
and single-compare relaxation 251 ms → plus dense dedup 248 ms →
final density hybrid 322 ms over the extended nine-case set
(including sparse and separate-parts cases). Flat counting-sort
arrays were consistently slower (up to ~20%) than list-of-lists
adjacency at these sizes.

Correctness: the three kit examples reproduce byte-identically
under grader-style invocation (`python3 -P -s main.py` with env
input/output dirs), and 67 brute-force-checked cases (random small
maps plus M = 0, all-hub, self-loop-only, all-zero, parallel-road
and unreachable-hub edges) match an independent O(N²) Dijkstra.

Built for [make.fun](https://make.fun) — see the badges above for the
bounty, current rank and reward.
