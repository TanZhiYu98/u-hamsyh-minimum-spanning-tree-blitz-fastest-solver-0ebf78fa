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

## Early packed checkpoint

Five rotated fresh-process samples per implementation and case, verified against the stored bytes. Null median was 17.97 ms wall and 17.82 ms CPU. Net CPU for line reference / fast tuple / packed was 109.72 / 90.92 / 83.28 ms on practice and 249.77 / 245.28 / 210.41 ms on maximum sparse. HIDDEN8 was 1728.78 / 1578.57 / 1287.74 ms. Packed passed the Task 1 bar on practice and maximum sparse, and matched all 23 stored answers. It missed the aggregate target and six same-session individual 70% limits. The test-first run failed as expected before `main.py` existed. All seven public cases then passed through the real `/input` and `/output` directories.

