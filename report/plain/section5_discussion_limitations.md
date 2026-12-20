§

In short: running SmartBasket in parallel made it faster only when there was enough work to share. With a small basket (N = 100 items) every parallel version was slower than the normal one-step-at-a-time (sequential) program; the best was 0.76 times its speed. With a large basket (N = 2000 items) the parallel version was about 2.5 times faster on both laptops. All four fixes for race conditions always gave the correct answer. This section explains why, what limits our results, and what a new user of parallel programming can learn from them.

## 5.1. Race Conditions and Debugging Challenges

A race condition happens when two workers change the same value at the same time and one change is lost. Think of two cashiers adding to the same total on one sheet of paper: both read 500, both write 501, and one sale disappears. In our version without any protection (nosync), this happened often. On a 2-core Linux machine the shared counter lost 7.5% of its updates with 2 workers and 54.1% with 6 workers. On Windows (Machine A) it lost 25.9% with 2 workers and 79.8% with 8. All 80 runs with two or more workers gave a wrong answer on the two test laptops [13], [14].

Finding and fixing these problems taught us five practical lessons:

- **A correct answer does not prove the code is safe.** The cheapest-price result was correct in all 30 unprotected runs, but the code can still go wrong at any time. Check the code, not just the output [13].
- **Python's shared values are not fully protected.** multiprocessing.Value has a built-in lock, but it protects reading and writing separately, not "add 1" as one step. It also made the unprotected version slow: it was slower than our version with a proper lock (17.05 s against 9.12 s on Machine A with 4 workers). Use one explicit lock for the whole update.
- **Windows starts every worker from scratch.** Workers do not see the main program's variables, so shared data must be passed to them when they start, and every script needs the line `if __name__ == "__main__":`.
- **A queue can make the program hang.** A worker that sends results through a queue cannot finish until someone reads them [10]. The main program must read the queue while the workers are still running.
- **Laptop timings are noisy.** A hot laptop or a program running in the background changed our times by up to 22%, so we repeated some runs. Comparing every result with the sequential answer caught errors that timing alone would miss.

The safest fix is to avoid sharing in the first place: let each worker send its results back and let only the main program add them up. This is how our queue and map-reduce versions work, and it removes race conditions completely [17].

## 5.2. Bottlenecks: What Slowed the Parallel Version Down

The main cost was getting the workers ready, not the work itself. Almost all of SmartBasket's time goes into matching products: 90.4% for 100 items and 99.4% for 2000 items in a stage-by-stage timing of the sequential program. In theory (Amdahl's law), such a program could run 4 to 6 times faster with 6 workers. In practice we reached at most about 2.5, because of four kinds of overhead [20], [21]:

1. **Starting the workers.** On Windows each worker is a new copy of Python that must start up first. This alone added about 0.25 s, half of the whole run for a small basket, but only about 2% for a large one [11].
2. **Copying the data to every worker.** Each worker gets its own copy of the store catalogues (about 1.2 MB). With 8 workers about 12 MB is packed, sent and unpacked before any matching starts. More workers means more copying.
3. **Steps that still run one at a time.** Preparing the data and adding up the final totals happen in the main program while the workers wait.
4. **Waiting for locks.** When every small update needs the lock, workers spend most of their time waiting. Our lock-per-update version took the lock more than 800,000 times and was up to 13 times slower than the sequential program. Taking the lock once per batch of work (about 16 times instead) removed almost all of this waiting [16], [15].

A simple way to see the overhead is the serial fraction (Karp–Flatt metric): the share of the run that behaves as if it cannot be split. Lower is better.

| Basket size (N) | Serial fraction, Machine A, 4 workers | Serial fraction, Machine B, 4 workers |
| --- | --- | --- |
| 100 | 1.46 | 1.54 |
| 500 | 0.45 | 0.43 |
| 1000 | 0.21 | 0.26 |
| 2000 | 0.26 | 0.26 |

A value above 1 means the parallel version is slower than the sequential one. The value drops sharply as the basket grows, which shows that the overhead is a fixed cost: it hurts small jobs and becomes small for big ones. The work itself was split evenly, since every product is compared with the same 2000 listings.

**Tip for new users:** parallelism is worth it only when each run has several seconds of real work. Below that, the start-up and copying costs eat the gain.

## 5.3. Hardware and Operating-System Effects

The laptop's design mattered more than its raw speed. Machine B ran the sequential program 1.8 times faster than Machine A (10.8 s against 19.7 s for 2000 items), yet both reached about the same best speedup of 2.5.

**How workers are started.** Windows only offers "spawn", which starts every worker from zero and copies the data to it. Linux can use "fork", which clones the main program so the data is already there; newer Python versions avoid plain fork by default because it is unsafe with threads [12], [10]. This is why the same code behaves differently on different systems.

**Fast and slow cores (Machine B).** The i9-13900H has 6 fast "performance" cores and 8 slower "efficiency" cores. Adding workers helped up to 6 (4.40 s) and then made things slower at 8 (4.69 s). The extra workers landed on slow cores, and the whole job waits for the slowest worker.

**Two threads per core (Machine A).** The i5-10210U has 4 real cores that each pretend to be 2 (hyper-threading). Two workers on one core share it, so going from 4 to 8 workers gave only a small gain (speedup 2.24 to 2.53 for 2000 items).

**Heat and clock speed.** A laptop runs one busy core faster than all cores together, and slows down when it gets hot. This gives the sequential program an advantage, and it explains why a run that came last in a long test was up to 22% slower.

**Tip for new users:** do not use more workers than your fast cores. On these laptops 2 workers were best for small jobs; for large jobs the gain was small after 4 workers.

## 5.4. Limitations

Our results come from two Windows laptops and made-up data, so they show a trend, not a general rule.

- **Similar machines.** Both laptops use Intel processors, Windows 11 and Python 3.14.0. We did not test an AMD or Apple processor, Linux, or a cloud server.
- **Made-up data.** Product names were generated by the program, in English only. Real store data with Arabic names and missing barcodes may be slower to match and less accurate.
- **Limited sizes.** The largest basket was 2000 items, the most our data generator allows with 2000 listings per store. The extra-large test (8 stores, 4000 listings) was not run.
- **One kind of scaling test.** We kept the job the same size and added workers. We did not grow the job together with the workers.
- **Not every version at every size.** The unprotected and lock-per-update versions were run only with 100 items, because with 2000 items they would make 16 million shared updates and take hours. Batched lock and queue were run with 2000 items only on Machine B.
- **Noisy timings.** Each test was repeated five times and we report the average, without confidence intervals [22], [23]. Some tests varied by more than 15% between repeats.
- **Fixed batch size.** Work was always sent to the workers in Python's default batch size; other sizes were not tried [25].

§
