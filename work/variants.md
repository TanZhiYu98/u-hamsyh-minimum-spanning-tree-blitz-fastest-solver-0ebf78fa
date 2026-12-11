# Variant shortlist (CPython 3.13, stdlib only)

Session anchor: `makefun anchor fb7806f7b80c715891e33e1a9104f3433e47fe35 round 34717847`

**Every number here is an estimate from per-operation costs in CPython, not a
measurement.** No Python run was permitted in this session (see
`baseline-bench.md`). Estimates assume m = 100,000 edges (300,000 numbers) on a
fast laptop; multiply by about 3 to 5 for the grader (RULES.txt: house Kruskal
"0.03 to 0.05 s ... on a fast laptop" vs 0.141 s/test on graders). Stage 2
Task 2 measures the shortlist and must replace these figures.

## Fixed costs every variant pays

| step | estimate | notes |
|---|---|---|
| interpreter start, no extra imports | the null entry, netted out | import only `os`/`sys` (loaded at start anyway); no `heapq`/`array` unless the variant needs it |
| `open(p,'rb').read()` of ~2.5 MB | ~1 ms | bytes, never text mode (decoding costs time) |
| `gc.disable()` | saves GC passes while large lists are built | `gc` is a builtin module and costs almost nothing to import |

## Input parsing variants

| id | method | est. ms | verdict |
|---|---|---|---|
| P1 | `vals = list(map(int, data.split()))`, then `U = vals[2::3]; V = vals[3::3]; W = vals[4::3]` | split ~12 + int ~18 + slices ~2 ≈ **32** | **first choice**: all of it runs in C, one pass |
| P2 | `tok = data.split(); U = list(map(int, tok[2::3]))` … three maps | ≈ same as P1, one less big int list | tie with P1; measure both |
| P3 | per-line `readline().split()` + `int()` in a Python loop (= ref_kruskal.py) | ~70–90 | rejected: a Python-level loop over m |
| P4 | hand-written byte scanner (loop over bytes accumulating digits) | ~150+ | rejected: 2.5 M Python iterations |
| P5 | `array('q')` / `struct` | n/a | rejected: neither parses decimal text, so P1 runs first anyway and the array is just an extra copy |
| P6 | keep weights as bytes, sort by `(len, bytes)` (no leading zeros, so this matches numeric order) | saves ~6 ms int parsing on W, but bytes/tuple compares in the sort cost more | rejected unless measured otherwise |

## MST variants

| id | algorithm | est. ms after parse (laptop) | risk |
|---|---|---|---|
| K1 | Kruskal, list of `(w,u,v)` tuples, `.sort()`, union-find (= reference) | tuples ~20 + sort ~70 (tuple compare) + UF loop ~40 ≈ **130** | none; it is the bar |
| **K2** | Kruskal, **packed int key** `w << 17 \| i` (i < 2^17 = 131,072 > 100,000), `keys.sort()`, then UF loop `i = k & MASK; u = U[i]; v = V[i]`, sum `k >> 17` | keys via `map` ~8 + sort ~30 + UF loop ~35 ≈ **75** | ties order by edge index: deterministic, and any tie order gives the same total |
| K3 | Kruskal, `order = sorted(range(m), key=W.__getitem__)` (parallel arrays) | key calls ~8 + sort ~30 + loop ~35 ≈ **75** | twin of K2; measure both |
| K4 | Kruskal over `heapify(keys)` + `heappop` until n−1 joins (partial sort) | heapify ~5 + pops × ~1 µs | **rejected for hidden "dense"**: "every edge of one vertex is among the heaviest 1%", so ~99% of edges are popped. Slower than K2 there |
| D1 | dense Prim on an n×n min-weight matrix, `dist = list(map(min, dist, row))` per step (C-level), `min(range(n), key=dist.__getitem__)` | matrix fill: Python loop over m ~15 + n² C work (390² ≈ 152k) ~5 ≈ **25** for K390 | only when n is small and m ≥ n²/8. Memory n² ints: cap at n ≤ 1,500 |
| H1 | Prim, binary heap (`heapq`), adjacency lists | adjacency build (2m appends in Python) ~30 + ≤2m pushes/pops ~120 ≈ **150** | rejected: slower than K1 |
| B1 | Boruvka | log₂ n ≈ 16 passes, each a Python loop over the surviving edges ≈ **200+** | rejected |

## Union-find inner loop (K2/K3)

- `parent` list, **path halving** `while p[x] != x: p[x] = p[p[x]]; x = p[x]`
  written inline in the loop body (no function call), union by size, or by
  attaching the smaller root index. RULES.txt lists "a recursive find with no
  union by size, which runs past Python's recursion limit on a long chain" as a
  known failure. Iterative find + union by size avoids both.
- Early exit once `joined == n - 1`. On chain/star/zeros-giants every non-tree
  edge is ≥ the tree path it closes, so the loop stops after ≈ n−1 + ties edges.
  Dense and disconnected cases scan everything.
- Skip loops implicitly (find(u) == find(v)). No pre-filter pass.
- Precheck before sorting: `m < n - 1` → `-1` (read from the header only). The
  ex6 two-vertex case and any graph too sparse to connect take this path.

## Recommended first choice

**P1 parsing + K2 packed-key Kruskal + inline path-halving UF + early exit + `gc.disable()`,
with a D1 dense-Prim dispatch when `n ≤ 1500 and m * 8 >= n * n`.**

Why: K2 does everything except the UF loop in C (`map`, `sort` on one int list),
and the UF loop is the same Python loop every Kruskal pays. D1 removes both the
sort and the per-edge UF work on the dense case. The hidden dense test is exactly
the shape where K2's early exit fails.

## Measurements that would overturn it

1. **K3 beats K2** by ≥ 5% total CPU over the 8 stand-ins → switch to K3. Packing
   creates 100k 3-digit ints, and `sort` on multi-digit ints falls back from the
   fast single-digit compare.
2. **D1 not ≥ 15% faster than K2 on s2a-dense-k447** → drop D1 (less code, less risk).
3. **P2 beats P1** → switch parsing (expected to be within noise).
4. Any variant that fails a correctness check is out, whatever its speed.
