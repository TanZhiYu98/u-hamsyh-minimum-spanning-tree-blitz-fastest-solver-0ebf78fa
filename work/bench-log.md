# Bench log (Stage 2)

Session anchor: `makefun anchor fb7806f7b80c715891e33e1a9104f3433e47fe35 round 34717847`

## Fix pass for review finding F

Compared baseline commit `252357ecbe09d71f381d5839bed9878e90945582` with `os._exit(0)` after `main()` returns. Both variants ran as fresh Python 3.13.18 `-B` processes in a clean environment with real `/input` and `/output` directories. Each round alternated the order within 21 pairs for each of the reviewer's eight hidden-size stand-ins. All 672 outputs matched the stored reference bytes.

| Workload | Round 1 baseline | Round 1 candidate | Round 2 baseline | Round 2 candidate |
|---|---:|---:|---:|---:|
| h1-dense | 95.217 | 93.769 | 93.215 | 90.313 |
| h2-ties | 108.195 | 104.773 | 106.843 | 105.814 |
| h3-chain | 136.014 | 135.991 | 133.997 | 130.375 |
| h4-star | 128.407 | 132.672 | 119.571 | 119.313 |
| h5-disc-one | 66.349 | 63.854 | 64.762 | 62.116 |
| h6-loops-repeats | 111.676 | 108.625 | 111.838 | 104.819 |
| h7-zeros-giants | 112.452 | 110.492 | 106.880 | 103.525 |
| h8-disc-two | 136.012 | 134.817 | 129.336 | 125.436 |
| **Sum of per-case medians** | **894.322** | **884.993** | **866.442** | **841.711** |

Times are raw user plus system CPU milliseconds from `wait4`, including startup. The candidate saved 9.329 ms (1.04%) in round 1 and 24.731 ms (2.85%) in round 2. The 95% paired bootstrap intervals for the aggregate change were [−23.850, +4.080] ms and [−32.770, −12.689] ms respectively. Kept the change because both round totals fell, 15 of 16 per-case comparisons improved, and every output matched.

## Task 0, 2026-12-11: reference bar (ref_kruskal.py, Python 3.13.18, run 1, medians of 5)

BAR: p1-practice ≤ 104.2 ms CPU, s1-sparse-max ≤ 260.2 ms CPU, HIDDEN8 ≤ 848.9 ms CPU
(all CPU net of the null entry; HIDDEN8 = 0.5 × ref's 1697.7 ms. Per-case T2/T4 values and the
raw tables are in `work/baseline-bench.md`. Run-to-run noise is up to ±12% per case, so compare
against a ref run from the same session.)

## Implementation session preflight

- Python 3.13.18 at `/home/hatch/workspace/python313/python/bin/python3.13`.
- `node cli/makefun.mjs grade-local --kit . --bot ../repo --driver process` verified the 25 kit files, then failed with `makefun grade-local: git init: spawnSync git EPERM`.
- Retrying with escalation and the Python 3.13 directory on PATH reached intake in the supported process driver. Commit `34d9183` was correctly rejected because the entry file did not exist yet.
- Regenerated 16 byte-identical inputs, checked all input bounds, and compared Kruskal and independent Prim with all 23 stored answers. All agreed.

## Early packed checkpoint

Five rotated fresh-process samples per implementation and case, verified against the stored bytes. Null median was 17.97 ms wall and 17.82 ms CPU. Net CPU for line reference / fast tuple / packed was 109.72 / 90.92 / 83.28 ms on practice and 249.77 / 245.28 / 210.41 ms on maximum sparse. HIDDEN8 was 1728.78 / 1578.57 / 1287.74 ms. Packed passed the Task 1 bar on practice and maximum sparse, and matched all 23 stored answers. It missed the aggregate target and six same-session individual 70% limits. The test-first run failed as expected before `main.py` existed. All seven public cases then passed through the real `/input` and `/output` directories.

## Final paired benchmark

Python 3.13.18, five rotated fresh-process repetitions per solver and input. The null median was 19.07 ms wall and 18.83 ms CPU. All 345 runs across the three solvers matched the expected bytes. Wall columns include startup. CPU columns report the median with the null subtracted and floored at zero, except for the explicitly labeled raw CPU column. All values are milliseconds.

| Workload | Entry wall median | Entry wall max | Entry raw CPU | Entry net CPU | Line reference wall median | Line reference net CPU | Fast tuple wall median | Fast tuple net CPU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ex1-brief | 17.99 | 20.13 | 17.85 | 0.00 | 17.80 | 0.00 | 17.50 | 0.00 |
| ex2-brief | 17.92 | 18.10 | 17.74 | 0.00 | 17.56 | 0.00 | 17.46 | 0.00 |
| ex3-brief | 18.24 | 18.50 | 18.12 | 0.00 | 18.12 | 0.00 | 17.60 | 0.00 |
| ex4-one-vertex | 17.87 | 18.65 | 17.75 | 0.00 | 18.23 | 0.00 | 17.44 | 0.00 |
| ex5-edges | 18.21 | 18.60 | 18.04 | 0.00 | 17.99 | 0.00 | 17.24 | 0.00 |
| ex6-no-edges | 18.03 | 18.76 | 17.89 | 0.00 | 17.60 | 0.00 | 17.19 | 0.00 |
| p1-practice | 111.50 | 116.28 | 111.20 | 92.36 | 133.46 | 114.22 | 117.55 | 98.43 |
| e1-one-vertex | 18.84 | 19.23 | 18.69 | 0.00 | 18.53 | 0.00 | 17.85 | 0.00 |
| e2-two-no-edges | 17.93 | 18.31 | 17.75 | 0.00 | 18.07 | 0.00 | 17.36 | 0.00 |
| e3-loops-only | 18.37 | 18.83 | 18.20 | 0.00 | 18.23 | 0.00 | 18.27 | 0.00 |
| e4-one-vertex-loops | 19.00 | 19.28 | 18.71 | 0.00 | 18.62 | 0.00 | 17.27 | 0.00 |
| e5-parallel | 18.14 | 18.42 | 17.88 | 0.00 | 18.92 | 0.00 | 18.19 | 0.00 |
| e6-zero-weights | 18.72 | 20.12 | 18.52 | 0.00 | 18.54 | 0.00 | 17.84 | 0.00 |
| s1-sparse-max | 221.76 | 256.78 | 220.13 | 201.29 | 277.12 | 257.96 | 250.21 | 230.85 |
| s2a-dense-k447 | 118.71 | 123.14 | 118.42 | 99.59 | 176.67 | 157.43 | 174.48 | 155.28 |
| s2b-dense-core | 243.88 | 260.18 | 241.82 | 222.99 | 302.61 | 283.39 | 272.44 | 253.20 |
| s3-ties-123 | 140.37 | 149.72 | 138.53 | 119.70 | 263.44 | 244.23 | 221.10 | 198.95 |
| s4a-disc-two-halves | 234.64 | 242.84 | 233.60 | 214.76 | 291.52 | 272.29 | 263.54 | 244.31 |
| s4b-disc-one-vertex | 91.78 | 97.33 | 91.47 | 72.64 | 289.56 | 270.33 | 255.84 | 236.67 |
| s5a-chain-rising | 188.32 | 208.50 | 187.94 | 169.10 | 241.32 | 222.13 | 213.34 | 194.19 |
| s5b-star | 205.78 | 207.05 | 205.46 | 186.62 | 252.06 | 232.89 | 239.94 | 220.73 |
| s5c-zeros-giants | 170.42 | 208.61 | 170.05 | 151.22 | 265.40 | 246.17 | 222.92 | 203.73 |
| s5d-loops-repeats | 170.09 | 178.03 | 169.58 | 150.74 | 205.47 | 186.32 | 185.74 | 166.57 |
| **HIDDEN8 net CPU sum** | | | | **1164.37** | | **1831.78** | | **1620.44** |

| Target | Result | Evidence |
|---|---|---|
| T1 | Pass | Worst wall was 260.18 ms generated, 116.28 ms practice, and 20.13 ms for a small kit case. |
| T2 | Pass | At or below the paired line reference for every case and below both references for each large case. |
| T3 | Miss | 1164.37 ms, above both the 848.9 ms fixed target and the 915.89 ms paired target. |
| T4 | Miss | Four of eight met the 70% limit. Two halves, rising chain, star, and loops/repeats exceeded both their fixed and paired limits. |
| T5 | Pass | All 23 cases reproduced the expected bytes through five benchmark repetitions. |

The full test suite also passed against two independent references on 320 seeded graphs, on a 50,000-vertex descending root chain, and on the differential dense tests. The dense test failed before `dense_prim` existed as expected.

The kit's process grader finished with `{"passed":1,"score":100,"tests_passed":7,"tests_total":7}` and L1 regrade reproduced byte for byte on the working tree. Local result SHA-256 was `b4ac9df6a02192846f16770868a208cfafbda2a4ce66ceb66494b4405d8eb76e`. The run had no transcript bundle. Local timings do not establish hidden performance, the house gap, or paid placement.

## Continuation audit

The history through `bb1cf3b` and the pending solver, README and log changes matched the handoff. Tasks 0–3 have the generated workload checks, packed checkpoint, variant trials and dense dispatch evidence. All 23 timing rows match the original recorded process output for all three solvers. No workload needs a timing rerun. The largest generated input by bytes is `s5b-star` (3,139,478 bytes, 50,000 vertices, 100,000 edges).

The remaining checks are a fresh correctness suite and public reference byte comparison, direct fixed-path execution and determinism from a clean checkout, a process grade on the committed entry, and verification of the submission manifest. The previous process grade was on the working tree.

The bundled `grader/program.ts` entry spec defines mounts at `/input` and `/output`. The process driver (`grader/sandbox/process.ts`, also in the CLI) starts Python with its flags and script only, and exports each mount's host directory as `MAKEFUN_INPUT_DIR` or `MAKEFUN_OUTPUT_DIR`. Container launches use the script with no directory arguments and supply the mounted container paths. Keep the environment fallback for the process driver, the fixed defaults for standalone execution, and argv precedence for the benchmark driver.

## Continuation verification

- Python 3.13.18 passed all six unittest methods. The 320 seeded graphs matched line Kruskal and independent heap Prim. The seven public inputs matched both references and the kit bytes in env-only mode, argv-only mode, and argv mode with conflicting environment paths. The unit suite also checked all 16 generated cases twice.
- A fresh local clone of verification commit `7160a24b65a408635ef32e70eb28c08f7fbb3a37` passed two direct runs per public case, plus `s5b-star` and `s1-sparse-max`. Each used `env -i`, no directory arguments, the regular committed `main.py` file, and real `/input` and `/output` directories removed after each run. Every output matched the reference bytes, including both runs of `p1-practice` and the largest generated input by bytes, `s5b-star`.
- The process grade on that commit verified all 25 kit files and scored `{"passed":1,"score":100,"tests_passed":7,"tests_total":7}`. L1 reproduced byte for byte. Local result SHA-256 was `ec61787cce252fae71b0a1db91cbb935bdf524f94d567d46902037a5a4d48484`. The first attempt hit the restricted sandbox's internal Git `EPERM`; the escalated process run completed. This grade used no transcript bundle.
- Paired T4 ratios against the line reference were 63.26% (dense), 49.01% (ties), 78.87% (two halves), 26.87% (isolated vertex), 76.13% (rising chain), 80.13% (star), 61.43% (zeros and giants), and 80.90% (loops/repeats). The recorded run-to-run noise is up to ±12% per case. The eight-case entry total was 63.56% of the paired line reference and 71.86% of the paired fast tuple reference.
