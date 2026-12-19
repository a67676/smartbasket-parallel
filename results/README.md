# Assignment 2 results – Machine B (i9-13900H)

Machine B: 13th Gen Intel(R) Core(TM) i9-13900H, 14 cores (6 performance + 8 efficiency),
20 logical cores, 16 GB RAM, Windows 11, Python 3.14.0. Windows only reports
"Intel64 Family 6 Model 186" in the CSVs, so the CPU name is written here by hand.

---- the command output ----

PS C:\Users\Najah\OneDrive\المستندات\GitHub\smartbasket-parallel> python benchmark.py
CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel
Logical cores: 20
RAM: 15.7 GB
OS: Windows-11-10.0.26300-SP0
Python: 3.14.0
N=100, M=4, C=2000, seed=42, p=[1, 2, 4, 6, 8], repeats=5 (nosync 10), timer=time.perf_counter()
sequential   p=1  mean=0.5149s  correct=5/5
nosync       p=1  mean=1.1884s  correct=10/10
nosync       p=2  mean=2.8842s  correct=0/10
nosync       p=4  mean=9.1467s  correct=0/10
nosync       p=6  mean=9.8630s  correct=0/10
nosync       p=8  mean=10.7789s  correct=0/10
lock         p=1  mean=1.1255s  correct=5/5
lock         p=2  mean=2.7121s  correct=5/5
lock         p=4  mean=5.8255s  correct=5/5
lock         p=6  mean=6.3373s  correct=5/5
lock         p=8  mean=6.7679s  correct=5/5
lock_batched p=1  mean=0.7739s  correct=5/5
lock_batched p=2  mean=0.6908s  correct=5/5
lock_batched p=4  mean=0.8490s  correct=5/5
lock_batched p=6  mean=1.1598s  correct=5/5
lock_batched p=8  mean=1.5036s  correct=5/5
queue        p=1  mean=0.7816s  correct=5/5
queue        p=2  mean=0.6962s  correct=5/5
queue        p=4  mean=0.8838s  correct=5/5
queue        p=6  mean=1.1644s  correct=5/5
queue        p=8  mean=1.4335s  correct=5/5
mapreduce    p=1  mean=0.7558s  correct=5/5
mapreduce    p=2  mean=0.6737s  correct=5/5
mapreduce    p=4  mean=0.8678s  correct=5/5
mapreduce    p=6  mean=1.1655s  correct=5/5
mapreduce    p=8  mean=1.5291s  correct=5/5
Saved to results/benchmark.csv

# Stage 3 results – Machine A (i5-10210U)

Machine A: Intel(R) Core(TM) i5-10210U CPU @ 1.60GHz, 4 physical cores, 8 logical processors, approximately 7.8 GB RAM, Windows 11 Home (Build 26300), Python 3.14.0.

Settings for every run: M = 4, C = 2000, seed = 42, p = 1, 2, 4, 6, 8, 5 repeats.

| File | What it is | Use |
| --- | --- | --- |
| `stage3_A_N100.csv` | sequential + mapreduce, N = 100 | Results |
| `stage3_A_N500.csv` | sequential + mapreduce, N = 500 | Results |
| `stage3_A_N1000.csv` | sequential + mapreduce, N = 1000 | Results |
| `stage3_A_N2000.csv` | sequential + mapreduce, N = 2000 | Results |

All five process configurations (p = 1, 2, 4, 6, 8) are included in the updated MapReduce results for each input size. The original sequential baseline results were retained.

# Stage 3 results – Machine B (i9-13900H)

Machine B: 13th Gen Intel(R) Core(TM) i9-13900H, 14 cores (6 performance + 8 efficiency),
20 logical cores, 16 GB RAM, Windows 11, Python 3.14.0. Windows only reports
"Intel64 Family 6 Model 186" in the CSVs, so the CPU name is written here by hand.

Settings for every run: M = 4, C = 2000, seed = 42, p = 1, 2, 4, 6, 8, 5 repeats.
Experiment 2 (all modes at N = 100) is not repeated on this machine: the Assignment 2 run above
(`benchmark.csv`) was made on it with the same settings.

| File | What it is | Use |
| --- | --- | --- |
| `stage3_B_N100.csv` | sequential + mapreduce, N = 100 | Results |
| `stage3_B_N500.csv` | sequential + mapreduce, N = 500 | Results |
| `stage3_B_N1000.csv` | sequential + mapreduce, N = 1000 | Results |
| `stage3_B_N2000_lock_batched.csv` | sequential + lock_batched, N = 2000, run alone | Results |
| `stage3_B_N2000_queue.csv` | sequential + queue, N = 2000, run alone | Results |
| `stage3_B_N2000_mapreduce.csv` | sequential + mapreduce, N = 2000, run alone | Results |
| `stage3_B_N2000_combined.csv` | all three fixes at N = 2000 in one command | Limitations only (run-order / heat effect) |

Every row in every file is `CORRECT`.

## Run 1 – N = 100, 500, 1000 (and a first N = 2000 attempt)

The N = 2000 part of this run was discarded: its sequential baseline (15.1 s) was far above the
expected ~11 s and the timings were irregular, so it was rerun (Run 2). Its CSV was overwritten
and no longer exists; the output is kept here only as a record.

---- the command output ----

PS C:\Users\Najah\OneDrive\المستندات\GitHub\smartbasket-parallel> py -3.14 run_grid.py --machine B --only 1
Python 3.14.0 (C:\Program Files\Python314\python.exe)

>>> [Experiment 1] benchmark.py -p 1 2 4 6 8 --seed 42 -m 4 -c 2000 --modes mapreduce -n 100 --csv results/stage3_B_N100.csv
CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel
Logical cores: 20
RAM: 15.7 GB
OS: Windows-11-10.0.26300-SP0
Python: 3.14.0
N=100, M=4, C=2000, seed=42, p=[1, 2, 4, 6, 8], repeats=5 (nosync 10), timer=time.perf_counter()
sequential   p=1  mean=0.5437s  correct=5/5
mapreduce    p=1  mean=0.7280s  correct=5/5
mapreduce    p=2  mean=0.6327s  correct=5/5
mapreduce    p=4  mean=0.7651s  correct=5/5
mapreduce    p=6  mean=0.9622s  correct=5/5
mapreduce    p=8  mean=1.3323s  correct=5/5
Saved to results/stage3_B_N100.csv

>>> [Experiment 1] benchmark.py -p 1 2 4 6 8 --seed 42 -m 4 -c 2000 --modes mapreduce -n 500 --csv results/stage3_B_N500.csv
CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel
Logical cores: 20
RAM: 15.7 GB
OS: Windows-11-10.0.26300-SP0
Python: 3.14.0
N=500, M=4, C=2000, seed=42, p=[1, 2, 4, 6, 8], repeats=5 (nosync 10), timer=time.perf_counter()
sequential   p=1  mean=2.7743s  correct=5/5
mapreduce    p=1  mean=2.9320s  correct=5/5
mapreduce    p=2  mean=1.7560s  correct=5/5
mapreduce    p=4  mean=1.5841s  correct=5/5
mapreduce    p=6  mean=1.6017s  correct=5/5
mapreduce    p=8  mean=1.8022s  correct=5/5
Saved to results/stage3_B_N500.csv

>>> [Experiment 1] benchmark.py -p 1 2 4 6 8 --seed 42 -m 4 -c 2000 --modes mapreduce -n 1000 --csv results/stage3_B_N1000.csv
CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel
Logical cores: 20
RAM: 15.7 GB
OS: Windows-11-10.0.26300-SP0
Python: 3.14.0
N=1000, M=4, C=2000, seed=42, p=[1, 2, 4, 6, 8], repeats=5 (nosync 10), timer=time.perf_counter()
sequential   p=1  mean=5.8564s  correct=5/5
mapreduce    p=1  mean=6.0474s  correct=5/5
mapreduce    p=2  mean=3.5274s  correct=5/5
mapreduce    p=4  mean=2.6081s  correct=5/5
mapreduce    p=6  mean=2.4864s  correct=5/5
mapreduce    p=8  mean=2.6953s  correct=5/5
Saved to results/stage3_B_N1000.csv

>>> [Experiment 1] benchmark.py -p 1 2 4 6 8 --seed 42 -m 4 -c 2000 --modes lock_batched queue mapreduce -n 2000 --csv results/stage3_B_N2000.csv
CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel
Logical cores: 20
RAM: 15.7 GB
OS: Windows-11-10.0.26300-SP0
Python: 3.14.0
N=2000, M=4, C=2000, seed=42, p=[1, 2, 4, 6, 8], repeats=5 (nosync 10), timer=time.perf_counter()
sequential   p=1  mean=15.1460s  correct=5/5
lock_batched p=1  mean=14.5196s  correct=5/5
lock_batched p=2  mean=11.3094s  correct=5/5
lock_batched p=4  mean=7.5183s  correct=5/5
lock_batched p=6  mean=4.7134s  correct=5/5
lock_batched p=8  mean=8.6493s  correct=5/5
queue        p=1  mean=16.6340s  correct=5/5
queue        p=2  mean=10.9740s  correct=5/5
queue        p=4  mean=9.4074s  correct=5/5
queue        p=6  mean=9.0894s  correct=5/5
queue        p=8  mean=5.6053s  correct=5/5
mapreduce    p=1  mean=15.1539s  correct=5/5
mapreduce    p=2  mean=11.4606s  correct=5/5
mapreduce    p=4  mean=8.1930s  correct=5/5
mapreduce    p=6  mean=8.2131s  correct=5/5
mapreduce    p=8  mean=8.7987s  correct=5/5
Saved to results/stage3_B_N2000.csv

Grid finished in 17.9 min

## Run 2 – N = 2000, three fixes in one command → `stage3_B_N2000_combined.csv`

Saved as `stage3_B_N2000.csv` and renamed afterwards. Used only to show the run-order effect:
mapreduce ran last and was up to 22% slower than when it ran alone (Run 3).

---- the command output ----

PS C:\Users\Najah\OneDrive\المستندات\GitHub\smartbasket-parallel> py -3.14 benchmark.py -p 1 2 4 6 8 --seed 42 -m 4 -c 2000 --modes lock_batched queue mapreduce -n 2000 --csv results/stage3_B_N2000.csv
CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel
Logical cores: 20
RAM: 15.7 GB
OS: Windows-11-10.0.26300-SP0
Python: 3.14.0
N=2000, M=4, C=2000, seed=42, p=[1, 2, 4, 6, 8], repeats=5 (nosync 10), timer=time.perf_counter()
sequential   p=1  mean=10.9280s  correct=5/5
lock_batched p=1  mean=10.8043s  correct=5/5
lock_batched p=2  mean=6.6502s  correct=5/5
lock_batched p=4  mean=4.7174s  correct=5/5
lock_batched p=6  mean=4.3090s  correct=5/5
lock_batched p=8  mean=4.6503s  correct=5/5
queue        p=1  mean=11.6299s  correct=5/5
queue        p=2  mean=7.0084s  correct=5/5
queue        p=4  mean=5.0406s  correct=5/5
queue        p=6  mean=4.8263s  correct=5/5
queue        p=8  mean=4.6504s  correct=5/5
mapreduce    p=1  mean=11.9912s  correct=5/5
mapreduce    p=2  mean=7.2555s  correct=5/5
mapreduce    p=4  mean=6.1284s  correct=5/5
mapreduce    p=6  mean=5.6770s  correct=5/5
mapreduce    p=8  mean=5.6711s  correct=5/5
Saved to results/stage3_B_N2000.csv

## Run 3 – N = 2000, mapreduce alone → `stage3_B_N2000_mapreduce.csv`

Saved as `stage3_B_N2000_mrcheck.csv` and renamed afterwards.

---- the command output ----

PS C:\Users\Najah\OneDrive\المستندات\GitHub\smartbasket-parallel> py -3.14 benchmark.py -p 1 2 4 6 8 --seed 42 -m 4 -c 2000 --modes mapreduce -n 2000 --csv results/stage3_B_N2000_mrcheck.csv
CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel
Logical cores: 20
RAM: 15.7 GB
OS: Windows-11-10.0.26300-SP0
Python: 3.14.0
N=2000, M=4, C=2000, seed=42, p=[1, 2, 4, 6, 8], repeats=5 (nosync 10), timer=time.perf_counter()
sequential   p=1  mean=10.8263s  correct=5/5
mapreduce    p=1  mean=11.0050s  correct=5/5
mapreduce    p=2  mean=6.4431s  correct=5/5
mapreduce    p=4  mean=4.7974s  correct=5/5
mapreduce    p=6  mean=4.4033s  correct=5/5
mapreduce    p=8  mean=4.6850s  correct=5/5
Saved to results/stage3_B_N2000_mrcheck.csv

## Run 4 – N = 2000, queue alone → `stage3_B_N2000_queue.csv`

The lock_batched step in the same command was discarded: p = 4, 6 and 8 were much slower than in
every other run, while sequential, p = 1 and p = 2 were normal, which points to another program
using the CPU at the time. Its file was overwritten by Run 5.

---- the command output ----

PS C:\Users\Najah\OneDrive\المستندات\GitHub\smartbasket-parallel> py -3.14 run_grid.py --machine B --only 1 --step 4 5
Python 3.14.0 (C:\Program Files\Python314\python.exe)

>>> Step 4 [Experiment 1] benchmark.py -p 1 2 4 6 8 --seed 42 -m 4 -c 2000 --modes lock_batched -n 2000 --csv results/stage3_B_N2000_lock_batched.csv
CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel
Logical cores: 20
RAM: 15.7 GB
OS: Windows-11-10.0.26300-SP0
Python: 3.14.0
N=2000, M=4, C=2000, seed=42, p=[1, 2, 4, 6, 8], repeats=5 (nosync 10), timer=time.perf_counter()
sequential   p=1  mean=11.1194s  correct=5/5
lock_batched p=1  mean=11.7317s  correct=5/5
lock_batched p=2  mean=7.0688s  correct=5/5
lock_batched p=4  mean=6.7184s  correct=5/5
lock_batched p=6  mean=7.9639s  correct=5/5
lock_batched p=8  mean=8.4393s  correct=5/5
Saved to results/stage3_B_N2000_lock_batched.csv

Cooling down for 180 s before the next step. Leave the laptop idle (Ctrl+C stops the grid)...
  180 s left
  150 s left
  120 s left
  90 s left
  60 s left
  30 s left

>>> Step 5 [Experiment 1] benchmark.py -p 1 2 4 6 8 --seed 42 -m 4 -c 2000 --modes queue -n 2000 --csv results/stage3_B_N2000_queue.csv
CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel
Logical cores: 20
RAM: 15.7 GB
OS: Windows-11-10.0.26300-SP0
Python: 3.14.0
N=2000, M=4, C=2000, seed=42, p=[1, 2, 4, 6, 8], repeats=5 (nosync 10), timer=time.perf_counter()
sequential   p=1  mean=10.2441s  correct=5/5
queue        p=1  mean=11.5409s  correct=5/5
queue        p=2  mean=6.8688s  correct=5/5
queue        p=4  mean=5.0193s  correct=5/5
queue        p=6  mean=4.6409s  correct=5/5
queue        p=8  mean=4.7556s  correct=5/5
Saved to results/stage3_B_N2000_queue.csv

Finished in 11.7 min

## Run 5 – N = 2000, lock_batched alone → `stage3_B_N2000_lock_batched.csv`

p = 2, 4 and 6 agree with the lock_batched rows of Run 2. p = 8 is slow again (7.87 s); across
the four lock_batched runs at N = 2000, p = 8 ranged from 4.65 s to 8.65 s, while queue and
mapreduce stayed stable at p = 8.

---- the command output ----

PS C:\Users\Najah\OneDrive\المستندات\GitHub\smartbasket-parallel> py -3.14 run_grid.py --machine B --only 1 --step 4
Python 3.14.0 (C:\Program Files\Python314\python.exe)

>>> Step 4 [Experiment 1] benchmark.py -p 1 2 4 6 8 --seed 42 -m 4 -c 2000 --modes lock_batched -n 2000 --csv results/stage3_B_N2000_lock_batched.csv
CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel
Logical cores: 20
RAM: 15.7 GB
OS: Windows-11-10.0.26300-SP0
Python: 3.14.0
N=2000, M=4, C=2000, seed=42, p=[1, 2, 4, 6, 8], repeats=5 (nosync 10), timer=time.perf_counter()
sequential   p=1  mean=10.4722s  correct=5/5
lock_batched p=1  mean=11.3369s  correct=5/5
lock_batched p=2  mean=6.3943s  correct=5/5
lock_batched p=4  mean=4.5753s  correct=5/5
lock_batched p=6  mean=4.8169s  correct=5/5
lock_batched p=8  mean=7.8692s  correct=5/5
Saved to results/stage3_B_N2000_lock_batched.csv

Finished in 4.1 min
