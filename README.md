# SmartBasket – Parallel version (Assignment 2)

Parallel version of our Stage 1 SmartBasket code, used to study race conditions
and compare four ways of fixing them. Python 3, standard library only.

## Files

| File | Owner | Purpose |
| --- | --- | --- |
| `smartbasket_sequential.py` | Stage 1 | Sequential baseline. **Do not edit.** |
| `common.py` | Member 1 | Shared helpers: indexes, pool, task list, steps 2–6. **Do not edit; ask Member 1.** |
| `smartbasket_parallel.py` | Member 1 | Command line, timing, correctness check, list of modes |
| `modes/nosync.py` | Members 2 and 3 | No synchronisation (shows the race conditions) |
| `modes/lock.py` | Member 4 | `lock` and `lock_batched` modes |
| `modes/queue_mode.py` | Member 5 | `queue` mode |
| `modes/mapreduce.py` | Member 6 | `mapreduce` mode |
| `benchmark.py` | Member 7 | Runs every mode and saves the times to a CSV |
| `run_grid.py` | Stage 3 | Runs the Stage 3 experiments step by step with fixed settings for one machine |
| `results/` | Members 2, 3, 7 | CSV files and screenshots |

## How to run

    python smartbasket_parallel.py --mode lock -p 4
    python smartbasket_parallel.py --mode nosync -p 8 -r 10

Options: `--mode` (nosync, lock, lock_batched, queue, mapreduce), `-p` processes,
`-r` repeats, and the Stage 1 options `-n`, `-m`, `-c`, `--seed`.
Always keep seed 42 and M = 4, C = 2,000. N = 100 is the Assignment 2 default; Stage 3 uses
the larger N values listed below.

## Stage 3: benchmark setup (same for every machine)

The code is already parallel (map-reduce mode) and needs no changes. Only the input
sizes change. We increase **N** (basket items), not C: every worker builds its own copy of
the trigram index of all M × C listings, so a larger C also raises the start-up cost of every
process, while a larger N only adds work. `N` cannot exceed `C` (the generator uses
`min(N, C)`), so N = 2000 is the maximum when C = 2000.

Fixed for everyone: **M = 4, C = 2000, seed = 42**, **p = 1, 2, 4, 6, 8**, default repeats (5),
**Python 3.14.0** on every machine. p = 6 is included on purpose: the i5-10210U has 4 cores
and the i9-13900H has 6 performance cores, so 6 is where each machine's scaling changes.

| Size | Settings | Comparisons (N × M × C) | Expected sequential time* |
| --- | --- | --- | --- |
| S | N = 100 (Assignment 2 default) | 0.8M | ~0.5 s |
| M | N = 500 | 4M | ~2.5 s |
| L | N = 1000 | 8M | ~5 s |
| XL | N = 2000 (maximum when C = 2000) | 16M | ~10 s |
| XXL (optional) | N = 2000, M = 8, C = 4000 | 64M | ~40 s |

\*Estimated from the 0.51 s sequential baseline of the Assignment 2 run
(`results/benchmark.csv`). The measured times are in the `results/stage3_*.csv` files.

### The two experiments

| # | What | Modes | Sizes | Output file | Who runs it |
| --- | --- | --- | --- | --- | --- |
| 1 | Scalability | sequential + mapreduce (N = 2000: + lock_batched, queue) | N = 100, 500, 1000, 2000 (+ XXL) | `stage3_<machine>_N<N>.csv`; at N = 2000 `stage3_<machine>_N2000_<mode>.csv` | Both machines |
| 2 | All synchronisation modes | sequential + nosync, lock, lock_batched, queue, mapreduce | N = 100 | `stage3_<machine>_allmodes_N100.csv` | Machine A only |

At N = 2000 each of the three practical fixes runs as its own step, with its own sequential
baseline and a cool-down before it. In a first test where all three ran in one command, the mode
that ran last (mapreduce) was up to 22% slower than when it ran alone, because the laptop had
heated up (Machine B: `stage3_B_N2000_combined.csv` vs `stage3_B_N2000_mapreduce.csv`). That
comparison is kept for the Limitations section. `nosync` and plain `lock` are only run at N = 100: both do one shared update per
comparison (16 million at N = 2000), which would take hours. That cost is itself a finding for
the Discussion.

Machine B does not run Experiment 2: the Assignment 2 run (`results/benchmark.csv`) was made on
the same machine with exactly these settings (all modes, N = 100, p = 1, 2, 4, 6, 8, Python 3.14.0).

### How to run

Run with Python 3.14 (`py -3.14` on Windows). Laptops slow down when they heat up, so the grid
is split into **steps**, one CSV each. See them with `--list`:

    py -3.14 run_grid.py --machine A --list

| Machine A step | What | Output |
| --- | --- | --- |
| 1 | Experiment 2: all modes, N = 100 | `stage3_A_allmodes_N100.csv` |
| 2 | Experiment 1: N = 100 | `stage3_A_N100.csv` |
| 3 | Experiment 1: N = 500 | `stage3_A_N500.csv` |
| 4 | Experiment 1: N = 1000 | `stage3_A_N1000.csv` |
| 5 | Experiment 1: N = 2000, lock_batched | `stage3_A_N2000_lock_batched.csv` |
| 6 | Experiment 1: N = 2000, queue | `stage3_A_N2000_queue.csv` |
| 7 | Experiment 1: N = 2000, mapreduce | `stage3_A_N2000_mapreduce.csv` |

**Machine A**: one command runs all 7 steps and **rests the laptop automatically** for
3 minutes between steps (it prints a countdown):

    py -3.14 run_grid.py --machine A

To run only some steps, list them; the same 3-minute rest happens between them:

    py -3.14 run_grid.py --machine A --step 5 6 7

**What "rest" means:** the laptop stays on and idle, so the processor cools down after the
previous step. Do **not** shut it down or put it to sleep: after a restart Windows runs updates,
indexing and OneDrive sync in the background, which slows the next step. Three minutes idle is
enough. If you run steps one by one by hand instead, wait about 3 minutes between them; you can
check in Task Manager → Performance → CPU that usage has dropped below about 10% before starting.

**Machine B**: Experiment 1 only. Steps 1–3 (N = 100, 500, 1000) and the N = 2000 mapreduce run
are done; steps 4 and 5 (N = 2000 lock_batched, queue) remain:

    py -3.14 run_grid.py --machine B --only 1 --step 4 5

Before starting: laptop plugged in, best-performance power mode, other apps closed, and
**OneDrive sync paused** (the repo sits in OneDrive, and syncing each new CSV slows the run).
Do not use the laptop while a step runs. On Windows the CSV only stores "Intel64 Family 6
Model ...", so also write down the real CPU name (Task Manager → Performance → CPU). In every
CSV, `CHECK` must be `CORRECT` for every mode except `nosync`. If a step looks wrong (for
example the sequential time jumps), rerun just that step: it overwrites its own CSV.

## Machine A – Benchmark Results

### Hardware and Software Specifications

| Component | Specification |
| --- | --- |
| CPU | Intel Core i5-10210U @ 1.60 GHz |
| Physical Cores | 4 |
| Logical Processors | 8 |
| RAM | 7.8 GB |
| Operating System | Windows 11 Home (Build 26300) |
| Python Version | 3.14.0 |
| Power Plan | High Performance |

### Benchmark Configuration

Machine A experiments were conducted using the following fixed settings:

- M = 4
- C = 2000
- Seed = 42
- Processes (p) = 1, 2, 4, 6, 8
- Repeats = 5
- Modes: Sequential and MapReduce

The P=6 MapReduce experiments were conducted separately and then added to the original Machine A CSV files. The original Sequential results were retained without duplication.

### Additional P=6 Results

| N | Sequential Mean Time (s) | MapReduce P=6 Mean Time (s) | Correctness |
| ---: | ---: | ---: | --- |
| 100 | 1.0367 | 1.8304 | 5/5 |
| 500 | 4.7758 | 3.0671 | 5/5 |
| 1000 | 9.2060 | 4.8041 | 5/5 |
| 2000 | 19.1009 | 8.3992 | 5/5 |

All five MapReduce P=6 runs produced correct results for every tested input size.

### Updated Output Files

The updated Machine A CSV files contain the original benchmark results plus the five additional MapReduce P=6 runs for each input size.

| Input Size | Output File |
| ---: | --- |
| N = 100 | `results/stage3_A_N100.csv` |
| N = 500 | `results/stage3_A_N500.csv` |
| N = 1000 | `results/stage3_A_N1000.csv` |
| N = 2000 | `results/stage3_A_N2000.csv` |

Each updated file contains 30 runs: 5 Sequential runs and 25 MapReduce runs across p = 1, 2, 4, 6, and 8.

## The rules every mode must follow

### 1. One function, always the same signature

Every mode file contains this function:

    def run(basket, catalogs, p):
        ...
        return result

- `basket`, `catalogs`: the inputs from `generate_data()` (already created, not timed)
- `p`: number of worker processes
- `result`: a dictionary with the keys listed in rule 3
  
Exception: modes/lock.py contains two functions with this signature, run_lock() and run_lock_batched().
Do **not** time anything inside `run()`. `smartbasket_parallel.py` times the whole call.

### 2. Reuse the existing code, never copy it

- Import the matching functions from the sequential file:
  `from smartbasket_sequential import trigrams, similarity, best_match`
- Import the shared helpers from `common.py` (pool creation, task list, steps 2–6).

Using identical matching code means any wrong result can only come from the race,
not from a typo in a copied function.

### 3. What `result` must contain

| Key | Meaning | Correct value |
| --- | --- | --- |
| `matched` | Best listing for every (item, store) pair | Same as sequential |
| `comparisons` | Total number of Jaccard calculations | Exactly N × M × C (800,000 by default) |
| `totals` | Basket total per store | Same as sequential |
| `cheapest` | Cheapest (price, store) per item | Same as sequential |
| `complete`, `best_store`, `split_total`, `saving`, `accuracy` | Same meaning as in Stage 1 | Same as sequential |

`comparisons`, `totals` and `cheapest` are the three **studied variables**. They must
come from **your mode's own method** (a shared variable, a lock, a queue or a
reduction). Never recompute them from `matched` at the end, or the race disappears.

### 4. Shared variables

- Create shared variables (`multiprocessing.Value`, `Array`, `Lock`, `Queue`) **inside `run()`**.
- Pass them to the workers through the pool's `initializer` (a helper in `common.py`
  does this). **Never** use plain global variables: they do not work on Windows or macOS.
- Keep `if __name__ == "__main__":` in any file you run directly.

### 5. Output format

`smartbasket_parallel.py` prints one line per run. Do not print anything else from your mode.

    MODE=lock P=4 RUN=1 TIME=1.2345 CHECK=CORRECT COMPARISONS=800000
When CHECK=WRONG, a FAILED= field lists the wrong keys, e.g.                         FAILED=comparisons,totals. 
Add --csv results/runs.csv to save every run to a CSV file.
`CHECK` is `CORRECT` when every key in rule 3 matches the sequential result
(prices compared with a tolerance of 1e-9), otherwise `WRONG`.

## Branches and merging

| Member | Branch |
| --- | --- |
| 1 | `member1-base` |
| 2 | `member2-counter` |
| 3 | `member3-totals` |
| 4 | `member4-lock` |
| 5 | `member5-queue` |
| 6 | `member6-mapreduce` |
| 7 | `member7-benchmark` |

Members 2 and 3 share `modes/nosync.py`: Member 2 adds `comparisons`, then Member 3
adds `totals` and `cheapest` on top. Member 3, pull Member 2's merged version first.

**Before you merge your own branch into `main`, check all of these:**

- [ ] You pulled the latest `main` into your branch first (no conflicts)
- [ ] You changed **only your own file(s)**
- [ ] Your mode runs at `-p 2` and `-p 4` without errors
- [ ] Fix modes (`lock`, `lock_batched`, `queue`, `mapreduce`): `CHECK=CORRECT` in **5 out of 5** runs
- [ ] `nosync`: runs without crashing; `CHECK=WRONG` in at least some runs

Then open a pull request from your branch into `main` and merge it yourself.

## Deadlines

- Base version and `common.py` ready (Member 1): 12-11-26
- All modes merged into `main`: 17-11-26
- After that, the code is frozen and tagged `v1.0` for benchmarking. No changes after the tag.
- Stage 3: the final version is tagged `v1.2-stage3` (adds only `run_grid.py` and this
  README section; the algorithm code is unchanged). Both machines benchmark that tag:

      git fetch --tags
      git checkout v1.2-stage3