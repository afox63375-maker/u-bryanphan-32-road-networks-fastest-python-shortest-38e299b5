"""Fastest multi-hub shortest paths over up to 32 road maps.

Reads the single input file in MAKEFUN_INPUT_DIR (default /input) and
writes one answer line per map to the matching stem in
MAKEFUN_OUTPUT_DIR (default /output): "<reachable> <sum of distances>",
where distances are from the nearest hub. Ranking is CPU time, so the
hot paths avoid tuple churn and pure-Python module imports:

- Every integer is parsed in one C-level pass (map(int, data.split())).
- Roads are packed into single ints, (weight << 13) | target, since a
  map has at most 5000 < 8192 nodes; sparse maps (at most 3 roads per
  node) keep plain (target, weight) tuples instead, which benchmarked
  faster there. Extremely dense maps (more roads than 8 * nodes^2, so
  most roads duplicate another pair) first collapse parallel roads to
  the cheapest one per ordered pair.
- One Dijkstra per map, seeded with all hubs at distance 0. Heap
  entries are packed ints too, (distance << 13) | node, pushed only
  when they improve a distance; the C implementation in _heapq is
  imported directly because compiling heapq.py costs ~0.01s per run
  on the grader's read-only filesystem. Reachable count and distance
  sum accumulate as nodes settle, and the search stops early once
  every node has settled.
"""

import os
from _heapq import heapify, heappop, heappush

INF = 1 << 62  # larger than any real distance (sums stay below 2^53)


def solve_map(nums, pos):
    """Solve one map starting at nums[pos]; return (answer_line, next_pos)."""
    n = nums[pos]
    m = nums[pos + 1]
    s = nums[pos + 2]
    pos += 3
    hubs = nums[pos:pos + s]
    pos += s
    end = pos + 3 * m

    # Build the adjacency list. Slicing the flat int list with a stride
    # and zipping the three columns beat index arithmetic in benchmarks.
    adj = [[] for _ in range(n)]
    starts = nums[pos:end:3]
    targets = nums[pos + 1:end:3]
    weights = nums[pos + 2:end:3]
    tuple_edges = m <= 3 * n
    if m > 8 * n * n:
        # So many parallel roads that keeping only the cheapest road
        # per ordered pair pays for the dictionary pass.
        cheapest = {}
        for u, v, w in zip(starts, targets, weights):
            pair = (u << 13) | v
            known = cheapest.get(pair)
            if known is None or w < known:
                cheapest[pair] = w
        for pair, w in cheapest.items():
            adj[pair >> 13].append((w << 13) | (pair & 8191))
        tuple_edges = False
    elif tuple_edges:
        for u, v, w in zip(starts, targets, weights):
            adj[u].append((v, w))
    else:
        for u, v, w in zip(starts, targets, weights):
            adj[u].append((w << 13) | v)

    dist = [INF] * n
    heap = list(hubs)  # a hub's packed key at distance 0 is its index
    heapify(heap)
    for h in hubs:
        dist[h] = 0

    reachable = 0
    total = 0
    push = heappush
    pop = heappop
    if tuple_edges:
        while heap:
            key = pop(heap)
            u = key & 8191
            d = key >> 13
            if d != dist[u]:
                continue  # outdated entry; u already settled cheaper
            reachable += 1
            total += d
            if reachable == n:
                break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
    else:
        while heap:
            key = pop(heap)
            u = key & 8191
            d = key >> 13
            if d != dist[u]:
                continue
            reachable += 1
            total += d
            if reachable == n:
                break
            for road in adj[u]:
                nd = d + (road >> 13)
                v = road & 8191
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)

    return f"{reachable} {total}", end


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    pos = 1
    lines = []
    for _ in range(nums[0]):
        line, pos = solve_map(nums, pos)
        lines.append(line)

    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
