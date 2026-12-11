# Reference / baseline benchmark: status MEASURED (2026-12-11, Stage 2 Task 0)

Session anchor: `makefun anchor fb7806f7b80c715891e33e1a9104f3433e47fe35 round 34717847`

## Interpreter (verified 2026-12-11 by probe)

| what | path | version | how verified |
|---|---|---|---|
| selected (local) | `/home/hatch/workspace/python313/python/bin/python3.13` (`readlink -f` resolves to itself) | **Python 3.13.18** | `--version` probe, rerun in Task 0 |
| system python3 | `/usr/bin/python3` | Python 3.12.3 | `--version` probe. **Not** the grader's language; do not bench with it |
| grader runtime | `python3.13` in the pinned image | **Python 3.13.17** per RULES.txt | from the rules, not executed here |

Machine: x86_64, 4 cores (`nproc`), idle while measuring (loadavg 0.46 before, 0.58 after).
The grader gives 1 CPU per run. Every child here is single-threaded.

## Commands run (from the bounty folder, in this order, same session)

```
PY=/home/hatch/workspace/python313/python/bin/python3.13
W=repo/work
$PY $W/gen_cases.py $W/cases                       # 16 cases, 25 MB, gitignored
for f in $W/cases/*.in; do id=$(basename $f .in)
  $PY $W/ref_kruskal.py $f $W/answers/$id.out
  [ "$($PY $W/xcheck_prim.py $f)" = "$(cat $W/answers/$id.out)" ] || echo "DISAGREE $id"
done
# run 1 (the BAR run)
$PY $W/bench.py --py $PY --solver $W/ref_kruskal.py --cases kit/examples/input \
    --answers kit/examples/reference --reps 5
$PY $W/bench.py --py $PY --solver $W/ref_kruskal.py --cases $W/cases \
    --answers $W/answers --reps 5
# run 2 (noise check, large cases + p1 only): same commands with
#   --only p1-practice   /   --only s1-sparse-max,...,s5d-loops-repeats
```

## Generation and correctness (Task 0 Steps 1–3)

- **Generator fix (1):** the first run of `gen_cases.py` wrote **s4a-disc-two-halves with weights up
  to 64 bits**. The "19-digit" class drew up to 10^19−1, but the spec caps w < 2^62 ≈ 4.61·10^18.
  Fixed: the upper bound is now `min(10**k - 1, TOP)`. All cases were regenerated and re-answered.
  No other script needed a fix. `ref_kruskal.py`, `xcheck_prim.py` and `bench.py` ran as written.
- Validation of every regenerated case: line count = m+1, final LF, 0 ≤ u,v < n, 0 ≤ w < 2^62.
  s4a has all 19 digit lengths, s5d has 24,946 loops, and s4b has one vertex on no edge.
- Generator determinism: two runs gave sha256-identical files.
- ref_kruskal vs xcheck_prim (lazy heap Prim, no shared code): **AGREE on all 16** (full set, not a sample).
- Hand checks: e1 `0`, e2 `-1`, e3 `-1`, e4 `0`, e5 `4611686018427387904`, e6 `0`, s4a `-1`, s4b `-1`, all as expected.
- Kit: 7/7 PASS; p1-practice = `16852277187083699135348`.

Answers (`work/answers/*.out`): s1 `65840109987596531969367`, s2a `5849785261312347650`,
s2b `114032354365571118227675`, s3 `78732`, s5a `1249950102368`,
s5b `57954847374411977889268`, s5c `17625863962427475808806` (> 2^63),
s5d `338262502495972260403` (> 2^63).

## Raw tables, run 1 (verbatim)

```
== KIT ==
null-entry  wall_med=   18.1 ms  cpu_med=   17.8 ms
case                      wall_med  wall_max   cpu_med  result
ex1-brief                     19.7      21.5      19.6  PASS
ex2-brief                     18.9      19.3      18.7  PASS
ex3-brief                     18.0      18.8      17.9  PASS
ex4-one-vertex                18.3      20.5      18.1  PASS
ex5-edges                     18.5      21.7      18.2  PASS
ex6-no-edges                  20.4      22.4      20.1  PASS
p1-practice                  128.8     132.0     122.0  PASS
== GENERATED ==
null-entry  wall_med=   18.0 ms  cpu_med=   17.6 ms
case                      wall_med  wall_max   cpu_med  result
e1-one-vertex                 20.0      22.4      19.8  PASS
e2-two-no-edges               19.4      23.2      19.2  PASS
e3-loops-only                 19.4      20.9      19.2  PASS
e4-one-vertex-loops           18.5      20.5      18.2  PASS
e5-parallel                   19.7      21.4      19.4  PASS
e6-zero-weights               19.0      20.0      18.8  PASS
s1-sparse-max                278.1     296.4     277.8  PASS
s2a-dense-k447               186.9     198.1     186.6  PASS
s2b-dense-core               265.4     273.6     265.0  PASS
s3-ties-123                  212.3     238.7     212.0  PASS
s4a-disc-two-halves          253.6     257.6     252.9  PASS
s4b-disc-one-vertex          266.0     282.5     265.7  PASS
s5a-chain-rising             223.3     240.7     222.9  PASS
s5b-star                     257.4     271.6     249.2  PASS
s5c-zeros-giants             255.8     257.6     246.0  PASS
s5d-loops-repeats            206.2     216.8     203.2  PASS
```

## Raw tables, run 2 (noise check, verbatim)

```
== KIT run2 ==
null-entry  wall_med=   17.2 ms  cpu_med=   16.8 ms
p1-practice                  125.5     133.7     125.2  PASS
== GENERATED run2 ==
null-entry  wall_med=   17.0 ms  cpu_med=   16.8 ms
s1-sparse-max                263.0     272.4     262.7  PASS
s2a-dense-k447               176.7     181.8     176.4  PASS
s2b-dense-core               279.4     284.1     279.0  PASS
s3-ties-123                  230.5     250.1     230.2  PASS
s4a-disc-two-halves          257.5     263.8     257.0  PASS
s4b-disc-one-vertex          268.7     281.9     268.3  PASS
s5a-chain-rising             246.6     262.2     246.2  PASS
s5b-star                     251.1     289.2     250.8  PASS
s5c-zeros-giants             248.5     268.6     248.2  PASS
s5d-loops-repeats            197.5     202.0     197.1  PASS
```

## Measured results (ref_kruskal.py; medians of 5; net = cpu_med − that run's null cpu_med)

Null entry (empty .py): run 1 wall 18.1 / 18.0 ms, CPU 17.8 / 17.6 ms (kit / generated);
run 2 wall 17.2 / 17.0 ms, CPU 16.8 / 16.8 ms. The tiny kit examples and e1–e6 sit within
~0–3 ms of null, so they are start-up only.

| case | ref wall_med ms | ref wall_max ms | ref cpu_med ms | ref cpu net of null ms (run 1) | run 2 net | run2 vs run1 | answer check |
|---|---|---|---|---|---|---|---|
| p1-practice | 128.8 | 132.0 | 122.0 | **104.2** | 108.4 | +4.0% | PASS |
| s1-sparse-max | 278.1 | 296.4 | 277.8 | **260.2** | 245.9 | −5.5% | PASS |
| s2a-dense-k447 (H8) | 186.9 | 198.1 | 186.6 | **169.0** | 159.6 | −5.6% | PASS |
| s2b-dense-core | 265.4 | 273.6 | 265.0 | **247.4** | 262.2 | +6.0% | PASS |
| s3-ties-123 (H8) | 212.3 | 238.7 | 212.0 | **194.4** | 213.4 | +9.8% | PASS |
| s4a-disc-two-halves (H8) | 253.6 | 257.6 | 252.9 | **235.3** | 240.2 | +2.1% | PASS |
| s4b-disc-one-vertex (H8) | 266.0 | 282.5 | 265.7 | **248.1** | 251.5 | +1.4% | PASS |
| s5a-chain-rising (H8) | 223.3 | 240.7 | 222.9 | **205.3** | 229.4 | +11.7% | PASS |
| s5b-star (H8) | 257.4 | 271.6 | 249.2 | **231.6** | 234.0 | +1.0% | PASS |
| s5c-zeros-giants (H8) | 255.8 | 257.6 | 246.0 | **228.4** | 231.4 | +1.3% | PASS |
| s5d-loops-repeats (H8) | 206.2 | 216.8 | 203.2 | **185.6** | 180.3 | −2.9% | PASS |
| **HIDDEN8 Σ** | | | | **1697.7** | 1739.8 | +2.5% | |

Run-to-run noise: up to ±12% per case and 2.5% on HIDDEN8. A per-case T2 verdict within ~12% of the
bar is therefore not decisive. Judge it against a ref run in the same session (as the plan requires),
and rerun when it's close.

## Bars for Codex (from run 1, the full same-session run; it is also the lower, stricter HIDDEN8)

| # | bar | value |
|---|---|---|
| T1 | per-case wall_max | ≤ 525 ms each generated case, ≤ 750 ms p1-practice, ≤ 500 ms each kit example. (ref itself: max 296.4 ms, so this is a safety gate, not the competitive bar) |
| T2 | per-case CPU net of null ≤ ref | p1 ≤ 104.2, s1 ≤ 260.2, s2a ≤ 169.0, s2b ≤ 247.4, s3 ≤ 194.4, s4a ≤ 235.3, s4b ≤ 248.1, s5a ≤ 205.3, s5b ≤ 231.6, s5c ≤ 228.4, s5d ≤ 185.6 ms |
| T3 | HIDDEN8 Σ CPU net of null ≤ 0.5 × ref | ≤ **848.9 ms** (0.5 × 1697.7) |
| T4 | each H8 case ≤ 0.7 × ref | s2a ≤ 118.3, s3 ≤ 136.1, s4a ≤ 164.7, s4b ≤ 173.7, s5a ≤ 143.7, s5b ≤ 162.1, s5c ≤ 159.9, s5d ≤ 129.9 ms |
| T5 | PASS, two runs byte-identical | all 23 cases (bench.py reports NONDETERMINISTIC across its 5 reps) |

These absolute ms are a guide. The binding comparison is against ref_kruskal re-run in the same
session as the entry.

## Caveat: ref_kruskal is probably slower than the house reference

RULES.txt: "A plain Kruskal solver in Python spends about 0.03 to 0.05 seconds of CPU on each
hidden test on a fast laptop", and the house reference spent 1.13 s net over the 8 hidden tests on
the graders (≈ 0.141 s/test). Here ref_kruskal spends 169–248 ms net per H8 stand-in. The
stand-ins are larger (m = 100,000 vs hidden m = 55,474–87,120), but that explains at most ~1.5×,
not 4–8×. Either this machine is much slower than RULES' "fast laptop", or ref_kruskal (a per-line
`readline()` + `int()` loop and tuple sort) is a slower "plain Kruskal" than the one RULES timed,
or both. Not measured which. **Consequence:** T2 (≤ ref_kruskal) is a weak floor and does not
show we beat the house entry. T3/T4 (0.5× / 0.7×) are the bars that matter. Not measured, but
worth a probe in Task 2: time a fast-parse tuple Kruskal (`data.split()` + `map(int)`, tuple sort)
as a second, stricter reference.
