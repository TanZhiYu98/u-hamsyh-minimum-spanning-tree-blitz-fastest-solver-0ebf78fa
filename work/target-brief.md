# Target brief — MST Blitz (`u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa`)

Session anchor: `makefun anchor fb7806f7b80c715891e33e1a9104f3433e47fe35 round 34717847`

## Gate (pass/fail, applies to every case on its own)

- RULES.txt: "An entry must pass every hidden test written from this brief". One
  wrong or timed-out case means no prize ("ranks below every entry that does
  and takes no prize").
- **Per-case wall caps, each enforced on its own** (RULES.txt: "Each cap is
  wall time, Python's start included: 1.05 to 1.28 seconds on each hidden test,
  by its size (9.45 seconds in all)"). The 9.45 s is the sum of the 8 caps. It
  is **not** a shared budget, so a fast case gives no slack to a slow one.
  Public examples: 1.0 s each. Practice test (p1-practice): 1.5 s.
- 1 CPU, 1024 MB, no network, each entry run twice with identical output.
- The sandbox ratio rule (competition.yaml): an entry whose wall time net of
  start-up, divided by its CPU time, is more than 1.15 times the house
  baseline's ratio "is refused a time". So no sleeping, no subprocesses, no
  waiting on I/O tricks.

## Candidate metric (what we optimise)

**CPU time (user+sys) per hidden case, net of a do-nothing python3.13 run.** The
graders score the sum over the 8 hidden tests: a trimmed mean of 5 timed runs,
and an entry passes an earlier one only if faster at 95% confidence.
Locally we use `work/bench.py`'s `cpu_med` minus the `null-entry` cpu_med, per
case, on the hidden-shape workloads. Per-case wall time is the safety metric
for the caps.

## Last-paid metric: UNVERIFIED

This bounty has blind rounds. RULES.txt: "no one's live rank or score shows until
the results are published". There is **no public leaderboard** and no paid-place
CPU figure. The gap to 10th place is unknown. After each round you can see only
your own rank and the 5 entries above and below it (`makefun rounds`). That
needs an entry first, and we haven't made one.

The only known bar is the **house baseline** (house_holds_places: true; a house
entry that lands in a paid place keeps that place). Per RULES.txt the house
reference spent 1.13 s of CPU net of null over the 8 hidden tests, about
0.141 s per test on the graders. It is a plain Kruskal, which is what
`work/ref_kruskal.py` mirrors. With 1,867 submissions at verification, being
"about as fast as the reference" is assumed **not** to place. The working target
is below.

## Speed budget per workload (wall, interpreter start included)

The null entry took 0.04 to 0.09 s of wall on the graders (RULES.txt). So the
usable compute window is the cap minus about 0.09 s (worst case), and the target
is to use at most **half** of it. grade-local flags `wall_budget_over_half` above
50% of a cap, and gVisor on shared nodes "can run slower than your machine".

The hidden test → cap mapping isn't published, only "by its size", from 1.05 to
1.28 s. Below, caps are assigned by edge count, smallest cap to the smallest
test. **This mapping is an assumption.** The safe rule is to treat every hidden
case as capped at 1.05 s.

| hidden workload (RULES.txt) | n | m | assumed cap | usable after start (cap − 0.09 s) | target grader wall (≤ ½ cap) | local stand-in |
|---|---|---|---|---|---|---|
| loops + repeated edges, 2^53..2^54 | 17,160 | 55,474 | 1.05 s (floor) | 0.96 s | ≤ 0.52 s | s5d-loops-repeats |
| disconnected, most vertices, 1–19 digit weights | 49,800 | 59,000 | ≥ 1.05 s | 0.96 s | ≤ 0.52 s | s4a-disc-two-halves |
| a long chain, rising stretches, bridge last | 49,800 | 59,000 (≈ 49,799 + 9,201) | ≥ 1.05 s | 0.96 s | ≤ 0.52 s | s5a-chain-rising |
| a star + 18,480 heavier edges | 39,600 | 58,079 | ≥ 1.05 s | 0.96 s | ≤ 0.52 s | s5b-star |
| disconnected by one vertex | 21,120 | 60,720 | ≥ 1.05 s | 0.96 s | ≤ 0.52 s | s4b-disc-one-vertex |
| zeros and giants, answer > 2^63 | 21,120 | 60,720 | ≥ 1.05 s | 0.96 s | ≤ 0.52 s | s5c-zeros-giants |
| dense K390 + 2,000 repeats + 10 loops | 390 | 77,865 | up to ~1.2 s | ~1.1 s | ≤ 0.52 s (use floor) | s2a-dense-k447 |
| many repeated weights {1,2,3} | 27,720 | 87,120 | up to 1.28 s | ~1.19 s | ≤ 0.52 s (use floor) | s3-ties-123 |
| (practice, public) | 17,600 | 50,600 | 1.5 s | 1.41 s | ≤ 0.75 s | kit p1-practice |
| (examples, public, tiny) | ≤ 6 | ≤ 11 | 1.0 s | 0.91 s | start-up only | kit ex1–ex6 |

Our local stand-ins go up to m = 100,000 and n = 50,000, which is larger than any
hidden test (max m 87,120). Passing them under the floor target leaves headroom.

The house reference used 0.23–0.32 s wall per hidden test on the graders, so
the caps are not what will bind us. **Speed is the score, and the caps are only
the safety net.** The competitive target is in CPU:

- **Hard bar:** per case, CPU net of null ≤ ref_kruskal.py's CPU net of null, on
  the same machine and in the same bench run, on every Stage 1 workload. Below
  the house means at least that we don't sit behind its held place.
- **Aim:** total CPU net of null over the 8 hidden-shape stand-ins
  ≤ **0.5 ×** ref_kruskal.py's total, with no single case above 0.7 × ref. Both
  ratios are targets picked by judgment, not measurements.

## Absolute local numbers

Measured in Stage 2 Task 0 (2026-12-11). Full tables are in `baseline-bench.md`. No budget above
changed: ref_kruskal's worst local wall was 296 ms, under the 525 ms per-case target, and the ratio
targets are unchanged. In ms (CPU net of null, local): hard bar p1 ≤ 104.2, s1 ≤ 260.2;
aim HIDDEN8 ≤ 848.9 (0.5 × 1697.7), with per-case 0.7× caps from 118.3 (s2a) to 173.7 (s4b).
Caveat (see `baseline-bench.md`): ref_kruskal is probably slower than the house reference, so the
hard bar alone does not show we beat the house. The 0.5× aim is the meaningful one.
