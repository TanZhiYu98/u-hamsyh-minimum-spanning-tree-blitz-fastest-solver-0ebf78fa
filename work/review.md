# Pre-submit review: MST Blitz entry (`main.py` at `252357e`)

Session anchor: `makefun anchor fb7806f7b80c715891e33e1a9104f3433e47fe35 round 34717847`

Reviewer: Claude (Opus 5.5). Date: 2026-12-11. Scope: review only. I made no edits to `main.py` and made no commits.

**Verdict: no must-fix.** The entry is correct on every rule and probe I ran. The fix pass can go ahead as-is. It has one measured speed candidate (F) and a few hygiene notes.

## Setup and commands (all executed in this session)

- `PY=/home/hatch/workspace/python313/python/bin/python3.13` (3.13.18). Scratch scripts and data are outside the repo, in `/home/hatch/workspace/mst-review-scratch/` (`fuzz.py`, `gen_hidden.py`, `phase.py`, `probe_exit/`, `hcases/`, `hans/`, `*bench*.txt`).
- Machine load was 0.62–0.71 during the timing runs.
- Housekeeping: my in-process import of `main.py` (via `fuzz.py`) wrote an untracked `repo/__pycache__/` at 03:18:08 UTC. I removed it afterwards (see D). `git status` is clean apart from this file.

---

## 1. Correctness against RULES.txt

Every rule maps to a line in `main.py`:

| Rule (RULES.txt) | Implemented at | Verified by |
|---|---|---|
| Read `/input/<id>.in`, the only file there; write `/output/<id>.out`; stdin/stdout unused | `main.py:78-86` (`listdir(...)[0]` at :82, binary read at :83-84, `name[:-3] + '.out'` at :85, `f'{answer}\n'` at :86) | All 23 kit+generated cases run twice each with `env -i $PY main.py`, no args, real `/input`/`/output` (command below). 23/23 byte-identical to the expected files, and run 1 == run 2 on every case. `/input` and `/output` were empty afterwards. |
| First line `n m`, then m lines `u v w` | `:59-60` (whole-file `split()` + `int`), `:65` (stride-3 slices) | The format is guaranteed exact (LF-terminated, single spaces), so token stride 3 is safe |
| n = 1 → 0 (even with loops) | `:61-62` | fuzz `n1-loops`, test `e4-one-vertex-loops` |
| m = 0 / too few edges → -1 | `:63-64` | `ex6-no-edges`, `e2-two-no-edges`, fuzz `n2-m0` |
| Loops never enter the tree | Kruskal `:18-19` (both finds equal); dense `:36` (`u != v`) | fuzz `loopy`, `n2-loop-only`, `n3-loops-cover-all` (loops make every vertex an endpoint, so the `:69-72` shortcut passes and Kruskal still returns -1) |
| Parallel edges, any order | Kruskal by sort `:7`; dense keeps the min `:36-38` | fuzz `n2-parallel`, `dense` shape with repeats |
| Equal weights (many MSTs, same total) | stable index sort `:7`; any tie order gives the same total | fuzz `eq`/`zero`/`small` weight classes; `s3-ties-123`, `h2-ties` |
| 0 ≤ w ≤ 2^62−1, exact | `int` parse `:59`; dense sentinel `1 << 62` (`:32`) is strictly above the max weight | fuzz `top`, `big`, `f53` (2^53..2^54) classes; `ex5-edges`, `e5-parallel` |
| Answer can exceed 2^63, written in full | Python int sums `:24`, `:48`; `f'{answer}'` at `:86` | `h7-zeros-giants` = 12041110779170907586981, `s5c`, `p1-practice` |
| Disconnected → -1 | Kruskal falls through to `:28`; isolated-vertex shortcut `:69-72`; dense `:46-47` | `s4a`, `s4b`, `h5`, `h8`, fuzz `twocomp`, `isolated` |
| No recursion-depth failure on long chains | iterative path halving `:14-17` | `test_long_descending_root_chain`, `s5a`, `h3-chain` |

**Finding A (note). Correctness: no defect found.**
- Differential fuzz (`$PY -I fuzz.py <repo>`): 4,208 graphs, **0 mismatches**. The oracle is an independent dict-dedup + heap Prim + component count.
  - Shapes: star, chain, dense (complete plus repeats), two components, isolated vertex (with and without a self-loop on it), loop-heavy, random.
  - Weight classes: all-zero, all-equal, all-(2^62−1), {0..3}, near-2^62, uniform, 2^53..2^54.
  - n ∈ {1..60}, both edge directions mixed.
  - 200 more graphs at n ≤ 300 straddle the dense dispatch line `n*n <= 8*m` (`:66`) at m = ⌊n²/8⌋ ± 1, so both paths were exercised.
- Existing suite: `PYTHONDONTWRITEBYTECODE=1 $PY -B -m unittest work/test_main.py -v` gave **6/6 OK** (18.3 s).
- Peak memory, via a `wait4` `ru_maxrss` wrapper: 44.3 MB (`s5b-star`), 40.3 MB (`s2a-dense-k447`), 33.2 MB (`h1-dense`), against the 1024 MB limit.
- I could not construct a case that breaks `main.py`.

I/O command used (per case, from a zsh loop):
```
cp CASE /input/ID.in
env -i $PY repo/main.py   # twice; each output moved aside, then compared with cmp
rm -f /input/ID.in
```

## 2. Determinism and the env fallback

**Finding B (note). Deterministic. The env fallback is safe for every grader launch path.**
- No clock, randomness, hashing order or subprocess. Imports are `gc`, `os` and `sys` only (`main.py:1-3`).
- The one `set` (`:69-71`) is used only for `len()`, so its order never matters.
- `os.listdir()[0]` (`:82`) reads a directory that holds exactly one file, so listing order cannot matter.
- Precedence (`:78-81`): non-empty `argv[1:3]`, then `MAKEFUN_INPUT_DIR`/`MAKEFUN_OUTPUT_DIR`, then `/input`/`/output`.
  - Probe with argv=A and env=B: wrote A's answer (`5`) and left B untouched.
  - Probe with env-only B: wrote `9`.
  - Clean environment (`env -i`), no args: the 23-case run above.
- The kit's own Python starter uses the same fallback (`kit/cli/makefun.mjs:257165-257166`, `os.environ.get('MAKEFUN_INPUT_DIR', '/input')`). The process driver exports these variables (`kit/cli/makefun.mjs:43590-43591`).
- Two inputs crash, and no grader produces either:
  - Exactly **one** argv argument: `ValueError: not enough values to unpack (expected 2, got 1)`, from the tuple unpack at `:78`.
  - `MAKEFUN_INPUT_DIR` set but **empty**: `FileNotFoundError: ''`.

  No change is needed. If the fix pass touches `main()` anyway, `sys.argv[1:3]` could require `len == 2`. This is optional.

**Finding C (note).** `name[:-3]` (`:85`) assumes the `.in` suffix, and `listdir()[0]` assumes no other entries. Both are guaranteed by RULES ("/input/<id>.in (the only file in /input)"). No action.

**Finding D (note, repo hygiene, not the entry).** `work/test_main.py:15` puts the repo root on `sys.path` and then imports `main`. Running the suite without `-B` therefore writes `repo/__pycache__/main.cpython-313.pyc`. That path is not gitignored: the only `.gitignore` is `work/.gitignore` = `cases/ answers/`. A `git add -A` in the fix pass would commit a `.pyc`. Grading is unaffected (the script is run as source; size is trivial). The coordinator or Codex should add a root `.gitignore` with `__pycache__/`, or always run the tests with `-B`. I created one such directory in this review and deleted it.

## 3. Adversarial edge cases

Covered under A. These are the shapes from the brief, each run through `solve`:

| Shape | Result |
|---|---|
| Star | correct, both directions of each centre link |
| Chain | correct, shuffled order, both directions |
| Dense core | correct |
| All-zero weights | correct |
| All-equal weights | correct |
| One vertex with loops only | correct (n = 1 → 0; n = 2 with only loops → -1) |
| Two components, one a single isolated vertex | correct (with and without a loop on that vertex) |

**No failing input found.** The one subtle path is a graph whose loops make every vertex an endpoint while it is still disconnected (`3 4 / 0 0 1 / 1 1 1 / 2 2 1 / 0 1 1`). It correctly returns -1: the `:69-72` shortcut passes and `kruskal` falls through to `:28`.

## 4. Speed

### Is the T3/T4 miss a real risk against the house? Measured at the hidden sizes.

The bench-log stand-ins are m = 100,000 each (800,000 edges in total). The hidden tests total **517,978 edges** (RULES.txt). That makes the logged 1,164.37 ms an over-size figure, not comparable to the house's 1.13 s.

I generated eight stand-ins at the exact published n/m (`$PY -I gen_hidden.py hcases`):

| Case | n | m |
|---|---:|---:|
| h1 dense | 390 | 77,865 |
| h2 ties | 27,720 | 87,120 |
| h3 chain | 49,800 | 59,000 |
| h4 star | 39,600 | 58,079 |
| h5 disc-one | 21,120 | 60,720 |
| h6 loops/repeats | 17,160 | 55,474 |
| h7 zeros/giants | 21,120 | 60,720 |
| h8 disc-two | 49,800 | 59,000 |
| **Total** | | **517,978** |

- Shapes follow RULES' descriptions, approximately.
- All 8 answers agree between `ref_kruskal.py` and `xcheck_prim.py`.
- h7 = 12041110779170907586981 (> 2^63). h5 and h8 = -1.

Commands:
```
bench.py --py $PY --solver main.py --style dir --cases hcases --answers hans --reps 7
bench.py ... --solver work/ref_kruskal.py ...
bench.py ... --solver work/ref_fast.py ...
```
Output is in `hbench.txt`, `hbench2.txt`, `exitbench21.txt`. Net = cpu_med − that run's null cpu_med, in ms.

| Solver (run) | h1 | h2 | h3 | h4 | h5 | h6 | h7 | h8 | **Σ HIDDEN8** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| main.py (hbench2 r1) | 74.1 | 90.0 | 107.4 | 107.3 | 47.2 | 87.4 | 97.5 | 133.9 | **744.8** |
| ref_kruskal (hbench2, same session) | 151.8 | 157.3 | 127.8 | 147.8 | 134.7 | 114.0 | 127.1 | 130.3 | **1090.8** |
| main.py (hbench2 r2) | 74.5 | 88.8 | 106.5 | 100.7 | 47.5 | 97.1 | 95.2 | 119.0 | **729.3** |
| ref_kruskal (hbench, earlier session) | 143.7 | 169.6 | 124.6 | 122.7 | 124.2 | 105.9 | 125.3 | 133.5 | **1049.5** |
| ref_fast (hbench, earlier session) | 131.1 | 140.6 | 113.0 | 116.7 | 112.2 | 95.3 | 114.3 | 114.8 | **938.0** |
| main.py, 21 reps (exitbench21 r1 / r2) | | | | | | | | | **690.0 / 678.7** |

**Finding E (note). Verdict: the T3/T4 miss comes from the stretch bars. Against the house it is not a correctness risk or a placement-floor risk.**

1. **Paired ratio at the hidden size.** The entry runs at **0.67–0.68×** ref_kruskal: 744.8 and 729.3 against 1090.8 in the same session. That is a 32–33% CPU cut.
2. **Calibration.** ref_kruskal's local hidden-size total (1,049.5–1,090.8 ms) is within 4–7% of the house reference's **1.13 s** on the graders (RULES.txt).
   - This agreement fits two things at once: this machine running at about grader CPU speed, and ref_kruskal running at about house speed. It cannot prove either one separately.
   - On that reading, the entry projects to roughly **0.68 × 1.13 ≈ 0.77 s** on the graders.
   - If the house is as fast as ref_fast instead, the margin shrinks. The entry is ≈ 0.78× ref_fast (729.3 vs 938.0, from different sessions).
   - Either way it stays clearly below the house. That is an estimate, not a grader measurement.
3. **Per case, the weakest spot is h8.** The two-components, 1–19-digit test is the one with no early exit. There the entry is 99.7–133.9 ms against ref_kruskal's 130.3–133.5: 0–25% better depending on the run, close to parity. Every other case is 13–65% better. h5 gains most (47 against 125–135) from the isolated-vertex shortcut.
4. **What the miss actually is.** T3 (0.5×) and T4 (0.7×) were judgment targets (`work/target-brief.md`, "Both ratios are targets picked by judgment"). The real unknown is the competing field under blind rounds, and no local number can settle that.
5. **Wall caps (T1) are safe.**
   - Worst local hidden-size wall_max was 229.1 ms (h8, single outlier rep). Median walls were 60–151 ms.
   - On the graders, the reference took 0.23–0.32 s wall against local ref_kruskal wall medians of 122–175 ms. That implies a grader/local wall factor of about 1.5–2.2× (estimate).
   - 229 ms × 2.2 ≈ 0.50 s, against the 1.05 s floor cap: roughly 2× headroom.

### Where the time goes (in-process, `$PY -I phase.py <repo> hcases`, median of 7, two runs, `phase.txt`)

- Read: < 1.1 ms.
- Parse (`list(map(int, data.split()))`, `:59`): 20–37 ms (37 on h1, with its large weights).
- Slices (`:65`): ~1–2.7 ms.
- Endpoint set (`:69-71`): 3.2–7.1 ms.
- Index sort (`:7`): 10.4 ms (h2, small ints) to 25–42 ms.
- Union-find loop: the remainder.
- Dense path on h1: `solve` 62–67 ms in total, against 60–65 ms for **Kruskal alone, excluding parse**. The dispatch `:66` clearly pays.
- The isolated-vertex shortcut costs ~5–7 ms on each of the other six Kruskal-path tests (~37 ms in total). It saves ~47 ms on h5 (30 ms `solve`, against ~77 ms projected without it). That is a small net gain, so keep it.

**Finding F (should-fix candidate, fix pass). End the process with `os._exit(0)` after `main()` returns. Measured −2 to −3% HIDDEN8 CPU.**

- **Change.** In the `__main__` block, after `main()` (`main.py:89-90`), call `os._exit(0)`.
  - The output file is already closed by the `with` at `:85-86`, so nothing is lost.
  - The exit code is still 0, and output stays deterministic.
  - It skips interpreter teardown, which deallocates ~300k int objects and several 60–100k lists.
- **Probe.** A scratch copy, `probe_exit/main.py`, identical except for that line (`diff` shows only `> os._exit(0)`). It ran paired against `main.py`, 21 reps per case, two rounds (`exitbench21.txt`):
  - Raw cpu_med summed over the 8 cases: **819.6 → 801.2 ms** (r1, −18.4) and **816.3 → 789.2 ms** (r2, −27.1).
  - Raw cpu_med was lower in **15 of 16** case comparisons. The exception is h8 r1, at +0.3 ms.
  - The 7-rep rounds pointed the same way (Σ net 706.5 → 690.0 and 780.4 → 656.2; the second main.py round has an h6 outlier).
  - All outputs PASSed.
- **Workload expected to improve:** all large tests, ~2–4 ms each, most where the most objects are alive at exit (h3, h7, h5).
- **Workload that might regress:** none expected. Tiny public examples have nothing to free, so the gain is ~0 there.
  - The only risk is placement: `os._exit` must run after the output file is closed. Putting it inside the `with` loses the answer.
  - The competition.yaml `dodge_ratio` rule (wall/CPU vs house) is unaffected, because both wall and CPU fall.
- **Measurement that rejects it:**
  - The paired fresh-process bench, `bench.py --reps 21` over `hcases` (or the 8 H8 stand-ins), for `main.py` vs the edited version in the same session. Reject if Σ raw cpu_med is not lower in **both** of two rounds, or if any case output differs.
  - Then confirm with `test_main.py` (6/6) and a process-driver grade-local (7/7).

**Finding G (note, measured and rejected: do not try in the fix pass).**
- The idea: gather Kruskal endpoints in C with `for edge, u, v in zip(order, map(starts.__getitem__, order), map(ends.__getitem__, order))`.
- In-process Kruskal-only sums over the 8 hidden-size cases: **451.6 / 450.7 ms** vs **428.6 / 438.0 ms** for the current loop (`phase.txt`, two runs). That is 3–5% slower, so it is rejected.
- `variants-measured.md` already records the other rejected variants (packed keys, three maps, decoded text, digit loop, dense selectors).

## 5. Plan task list (`work/pseudocode.md`)

**Tasks 0–3 are done** and match the logged evidence:
- BAR line in `bench-log.md`.
- 16 cases + answers cross-checked.
- Packed checkpoint measured.
- Variant trials in `variants-measured.md`, including index-sort and root-index linking chosen by measurement.
- Dense Prim kept at the 15% gate (100.82 vs 122.12 ms).

The deviations from the plan text are documented and justified by measurement: index sort instead of packed keys, and a 4-argument `kruskal`/`dense_prim` with no `m`.

**Finding H (note). Partly done or deviated items, none blocking:**

1. **Task 2 Step 1** asked for `work/probes/` with one file per variant. Instead, all variants live inline in `work/probe_bench.py` (functions at `:46-245`), and the directory does not exist. The substance (measured table, overturn rules applied) is in `variants-measured.md`.
2. **Task 1 Step 1 named tests** `test_big_weights_exact`, `test_last_line_bridge` and `test_deterministic` do not exist under those names. Their substance is covered:
   - `test_exact_edge_cases` (`work/test_main.py:54`): 2^62−1 and 2^53+1 weights, with the last line a required edge.
   - `test_generated`/`test_examples` (`:30-34`): two runs per case, byte-compared.
   - `s5a-chain-rising`: bridge on the last line.

   The plan's exact last-line-bridge bytes `3 3 / 0 1 5 / 0 1 6 / 1 2 7 → 12` are not a test case. My fuzz and I/O runs found no last-line issue (the parse at `:59`/`:65` is a whole-file split, so no line can be dropped).
3. **Task 4 Step 3** specified `--driver docker`. There is no Docker on this VM, so the process driver was used: 7/7, score 100, L1 byte-for-byte (bench-log "Continuation verification"). Whether grade-local raised the `wall_budget_over_half` flag is **not recorded** in `bench-log.md`.
4. **Task 4 Step 4** (`du` < 1 MiB) is **not recorded** in `bench-log.md`. I measured it:
   - `du -sh --exclude=.git --exclude=work/cases --exclude=work/answers .` = **152K**.
   - Tracked files (`git ls-files -z | xargs -0 du -cb`) = **87,956 bytes**.
   - Both are well under 1 MiB.
5. **Task 4 Steps 1–2 are done.** README has the three badges and an algorithm paragraph. `.makefun/owner.json` = `{"wallet":"GjPMN4UCPJDhZGgyfNcPXiasX2NoUPisVTzHJ1aVqWki"}`, and LICENSE (MIT) is unchanged since `e936956`.
6. The **Fix pass** checklist item itself is the pending stage.

---

## Findings list

| ID | Severity | Summary |
|---|---|---|
| A | note | Correctness verified: 4,208-graph differential fuzz with 0 mismatches; 23/23 real-path runs byte-identical; unit suite 6/6; 44 MB peak memory |
| B | note | Deterministic; argv → env → `/input`,`/output` precedence verified and safe. Crashes only on a 1-argument argv or an empty env var, which no grader produces |
| C | note | `name[:-3]` / `listdir()[0]` rely on the guaranteed single `.in` file |
| D | note (hygiene) | Tests write an un-ignored `repo/__pycache__/`; add `__pycache__/` to a root `.gitignore` or run with `-B` |
| E | note | T3/T4 miss is a stretch-bar artifact. At the hidden sizes the entry is 0.67–0.68× ref_kruskal (≈0.77 s projected vs the house's 1.13 s); weakest case h8 (two components) is near parity; wall caps have ~2× headroom |
| F | should-fix (speed candidate) | `os._exit(0)` after `main()`: −18 to −27 ms raw HIDDEN8 CPU, lower in 15/16 paired comparisons; reject if not lower in both 21-rep rounds |
| G | note | Zip/map endpoint gather measured 3–5% slower; do not try |
| H | note | Plan deviations: no `work/probes/`; renamed tests (substance covered); docker → process grade-local; `wall_budget_over_half` and `du` results not logged (du measured here: 152K / 87,956 B tracked) |

**Overall: no must-fix. Ready for the fix pass as-is.** F is the one measured speed candidate. D and the unrecorded H items are bookkeeping.
