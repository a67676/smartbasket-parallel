# Discussion, Limitations and Future Work

Parallelism paid off only once the matching work was large enough to hide the cost of starting processes. At N = 100 every parallel run was slower than the sequential program (best speedup 0.76). At N = 2000 map-reduce reached 2.46 on Machine B (p = 6) and 2.53 on Machine A (p = 8). Correctness was never in doubt: every run of the four fixes matched the sequential result, and only the unsynchronised mode produced wrong answers. This section explains these results, states the limits of the study and proposes future work. Reference numbers follow the combined list from Stage 2.

## Race conditions and debugging challenges

The races in the nosync mode were real and grew with the number of processes. On a 2-core Linux machine the shared counter lost 7.5% of its updates at p = 2 and 54.1% at p = 6. On Windows the losses were larger: on Machine A (Stage 3) the counter lost 25.9% at p = 2 and 79.8% at p = 8. All 80 nosync runs with p ≥ 2 on the two benchmark machines were WRONG, and on Machine A one run at p = 8 also gave a wrong store total. Both shared-counter and store-total errors are read-modify-write races, and the cheapest-price update is a check-then-act race across two variables, the patterns Netzer and Miller and Lu et al. describe \[31\], \[33\].

Several parts of the work were harder to debug than the races themselves:

- **Absence of errors is not proof of safety.** cheapest\_price and cheapest\_store were correct in all 30 nosync runs, and store\_totals failed in only 1 of 10 runs at p = 2. A race that rarely shows still exists, so we judged safety from the code, not from passing runs \[31\].
- **The built-in lock of multiprocessing.Value is misleading.** It protects the read and the write separately, not counter.value += 1 as a whole. It also makes nosync slow: each += takes that hidden lock twice, so nosync was slower than the explicit lock mode, which takes one lock per update, on both machines (p = 4: 9.15 s against 5.83 s on Machine B, 17.05 s against 9.12 s on Machine A). The lock modes therefore create their variables with lock=False and use one explicit lock.
- **Windows starts workers with spawn.** Global variables are not inherited, so shared objects had to be passed through the pool’s initializer, and every script needs the if **name** == “**main**” guard.
- **A queue can block the program.** A worker that has put items on a queue does not exit until they are read \[14\]. The parent therefore reads with map\_async while the workers run, and checks for worker errors so it never waits forever.
- **Timing is noisy on laptops.** Heat and background programs changed results between runs. On Machine B, mapreduce at N = 2000 was up to 22% slower when it ran last in a long command, and two runs were discarded and repeated (recorded in results/README.md). Every run was also checked automatically against the sequential result, which caught errors that timing alone would hide.

The main lesson is that the safest fixes remove shared updates rather than protect them. The queue and map-reduce modes have one writer, the parent, so neither race pattern can occur, which matches the advice of Hoare and Lee \[11\], \[12\].

## Bottlenecks

The limit on speedup came from parallel overhead, not from the sequential part of the code. A per-stage profile of smartbasket\_sequential.py (one run per size, M = 4, C = 2000) shows that matching takes 90.4% of the time at N = 100 and 99.4% at N = 2000. Building the trigram index takes 9.4% and 0.6%, and steps 2–6 take only 0.1–0.2%. With Amdahl’s law, these shares allow a speedup of about 4.0 at p = 6 for N = 100 and about 5.8 for N = 2000. The measured speedups were 0.57 and 2.46 (Machine B, map-reduce), so most of the lost time is overhead that Amdahl’s law does not model \[7\], \[9\].

The experimentally determined serial fraction (Karp–Flatt metric, e) shows this overhead directly. A fixed e would mean a fixed sequential part; a falling e with N and a rising e with p mean overhead that is fixed per process.

| N | Work (comparisons) | e at p = 4, Machine A | e at p = 4, Machine B |
| --- | --- | --- | --- |
| 100 | 0.8 M | 1.46 | 1.54 |
| 500 | 4 M | 0.45 | 0.43 |
| 1000 | 8 M | 0.21 | 0.26 |
| 2000 | 16 M | 0.26 | 0.26 |

At N = 100, e is above 1, which means the parallel version is slower than the sequential one. It falls by a factor of about six as N grows, then levels off. At N = 2000 it still rises with p on Machine B (0.19 at p = 2 to 0.35 at p = 8). We identify four sources of this overhead:

1. **Process start-up.** On Windows each worker is a new Python interpreter that must start and import the modules. Batched lock, queue and map-reduce were 0.24–0.27 s slower than the sequential program even at p = 1. At N = 100 this is about half of the whole run; at N = 2000 it is about 2%. Starting a process costs far more than starting a thread \[38\], \[39\].
2. **Data copied to every worker.** The pool initializer pickles the trigram index of all M × C listings (about 1.2 MB) and the basket’s trigrams (up to 0.3 MB) and sends a full copy to each worker. Each worker then unpickles it into its own Python sets. At p = 8 about 12 MB is serialised and rebuilt for every run. This cost grows with p, not with N, which is why the README chose to grow N rather than C.
3. **Sequential steps in the parent.** Index building and steps 2–6 stay in the parent, and the parent also collects 400 to 8,000 results and combines them. These parts are small in the sequential profile, but they run while the workers are idle or not yet started.
4. **Synchronisation.** Lock contention was the largest overhead in Assignment 2: the lock-per-update mode took the lock more than 800,000 times and reached an e of about 14.8 at p = 4–8. Batching the lock to about 4 × p acquisitions removed almost all of it, as lock coarsening predicts \[32\], \[34\]. At N = 2000 the three practical fixes performed within about 10% of each other on Machine B, so the choice of synchronisation no longer limited speedup once updates were rare.

The tasks themselves were well balanced: every (item, store) pair compares against the same C = 2000 listings, so no worker received much more work than another. Imbalance came from the hardware instead, as the next section explains.

## Hardware and operating-system effects

The two machines reached almost the same best speedup (about 2.5) although Machine B ran the sequential program 1.8 times faster (10.8 s against 19.7 s at N = 2000). The ceiling was therefore set by the program’s overhead and the cores’ layout, not by raw CPU speed.

**Process start method.** Windows supports only spawn, so each worker starts a fresh interpreter and receives its data by pickling. This is the start-up and copying cost described above, and it is fixed per process. On Linux, fork creates the child as a copy of the parent, so the index would not need to be pickled; Python now avoids plain fork by default because it is unsafe with threads \[37\], \[14\]. The nosync experiment in Assignment 2 ran on Linux and the benchmark on Windows, so the two sets of times are not directly comparable.

**Performance and efficiency cores (Machine B).** The i9-13900H has 6 performance cores and 8 slower efficiency cores. At N = 2000, map-reduce improved up to p = 6 (4.40 s) and became slower at p = 8 (4.69 s). Beyond six workers, Windows places some of them on efficiency cores, and since every task does the same work, the pool waits for the slowest workers. lock\_batched at p = 8 was also the least stable result: 4.65 s to 8.65 s across four runs, with a variation of 19% inside one run.

**Hyper-threading (Machine A).** The i5-10210U has 4 physical cores and 8 logical ones. Two threads on one core share its execution units, so workers beyond four add little. At N = 2000 the speedup rose from 2.24 at p = 4 to 2.53 at p = 8; at N = 1000 it fell from 2.67 at p = 6 to 2.49 at p = 8.

**Clock frequency and heat.** Laptop processors run a single busy core faster than all cores together, and slow down when they heat up. This gives the sequential baseline an advantage that grows with p. It also explains two odd results: map-reduce at p = 1 on Machine A was slightly faster than the sequential program at N = 1000 and 2000 (efficiency 104–106%), which is run-to-run variation, not a real gain, and the 22% slowdown of runs that came last in a long command.

## Limitations

The results describe two Windows laptops and one synthetic workload, so they should not be read as general limits of parallel matching.

- **Two similar machines.** Both are Intel laptops on Windows 11 with Python 3.14.0. The plan asked for a clearly different processor, such as Apple M-series or AMD, and a Linux machine with fork; neither was available, and no cloud machine was used.
- **Synthetic data.** Product names are generated from a fixed seed, are in English only, and follow five naming styles. Real store data, with Arabic names, missing barcodes and messier text, was not tested, so the matching accuracy and the cost per comparison may differ in practice.
- **Limited input range.** N stops at 2000 because the generator cannot pick more basket items than C. The optional XXL size (N = 2000, M = 8, C = 4000) was not run, and C was not increased.
- **Strong scaling only.** The input stays fixed while p grows. We did not test weak scaling, where the input grows with p.
- **Not every mode at every size.** nosync and lock-per-update were run only at N = 100, because each makes one shared update per comparison (16 million at N = 2000). lock\_batched and queue were run at N = 2000 only on Machine B.
- **Measurement noise.** Each setting was repeated five times and reported as a mean, without confidence intervals \[6\], \[10\]. Some settings varied by more than 15% between repeats (for example 32% for map-reduce at N = 500, p = 2 on Machine A), and runs affected by heat or background programs were repeated by hand. Each mode at N = 2000 has its own sequential baseline, measured minutes apart (10.2–10.9 s on Machine B), so small differences between modes are within the noise.
- **Fixed task size.** The chunk size was always Python’s default of N × M / 4p tasks; other values were not tested \[36\].

## Future work

The next steps aim first at removing the per-run overhead, then at doing less work per match, and finally at testing on real data and other hardware.

1. **Keep the worker pool alive.** In the real app, the pool and the store indexes could be created once when the server starts and reused for every “Compare” request. This removes the 0.24–0.27 s start-up from each request, the main reason small baskets were slower in parallel.
2. **Share the index instead of copying it.** Placing the index in shared memory (multiprocessing.shared\_memory) \[14\], or using fork or forkserver on Linux, would avoid pickling about 1.2 MB for every worker. A free-threaded Python build \[38\] would let threads share the index with no copy at all; we would compare it with multiprocessing on the same workload.
3. **Do fewer comparisons.** Every item is now compared with every listing. Blocking by barcode, brand or product type, or prefix filtering on the trigram sets, would skip most pairs that cannot match \[18\], \[27\], \[3\]. This changes the N × M × C cost itself, not only how it is shared.
4. **Balance work across unequal cores.** Smaller chunks or imap\_unordered would let fast performance cores take more tasks than efficiency cores, which may remove the slowdown past p = 6 on Machine B \[26\], \[36\].
5. **Parallelise the remaining sequential part.** Each store’s trigram index can be built in its own process, as planned in Stage 1.
6. **Wider experiments.** Run the XXL size and a weak-scaling test, add an AMD or Apple processor and a Linux machine, and use more cores through cloud credits such as AWS EC2, the platform named in our funding application. Report confidence intervals and pin the machine’s power mode \[6\], \[10\].
7. **Real store data.** Test with prices collected from Ninja, Lulu, Panda and Othaim, add Arabic names and barcode matching, and report matching accuracy next to speedup \[23\], \[25\].
