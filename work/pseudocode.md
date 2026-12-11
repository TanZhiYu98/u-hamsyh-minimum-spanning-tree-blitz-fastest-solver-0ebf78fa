# MST Blitz Solver Implementation Plan

Session anchor: `makefun anchor fb7806f7b80c715891e33e1a9104f3433e47fe35 round 34717847`

> **For agentic workers (Codex, Stage 2):** run this as **one pass + one fix pass**.
> Pass 1: do Tasks 0–4 in order. Each task's checks must be green before the
> next task starts. Fix pass: after Task 4, rerun every verification command
> once, fix what fails, and rerun. **Do not commit or push.** The coordinator
> owns git. Where the template says "Commit", append the bench/test output to
> `work/bench-log.md` instead. Steps use `- [ ]`.

**Goal:** `main.py` at repo root reads one graph from `/input/<id>.in` and
writes the exact MST weight (or `-1`) to `/output/<id>.out`, using the least
CPU time possible in CPython 3.13.

**Architecture:** Read the whole file as bytes, `split()`, `map(int)`, and
slice into parallel lists U/V/W. Dense graphs (`n ≤ 1500 and 8*m ≥ n*n`) go to
an O(n²) Prim whose inner step runs in C (`map(min, …)`). Everything else uses
Kruskal on one sorted list of packed int keys `w << 17 | i`, with an inline
path-halving union-find and an early exit at n−1 joins.

**Tech Stack:** Python 3.13 stdlib only (`os`, `sys`, `gc`). Local interpreter
`/home/hatch/workspace/python313/python/bin/python3.13` (3.13.18, verified by
probe). The grader runs `python3.13` = 3.13.17 (RULES.txt).

**Spec:** `kit/RULES.txt` (the decisive one: "Where the brief leaves a
choice", "The hidden tests", "How cpu_us is measured") plus
`work/target-brief.md` and `work/variants.md`.

## Global Constraints

- Entry: `main.py` at repo root. RULES.txt: "Your program is main.py at the root of your repository, run by Python 3.13 with the standard library only and no network."
- I/O: RULES.txt: "it reads that test's graph from /input/<id>.in (the only file in /input) and writes its answer to /output/<id>.out". stdin closed, stdout not read.
- Format: "The first line is n and m; then exactly m lines, each u, v and w. Numbers are plain decimal … separated by one space, and every line, the last included, ends with LF." 1 ≤ n ≤ 50,000; 0 ≤ m ≤ 100,000; 0 ≤ w < 2^62.
- Output: one line, the exact integer or `-1`, then `\n`. "A graph of one vertex is connected; its answer is 0." The answer can exceed 2^63 (about 9.1 × 10^22). Use Python int, never float.
- Determinism: "Each entry is run twice, and both runs must write the same answer." No clock, no randomness, no hash-order dependence.
- Resources: 1 CPU, 1024 MB, ≤ 64 processes. No threads or subprocesses (the competition.yaml wall/CPU ratio rule refuses a time to entries that idle off-CPU).
- Repo ≤ 1 MiB. Keep `LICENSE` (MIT) and `.makefun/owner.json` = `{"wallet":"GjPMN4UCPJDhZGgyfNcPXiasX2NoUPisVTzHJ1aVqWki"}` exactly as committed. Never delete or rewrite them.
- `work/` is build scaffolding: never imported by `main.py`. `work/cases/` and `work/answers/` are generated (~30 MB) and must stay out of git (`work/.gitignore`).
- `main.py` may take optional `argv[1]` = input dir and `argv[2]` = output dir (default `/input`, `/output`). This is only for local benching (`bench.py --style dir`). The grader passes no args.

## Timing targets (exact)

**Reference command** (the house reference's stand-in, a THROWAWAY file in work/):
`python3.13 work/ref_kruskal.py IN_PATH OUT_PATH`, timed by
`python3.13 work/bench.py --py $PY --solver work/ref_kruskal.py --cases DIR --answers ANS --reps 5`.
The entry is timed by
`python3.13 work/bench.py --py $PY --solver main.py --style dir --cases DIR --answers ANS --reps 5`
**in the same session as the reference**, so the two runs are comparable.

**Required workloads** (Task 0 generates them, `work/gen_cases.py`):
kit `ex1-brief ex2-brief ex3-brief ex4-one-vertex ex5-edges ex6-no-edges p1-practice`;
generated `s1-sparse-max s2a-dense-k447 s2b-dense-core s3-ties-123 s4a-disc-two-halves s4b-disc-one-vertex s5a-chain-rising s5b-star s5c-zeros-giants s5d-loops-repeats e1…e6`.
The eight hidden-shape stand-ins are `s2a s3 s5a s5b s4b s5d s5c s4a`.

**Thresholds. Which apply per case and which to an aggregate:**

| # | threshold | scope |
|---|---|---|
| T1 | wall_max ≤ 525 ms (½ of the 1.05 s floor cap) on every generated case, and on p1-practice ≤ 750 ms (½ of 1.5 s); every kit example ≤ 500 ms | **per case, independent**. The grader enforces each hidden cap (1.05–1.28 s) on its own; the 9.45 s total is only their sum, not a pool |
| T2 | CPU net of null ≤ ref_kruskal's CPU net of null | **per case**, every generated case + p1-practice |
| T3 | Σ CPU net of null over the 8 hidden-shape stand-ins ≤ 0.5 × the same Σ for ref_kruskal | **named aggregate "HIDDEN8"**, the stand-in for the ranked metric (CPU summed over the 8 hidden tests) |
| T4 | no single hidden-shape stand-in above 0.7 × ref's CPU on that case | per case |
| T5 | PASS on every case, two runs byte-identical | per case (gate) |

T1 and T5 are hard gates that come from the rules. T2 is the house-baseline
floor. T3/T4 are our competitive targets (chosen by judgment, there's no
leaderboard). **Absolute ms for T2–T4 don't exist yet.** Task 0 measures them
and writes them into `work/baseline-bench.md`. Copy them into
`work/bench-log.md` as "BAR: p1-practice ≤ X ms CPU, s1-sparse-max ≤ Y ms
CPU, HIDDEN8 ≤ Z ms CPU", where X and Y = ref's per-case CPU net of null
and Z = 0.5 × ref's HIDDEN8.

## Review Focus

1. Weights in [2^53, 2^54] and totals past 2^63 (s5d, s5c, ex5): any float or 64-bit truncation gives a wrong answer. Expect an exact int. Pinned by `test_big_weights_exact` (Task 1).
2. A vertex on no edge, with otherwise plenty of edges (s4b), and `n=1` with loops only (e4): expect `-1` and `0`. Pinned by `test_edge_cases` (Task 1).
3. Header-only files (`m = 0`): `data.split()` has 2 tokens. Expect `0` for n=1 and `-1` for n≥2, with no IndexError. Pinned by `test_edge_cases` (Task 1).
4. Dense path vs Kruskal path disagreeing: parallel edges (keep the min), loops (skip), disconnected dense graphs (`-1`). Pinned by `test_paths_agree` (Task 3).
5. The last edge line being the only bridge (hidden chain test): the parse must not drop the final line. Pinned by `test_last_line_bridge` (Task 1).

---

### Task 0: Workloads, answers and the reference bar

**Files:**
- Use (exist, untested): `work/gen_cases.py`, `work/ref_kruskal.py`, `work/xcheck_prim.py`, `work/bench.py`
- Create: `work/.gitignore` (contents: `cases/`, `answers/`), `work/bench-log.md`
- Modify: `work/baseline-bench.md` (fill "Measured results")

**Interfaces:**
- Produces: `work/cases/<id>.in` (16 generated: 10 large `s*` + 6 small `e*`), `work/answers/<id>.out`, and the BAR line in `work/bench-log.md`.

- [ ] **Step 1:** `$PY work/gen_cases.py work/cases`, then check each case's line count is `m+1` (`wc -l`) and that n and m are within the caps. If the generator fails, fix it here. It has never been run.
- [ ] **Step 2:** For every `work/cases/*.in`: write `work/answers/<id>.out` with `ref_kruskal.py`, and compare with `xcheck_prim.py`. Expected: no `DISAGREE`. Hand-check the edge cases: e1 `0`, e2 `-1`, e3 `-1`, e4 `0`, e5 `4611686018427387904`, e6 `0`; s4a and s4b `-1`.
- [ ] **Step 3:** Run ref on the kit (`--cases kit/examples/input --answers kit/examples/reference`) → 7 PASS, with p1-practice = `16852277187083699135348`.
- [ ] **Step 4:** Run ref on `work/cases`, paste both tables verbatim into `work/baseline-bench.md`, and write the BAR line into `work/bench-log.md`.

### Task 1: `main.py`: I/O, parse, packed-key Kruskal

**Files:**
- Create: `main.py`, `work/test_main.py` (stdlib `unittest`; runs `main.py` as a subprocess and imports it via `importlib` from the repo root)

**Interfaces:**
- Produces in `main.py`:
  - `solve(data: bytes) -> int`: parses and dispatches, returns the answer.
  - `kruskal(n: int, m: int, U: list[int], V: list[int], W: list[int]) -> int`
  - `main() -> None`: `ind = argv[1] if given else "/input"`, `outd = argv[2] if given else "/output"`; `name = os.listdir(ind)[0]`; `id = name[:-3]`; reads bytes, writes `f"{ans}\n"` to `outd/id.out`. Runs only under `if __name__ == "__main__":`.

- [ ] **Step 1: Write the failing tests** in `work/test_main.py`:
  - `test_kit_examples`: for each kit case, run `main.py IN_DIR OUT_DIR` with only that `.in` in `IN_DIR`, and assert the output equals `kit/examples/reference/<id>.out` after stripping.
  - `test_generated`: the same over `work/cases` vs `work/answers`.
  - `test_edge_cases`: `solve(b"1 0\n") == 0`, `solve(b"2 0\n") == -1`, `solve(b"3 3\n0 0 1\n1 1 2\n2 2 3\n") == -1`, `solve(b"1 2\n0 0 7\n0 0 4611686018427387903\n") == 0`, `solve(b"3 6\n0 1 9\n1 0 2\n0 1 2\n1 2 4611686018427387903\n2 1 4611686018427387902\n2 2 0\n") == 4611686018427387904`.
  - `test_big_weights_exact`: `solve(b"3 2\n0 1 9007199254740993\n1 2 4611686018427387903\n") == 9007199254740993 + 4611686018427387903`.
  - `test_last_line_bridge`: `solve(b"3 3\n0 1 5\n0 1 6\n1 2 7\n") == 12`.
  - `test_deterministic`: two subprocess runs on `s1-sparse-max` give byte-identical output.
- [ ] **Step 2:** Run `$PY -m unittest work/test_main.py -v`. Expected: FAIL/ERROR (no main.py).
- [ ] **Step 3: Implement.** `gc.disable()` first. Parse: `vals = list(map(int, data.split()))`, `n, m = vals[0], vals[1]`; if `n == 1` → 0; if `m < n - 1` → -1 (before any other work). `U = vals[2::3]`, `V = vals[3::3]`, `W = vals[4::3]`. `kruskal` (the sorted key decides the edge order, so the algorithm is pinned here):
  ```
  keys = list(map(or_, map(lshift, W, repeat(17)), range(m)))  # operator/itertools, or a listcomp if faster
  keys.sort()
  parent = list(range(n)); size = [1]*n (or union by index); need = n - 1; total = 0
  for k in keys:
      i = k & 0x1FFFF
      a = U[i]; inline path-halving find(a)
      b = V[i]; inline path-halving find(b)
      if a != b: union by size; total += k >> 17; need -= 1; if need == 0: break
  return total if need == 0 else -1
  ```
  Imports allowed: `os`, `sys`, `gc`, and `operator`/`itertools` only if Task 2 shows they pay for their import time.
- [ ] **Step 4:** Rerun the tests. Expected: all PASS.
- [ ] **Step 5:** Bench `main.py` on kit + `work/cases` (the commands under Timing targets) and append the tables to `work/bench-log.md`. Check T1, T2, T5 now (**early hot-path checkpoint**: p1-practice and s1-sparse-max CPU net of null must already be ≤ ref's X and Y. If not, stop and profile with `$PY -X importtime` / `cProfile` before Task 2).

### Task 2: Measure the shortlist, pick the hot path

**Files:**
- Create: `work/probes/` with one file per variant, each `solve(data) -> int`: `k2_packed.py` (= Task 1), `k3_index_sort.py` (`sorted(range(m), key=W.__getitem__)`), `p2_three_maps.py` (P2 parse + K2). Plus `work/probe_bench.py`, which times each variant's `solve` in-process over the cases (best of 7, `time.process_time`) and checks it against `work/answers`.

**Interfaces:** Consumes `solve`/`kruskal` from Task 1. Produces the decision, recorded in `work/bench-log.md`.

- [ ] **Step 1:** Run `probe_bench.py` and paste the table.
- [ ] **Step 2:** Apply the overturn rules in `work/variants.md` ("Measurements that would overturn it", items 1 and 3). If K3 or P2 wins HIDDEN8 by ≥ 5%, port it into `main.py`.
- [ ] **Step 3:** Rerun `work/test_main.py` (all PASS) and the main.py bench. Expected: T1–T5 met, or the gaps recorded honestly with numbers.

### Task 3: Dense-graph Prim dispatch (keep only if it wins)

**Files:** Modify `main.py`; add tests to `work/test_main.py`.

**Interfaces:** Produces `dense_prim(n: int, m: int, U, V, W) -> int`. `solve` calls it when `n <= 1500 and 8 * m >= n * n`, else `kruskal`.

- [ ] **Step 1: Failing test** `test_paths_agree`: for every case in `work/cases` with n ≤ 1500, plus the 5 hand cases in `test_edge_cases`, plus `b"4 3\n0 1 1\n0 1 0\n2 3 5\n"` (dense-ish and disconnected → -1): `dense_prim(...) == kruskal(...) == expected`.
- [ ] **Step 2:** Run it. Expected: FAIL (no `dense_prim`).
- [ ] **Step 3: Implement** (the C-level step isn't fixed by the signature, so here it is):
  ```
  INF = 1 << 62                         # > any weight (w < 2^62)
  mat = [[INF]*n for _ in range(n)]     # fill: skip u == v; keep min over parallel edges, both [u][v] and [v][u]
  rem = list(range(1, n)); dist = mat[0][1:]; total = 0
  while rem:
      j = min(range(len(rem)), key=dist.__getitem__); d = dist[j]
      if d == INF: return -1
      total += d; x = rem[j]
      rem[j] = rem[-1]; rem.pop(); dist[j] = dist[-1]; dist.pop()   # swap-remove keeps rem/dist aligned
      row = mat[x]; dist = list(map(min, dist, map(row.__getitem__, rem)))
  return total
  ```
- [ ] **Step 4:** Tests PASS. Bench s2a-dense-k447: keep D1 only if its CPU net of null is ≥ 15% below K2's (variants.md, overturn rule 2). Otherwise delete `dense_prim` and its dispatch, and record why.

### Task 4: Repo deliverables and grade-local

**Files:** Create `README.md`. Keep `LICENSE` and `.makefun/owner.json` unchanged.

- [ ] **Step 1:** README.md carries the three live badges as images, each linking to a make.fun page (RULES.txt, check `repo_readme`):
  `https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg`,
  `https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/TanZhiYu98/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg`,
  `…/TanZhiYu98/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg`.
  Take the link targets and the rest of the text from the requirements' `how_to_submit.readme_template` (the template text wasn't read in Stage 1, so the exact link page is UNVERIFIED). Same owner/repo form as the Tiny LIS / Tiny RLE builds. Leave no `{owner}` placeholders. Add one paragraph on the algorithm.
- [ ] **Step 2:** `cat .makefun/owner.json` matches the Global Constraints value byte-for-byte; `LICENSE` is unchanged (`git diff --stat` shows neither).
- [ ] **Step 3:** From `kit/`: `node cli/makefun.mjs grade-local --kit . --bot ../repo --driver docker`. Expected: all 7 cases passed and no `wall_budget_over_half` flag. Paste the output into `work/bench-log.md`.
- [ ] **Step 4:** `du -sh --exclude=.git --exclude=work/cases --exclude=work/answers .` < 1 MiB.

### Fix pass

- [ ] Rerun `work/test_main.py`, both bench commands (ref and main.py, same session) and grade-local. Fix every failure once and rerun. Record the final T1–T5 table in `work/bench-log.md`, with every target marked met or missed and its numbers.
