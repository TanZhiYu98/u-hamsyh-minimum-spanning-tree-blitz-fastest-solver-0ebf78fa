# Bench log (Stage 2)

Session anchor: `makefun anchor fb7806f7b80c715891e33e1a9104f3433e47fe35 round 34717847`

## Task 0, 2026-12-11: reference bar (ref_kruskal.py, Python 3.13.18, run 1, medians of 5)

BAR: p1-practice ≤ 104.2 ms CPU, s1-sparse-max ≤ 260.2 ms CPU, HIDDEN8 ≤ 848.9 ms CPU
(all CPU net of the null entry; HIDDEN8 = 0.5 × ref's 1697.7 ms. Per-case T2/T4 values and the
raw tables are in `work/baseline-bench.md`. Run-to-run noise is up to ±12% per case, so compare
against a ref run from the same session.)
# Implementation session preflight

- Python 3.13.18 at `/home/hatch/workspace/python313/python/bin/python3.13`.
- `node cli/makefun.mjs grade-local --kit . --bot ../repo --driver process` verified the 25 kit files, then failed with `makefun grade-local: git init: spawnSync git EPERM`.
- Retrying with escalation and the Python 3.13 directory on PATH reached intake in the supported process driver. Commit `34d9183` was correctly rejected because the entry file did not exist yet.
- Regenerated 16 byte-identical inputs, checked all input bounds, and compared Kruskal and independent Prim with all 23 stored answers. All agreed.

