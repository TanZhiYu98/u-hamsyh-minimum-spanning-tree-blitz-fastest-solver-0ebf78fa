"""Stage 1 workload generator (throwaway scaffolding, never part of the entry).

Usage: python3.13 gen_cases.py OUTDIR
Writes OUTDIR/<id>.in for every Stage 1 workload. Seeded, so reruns are
byte-identical. Expected answers are NOT written here: run ref_kruskal.py and
xcheck_prim.py over the files and keep the answer only when both agree.

Shapes follow RULES.txt "The hidden tests" (lines 53-62) at or near the caps
(n <= 50,000, m <= 100,000).
"""
import os
import random
import sys

TOP = (1 << 62) - 1


def write(outdir, name, n, edges):
    path = os.path.join(outdir, name + ".in")
    lines = [f"{n} {len(edges)}"]
    lines.extend(f"{u} {v} {w}" for u, v, w in edges)
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(lines))
        f.write("\n")
    assert 1 <= n <= 50000 and len(edges) <= 100000, name


def random_tree(rng, verts):
    """Edges (a, b) of a random tree over the list `verts` (random attachment)."""
    order = verts[:]
    rng.shuffle(order)
    return [(order[i], order[rng.randrange(i)]) for i in range(1, len(order))]


def tree_path_max_closer(rng, n, tree_w_edges, extra, exact_frac):
    """Extra edges each >= max tree-path weight between their ends.

    Uses parent pointers + depth from a BFS over the tree; path max found by
    walking up (fine for generation, tree depth is moderate for random trees).
    """
    adj = [[] for _ in range(n)]
    for u, v, w in tree_w_edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    par = [-1] * n
    pw = [0] * n
    dep = [0] * n
    seen = [False] * n
    seen[0] = True
    stack = [0]
    while stack:
        x = stack.pop()
        for y, w in adj[x]:
            if not seen[y]:
                seen[y] = True
                par[y] = x
                pw[y] = w
                dep[y] = dep[x] + 1
                stack.append(y)
    out = []
    while len(out) < extra:
        a = rng.randrange(n)
        b = rng.randrange(n)
        if a == b:
            continue
        x, y, mx = a, b, 0
        while x != y:
            if dep[x] < dep[y]:
                x, y = y, x
            mx = max(mx, pw[x])
            x = par[x]
        if rng.random() < exact_frac:
            w = mx
        else:
            w = rng.randint(mx, max(mx, min(TOP, mx * 2 + 5)))
        out.append((a, b, w))
    return out


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    rng = random.Random(20261211)

    # S1 max-size sparse: random spanning tree + random extra edges, uniform weights.
    n = 50000
    e = [(a, b, rng.randrange(TOP + 1)) for a, b in random_tree(rng, list(range(n)))]
    while len(e) < 100000:
        e.append((rng.randrange(n), rng.randrange(n), rng.randrange(TOP + 1)))
    rng.shuffle(e)
    write(outdir, "s1-sparse-max", n, e)

    # S2a dense complete graph: K447 = 99,681 edges + 319 repeated pairs.
    # (n=50,000 with m=100,000 has average degree 4 and cannot be dense; the
    # hidden "dense" test is K390 + 2,000 repeats + 10 loops. K447 is the
    # densest complete graph under the edge cap.)
    n = 447
    e = [(u, v, rng.randrange(TOP + 1)) for u in range(n) for v in range(u + 1, n)]
    for _ in range(319):
        u, v, _w = e[rng.randrange(len(e))]
        e.append((v, u, rng.randrange(TOP + 1)))
    rng.shuffle(e)
    write(outdir, "s2a-dense-k447", n, e)

    # S2b dense core on max n: spanning tree over 50,000 vertices + 50,001
    # edges packed among a 320-vertex core (high degree there).
    n = 50000
    e = [(a, b, rng.randrange(TOP + 1)) for a, b in random_tree(rng, list(range(n)))]
    core = rng.sample(range(n), 320)
    while len(e) < 100000:
        e.append((rng.choice(core), rng.choice(core), rng.randrange(TOP + 1)))
    rng.shuffle(e)
    write(outdir, "s2b-dense-core", n, e)

    # S3 equal-weights stress: weights only 1, 2, 3; triangles/4-cycles sharing a weight.
    n = 50000
    e = [(a, b, rng.randint(1, 3)) for a, b in random_tree(rng, list(range(n)))]
    while len(e) < 99997:
        w = rng.randint(1, 3)
        a, b, c = rng.randrange(n), rng.randrange(n), rng.randrange(n)
        e.extend([(a, b, w), (b, c, w), (c, a, w)])
    while len(e) < 100000:
        e.append((rng.randrange(n), rng.randrange(n), rng.randint(1, 3)))
    rng.shuffle(e)
    write(outdir, "s3-ties-123", n, e)

    # S4a disconnected: two random components of 25,000, every vertex on an
    # edge; weights 1 to 19 digits, each length equally likely. Answer -1.
    n = 50000
    perm = list(range(n))
    rng.shuffle(perm)
    halves = [perm[:25000], perm[25000:]]

    def digits_w():
        k = rng.randint(1, 19)
        # cap at 2^62-1: 19-digit numbers reach 10^19-1 > 2^62 (spec: w < 2^62)
        return rng.randint(10 ** (k - 1) if k > 1 else 0, min(10 ** k - 1, TOP))

    e = []
    for h in halves:
        e.extend((a, b, digits_w()) for a, b in random_tree(rng, h))
    while len(e) < 100000:
        h = halves[rng.randrange(2)]
        e.append((rng.choice(h), rng.choice(h), digits_w()))
    rng.shuffle(e)
    write(outdir, "s4a-disc-two-halves", n, e)

    # S4b disconnected by one vertex: vertex x on no edge. Answer -1.
    n = 50000
    x = rng.randrange(n)
    rest = [v for v in range(n) if v != x]
    e = [(a, b, rng.randrange(TOP + 1)) for a, b in random_tree(rng, rest)]
    while len(e) < 100000:
        a, b = rng.choice(rest), rng.choice(rest)
        e.append((a, b, rng.randrange(TOP + 1)))
    rng.shuffle(e)
    write(outdir, "s4b-disc-one-vertex", n, e)

    # S5a chain: path through all 50,000 vertices in shuffled order, weights
    # rising along the path (worst case for a union-find without by-size and
    # for a naive find); half the lines written against the path; extra edges
    # each as heavy as the heaviest path edge between their ends (exactly that
    # heavy -> maximal ties with tree edges); the last line is a path edge.
    n = 50000
    path = list(range(n))
    rng.shuffle(path)
    pe = []
    for i in range(n - 1):
        a, b = path[i], path[i + 1]
        w = i * 1000 + rng.randrange(1000)
        pe.append((a, b, w) if i % 2 == 0 else (b, a, w))
    extra = []
    while len(extra) < 100000 - (n - 1):
        i, j = sorted(rng.sample(range(n), 2))
        mx = pe[j - 1][2]  # weights rise along the path
        w = mx if rng.random() < 0.5 else mx + rng.randrange(1, 10 ** 6)
        a, b = path[i], path[j]
        extra.append((a, b, w))
    last = pe.pop(rng.randrange(len(pe)))
    e = pe + extra
    rng.shuffle(e)
    e.append(last)
    write(outdir, "s5a-chain-rising", n, e)

    # S5b star: centre c joined to all 49,999 others; 50,001 edges between
    # other vertices, each >= heavier of its two ends' links (~30% exactly).
    n = 50000
    c = rng.randrange(n)
    link = {}
    e = []
    for v in range(n):
        if v != c:
            link[v] = rng.randrange(TOP // 2)
            e.append((c, v, link[v]) if v & 1 else (v, c, link[v]))
    others = [v for v in range(n) if v != c]
    while len(e) < 100000:
        a, b = rng.choice(others), rng.choice(others)
        mx = max(link[a], link[b])
        w = mx if rng.random() < 0.3 else rng.randint(mx, TOP)
        e.append((a, b, w))
    rng.shuffle(e)
    write(outdir, "s5b-star", n, e)

    # S5c zeros and giants: tree mostly weight 0, ~1/8 near 2^62, one exactly
    # 2^62-1; other edges >= closed tree path max, half exactly. Answer > 2^63.
    n = 30000
    tw = []
    for a, b in random_tree(rng, list(range(n))):
        w = 0 if rng.random() < 0.875 else TOP - rng.randrange(1 << 20)
        tw.append((a, b, w))
    a0, b0, _ = tw[1]
    tw[1] = (a0, b0, TOP)
    e = tw + tree_path_max_closer(rng, n, tw, 100000 - len(tw), 0.5)
    rng.shuffle(e)
    write(outdir, "s5c-zeros-giants", n, e)

    # S5d loops and repeated edges: random tree on 25,000; each tree edge
    # repeated 1-3 more times (same weight, +1, or heavier); loops weight
    # 0..1000; weights in [2^53, 2^54] where float64 loses odd integers.
    n = 25000
    lo, hi = 1 << 53, 1 << 54
    e = []
    for a, b in random_tree(rng, list(range(n))):
        w = rng.randint(lo, hi - 10 ** 6)
        group = [(a, b, w)]
        for _ in range(rng.randint(1, 3)):
            k = rng.randrange(3)
            group.append((b, a, w if k == 0 else w + 1 if k == 1 else w + rng.randint(2, 10 ** 6)))
        if rng.random() < 0.5:
            group.reverse()  # tree's own copy last in some groups
        e.extend(group)
    while len(e) < 100000:
        v = rng.randrange(n)
        e.append((v, v, rng.randint(0, 1000)))
    e = e[:100000]
    write(outdir, "s5d-loops-repeats", n, e)

    # Edge cases (small).
    write(outdir, "e1-one-vertex", 1, [])
    write(outdir, "e2-two-no-edges", 2, [])
    write(outdir, "e3-loops-only", 3, [(0, 0, 1), (1, 1, 2), (2, 2, 3)])
    write(outdir, "e4-one-vertex-loops", 1, [(0, 0, 7), (0, 0, TOP)])
    write(outdir, "e5-parallel", 3, [(0, 1, 9), (1, 0, 2), (0, 1, 2), (1, 2, TOP), (2, 1, TOP - 1), (2, 2, 0)])
    write(outdir, "e6-zero-weights", 4, [(0, 1, 0), (1, 2, 0), (2, 3, 0), (3, 0, 0)])


if __name__ == "__main__":
    main()
