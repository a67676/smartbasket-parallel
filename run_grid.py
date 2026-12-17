#!/usr/bin/env python3
# Stage 3 benchmark grid: runs benchmark.py once per input size so every machine uses
# exactly the same settings. Sequential baseline + mapreduce, p = 1, 2, 4, 8.
#
#   python run_grid.py --machine A          # N = 100, 500, 1000, 2000
#   python run_grid.py --machine B --xxl    # same, plus the optional XXL run
#
# Each size writes its own CSV (benchmark.py overwrites its output file):
#   results/stage3_<machine>_N<N>.csv      results/stage3_<machine>_XXL.csv

import argparse
import subprocess
import sys
import time

SIZES = [100, 500, 1000, 2000]   # N, basket items
M, C, SEED = 4, 2000, 42         # fixed for everyone
PROCESSES = ["1", "2", "4", "8"]


def commands(machine, xxl):
    base = [sys.executable, "benchmark.py", "--modes", "mapreduce", "-p", *PROCESSES, "--seed", str(SEED)]
    for n in SIZES:
        yield base + ["-n", str(n), "-m", str(M), "-c", str(C), "--csv", f"results/stage3_{machine}_N{n}.csv"]
    if xxl:
        yield base + ["-n", "2000", "-m", "8", "-c", "4000", "--csv", f"results/stage3_{machine}_XXL.csv"]


def main():
    ap = argparse.ArgumentParser(description="Run the Stage 3 benchmark grid")
    ap.add_argument("--machine", required=True, help="machine label used in the CSV names, e.g. A or B")
    ap.add_argument("--xxl", action="store_true", help="also run XXL: N=2000, M=8, C=4000")
    a = ap.parse_args()

    start = time.perf_counter()
    for cmd in commands(a.machine, a.xxl):
        print("\n>>> " + " ".join(cmd[1:]), flush=True)
        if subprocess.run(cmd).returncode != 0:
            sys.exit("benchmark.py failed, stopping the grid")
    print(f"\nGrid finished in {(time.perf_counter() - start) / 60:.1f} min")


if __name__ == "__main__":
    main()
