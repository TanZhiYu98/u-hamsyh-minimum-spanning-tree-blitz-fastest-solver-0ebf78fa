"""THROWAWAY timing harness (scaffolding, not the entry).

Usage:
  python3.13 bench.py --py PYTHON --solver SOLVER.py --cases DIR [--style file|dir]
                      [--reps 5] [--only ID,ID] [--answers DIR]

Each case is run --reps times as a fresh process (interpreter start included,
like the grader). Per case it reports the median wall ms and median CPU ms
(user+sys of the child from os.wait4) and checks the output against
DIR/<id>.out when --answers is given. A do-nothing control (an empty .py) is
timed the same way first, so wall/CPU net of start-up can be read off.

--style file : SOLVER IN_PATH OUT_PATH          (ref_kruskal.py)
--style dir  : SOLVER IN_DIR OUT_DIR            (main.py: reads IN_DIR/<id>.in, the
               only file there, writes OUT_DIR/<id>.out)
"""
import argparse
import os
import shutil
import statistics
import subprocess
import tempfile
import time


def run_once(cmd):
    t0 = time.perf_counter()
    p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL)
    _, status, ru = os.wait4(p.pid, 0)
    wall = time.perf_counter() - t0
    p.returncode = os.waitstatus_to_exitcode(status)
    return wall * 1000.0, (ru.ru_utime + ru.ru_stime) * 1000.0, p.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--py", required=True)
    ap.add_argument("--solver", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--style", default="file", choices=["file", "dir"])
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--only", default="")
    ap.add_argument("--answers", default="")
    a = ap.parse_args()

    ids = sorted(f[:-3] for f in os.listdir(a.cases) if f.endswith(".in"))
    if a.only:
        keep = set(a.only.split(","))
        ids = [i for i in ids if i in keep]

    work = tempfile.mkdtemp(prefix="mstbench-")
    null_py = os.path.join(work, "null.py")
    open(null_py, "w").close()
    nw, nc = [], []
    for _ in range(max(a.reps, 5)):
        w, c, _rc = run_once([a.py, null_py])
        nw.append(w)
        nc.append(c)
    print(f"null-entry  wall_med={statistics.median(nw):7.1f} ms  cpu_med={statistics.median(nc):7.1f} ms")
    print(f"{'case':24s} {'wall_med':>9s} {'wall_max':>9s} {'cpu_med':>9s}  result")

    try:
        for cid in ids:
            src = os.path.join(a.cases, cid + ".in")
            ind = os.path.join(work, "in")
            outd = os.path.join(work, "out")
            walls, cpus, verdict = [], [], "ok"
            outputs = set()
            for _ in range(a.reps):
                shutil.rmtree(ind, ignore_errors=True)
                shutil.rmtree(outd, ignore_errors=True)
                os.makedirs(ind)
                os.makedirs(outd)
                out_path = os.path.join(outd, cid + ".out")
                if a.style == "file":
                    cmd = [a.py, a.solver, src, out_path]
                else:
                    os.symlink(os.path.abspath(src), os.path.join(ind, cid + ".in"))
                    cmd = [a.py, a.solver, ind, outd]
                w, c, rc = run_once(cmd)
                walls.append(w)
                cpus.append(c)
                if rc != 0:
                    verdict = f"EXIT {rc}"
                try:
                    outputs.add(open(out_path, "rb").read())
                except FileNotFoundError:
                    verdict = "NO OUTPUT"
            if len(outputs) > 1:
                verdict = "NONDETERMINISTIC"
            got = next(iter(outputs)).decode().strip() if outputs else ""
            if a.answers and verdict == "ok":
                exp_path = os.path.join(a.answers, cid + ".out")
                if os.path.exists(exp_path):
                    exp = open(exp_path).read().strip()
                    verdict = "PASS" if got == exp else f"FAIL got={got} exp={exp}"
                else:
                    verdict = f"no-answer got={got}"
            elif verdict == "ok":
                verdict = f"got={got}"
            print(f"{cid:24s} {statistics.median(walls):9.1f} {max(walls):9.1f} "
                  f"{statistics.median(cpus):9.1f}  {verdict}", flush=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
