#!/usr/bin/env python3
# Stage 3 benchmark grid: runs benchmark.py with exactly the same settings on every machine.
#
# Experiment 1  Scalability : sequential + mapreduce at N = 100 / 500 / 1000;
#                             at N = 2000 also lock_batched and queue. At N = 2000 every mode is
#                             its own step with its own sequential baseline, because a mode that
#                             runs last in a long command is slowed down by the laptop's heat.
# py -3.14 run_grid.py --machine B --only 1 --step 4
# Experiment 2  All modes   : sequential + nosync, lock, lock_batched, queue, mapreduce at N = 100
#                             (the Assignment 2 comparison). Machine B skips it: the
#                             Assignment 2 run (results/benchmark.csv) used the same machine
#                             and exactly these settings.
#
# Every run uses M = 4, C = 2000, seed 42 and p = 1, 2, 4, 6, 8.
# benchmark.py overwrites its output file, so every step gets its own CSV in results/.
#
# Long runs make laptops slow down as they heat up, so the grid is split into steps:
#
#   py -3.14 run_grid.py --machine A --list         # show the steps and their numbers
#   py -3.14 run_grid.py --machine A                # all steps, with a 3-minute cool-down
#                                                   # pause between them (change: --cooldown)
#   py -3.14 run_grid.py --machine A --step 5 6 7   # only some steps, same pause between them
#   py -3.14 run_grid.py --machine B --only 1       # Machine B: Experiment 1 only

import argparse
import subprocess
import sys
import time

SIZES = [100, 500, 1000, 2000]   # N, basket items
M, C, SEED = 4, 2000, 42         # fixed for everyone
PROCESSES = ["1", "2", "4", "6", "8"]


def steps(machine, xxl, only):
    base = [sys.executable, "benchmark.py", "-p", *PROCESSES, "--seed", str(SEED), "-m", str(M), "-c", str(C)]
    out = []

    if only in (None, 2):
        out.append((2, base + ["--modes", "nosync", "lock", "lock_batched", "queue", "mapreduce", "-n", "100",
                               "--csv", f"results/stage3_{machine}_allmodes_N100.csv"]))

    if only in (None, 1):
        for n in SIZES:
            if n == max(SIZES):
                for mode in ["lock_batched", "queue", "mapreduce"]:
                    out.append((1, base + ["--modes", mode, "-n", str(n),
                                           "--csv", f"results/stage3_{machine}_N{n}_{mode}.csv"]))
            else:
                out.append((1, base + ["--modes", "mapreduce", "-n", str(n),
                                       "--csv", f"results/stage3_{machine}_N{n}.csv"]))
        if xxl:
            out.append((1, [sys.executable, "benchmark.py", "-p", *PROCESSES, "--seed", str(SEED),
                            "--modes", "mapreduce", "-n", "2000", "-m", "8", "-c", "4000",
                            "--csv", f"results/stage3_{machine}_XXL.csv"]))
    return out


def cool_down(seconds):
    if seconds <= 0:
        return
    print(f"\nCooling down for {seconds} s before the next step. Leave the laptop idle "
          f"(Ctrl+C stops the grid)...", flush=True)
    for left in range(seconds, 0, -30):
        print(f"  {left} s left", flush=True)
        time.sleep(min(30, left))


def main():
    ap = argparse.ArgumentParser(description="Run the Stage 3 benchmark grid")
    ap.add_argument("--machine", required=True, help="machine label used in the CSV names, e.g. A or B")
    ap.add_argument("--xxl", action="store_true", help="also run XXL in Experiment 1: N=2000, M=8, C=4000")
    ap.add_argument("--only", type=int, choices=[1, 2], help="run only this experiment")
    ap.add_argument("--step", type=int, nargs="+", help="run only these steps (see --list)")
    ap.add_argument("--list", action="store_true", help="list the steps and exit")
    ap.add_argument("--cooldown", type=int, default=180, help="seconds to wait between steps (default 180)")
    a = ap.parse_args()

    todo = steps(a.machine, a.xxl, a.only)
    numbered = list(enumerate(todo, start=1))

    if a.list:
        for k, (exp, cmd) in numbered:
            print(f"Step {k}  [Experiment {exp}]  " + " ".join(cmd[1:]))
        return

    if a.step:
        bad = [k for k in a.step if not 1 <= k <= len(todo)]
        if bad:
            sys.exit(f"--step must be between 1 and {len(todo)} (see --list)")
        numbered = [numbered[k - 1] for k in sorted(set(a.step))]

    print(f"Python {sys.version.split()[0]} ({sys.executable})")
    start = time.perf_counter()
    for idx, (k, (exp, cmd)) in enumerate(numbered):
        if idx > 0:
            cool_down(a.cooldown)
        print(f"\n>>> Step {k} [Experiment {exp}] " + " ".join(cmd[1:]), flush=True)
        if subprocess.run(cmd).returncode != 0:
            sys.exit("benchmark.py failed, stopping the grid")
    print(f"\nFinished in {(time.perf_counter() - start) / 60:.1f} min")


if __name__ == "__main__":
    main()