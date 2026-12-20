# 5. Discussion and Limitations

In brief: parallel execution of SmartBasket improved performance only when there was a sufficient load. For a small basket (N = 100 items), all the parallel programs were slower than the sequential (one step at a time) program, with the best one reaching 0.76 times its speed. For a large basket (N = 2000 items), the parallel program was approximately 2.5 times faster on both laptops. All four methods for handling race conditions produced correct results. This section discusses these results and the limitations of our study, and gives insights for a beginner in parallel programming.

## 5.1. Race Conditions and Debugging Challenges

A race condition is a situation where two processes update a variable at the same time and one of the updates gets overwritten. An example would be two cashiers updating the same bill on a single piece of paper: both read 500 and both write 501, so one transaction is lost. In our unprotected version (nosync) this happened frequently. The shared counter lost 7.5% of its updates with 2 workers and 54.1% with 6 workers on a 2-core Linux machine, and 25.9% with 2 workers and 79.8% with 8 workers on Windows (Machine A). All 80 executions with two or more workers produced incorrect results on the two test laptops [13], [14].

Our experience in debugging these issues led to the following observations:

- **A correct result does not guarantee a safe program.** Although the cheapest-price result was correct in all 30 unprotected executions, the program may fail at any point. One should check the code rather than only the result [13].

- **Python’s shared variables are not completely safe.** multiprocessing.Value comes with a lock, but this lock protects the read and the write separately, not the whole increment operation. It also slowed the unprotected program down: on Machine A with 4 workers it was slower than our locked version (17.05 s vs 9.12 s). One should use a separate lock for the entire operation.

- **On Windows, each worker process is started fresh.** A worker process does not have access to the variables of the main program, so shared variables must be passed to it when it starts, and the script must contain the `if __name__ == "__main__":` statement.

- **A queue can cause a deadlock.** A worker process that sends results through a queue cannot terminate until those results are read [10]. The main program should therefore read from the queue while the worker processes are still running.

- **Laptop measurements are sensitive.** Because of factors such as a hot laptop or other programs running in the background, our measurements varied by up to 22%, and we had to repeat some experiments. Comparing every result with the sequential program helped us detect errors that would otherwise be hidden by timing variations.

The best way to avoid race conditions is not to share anything. Let each worker process send its results back and let only the main program do the summation. This is what our queue and map-reduce versions do, and it avoids race conditions altogether [17].

## 5.2. Bottlenecks: Factors Causing Slowdown in the Parallel Version

The major bottleneck was preparing the worker processes, not the matching work itself. Most of SmartBasket’s time is spent in product matching (90.4% for 100 items and 99.4% for 2000 items in a stage-wise timing of the sequential program). In theory (Amdahl’s law), such a program could be sped up by a factor of 4 to 6 with 6 workers. In practice, however, we reached at most about 2.5 because of the following types of overhead [20], [21]:

- **Starting the workers.** On Windows, each worker has to be started as a new instance of Python. This part alone added about 0.25 s to the total time, which is half of the run for a small basket but only about 2% for a large one [11].

- **Sending data to the workers.** The store catalogues (about 1.2 MB) are copied to each worker. With 8 workers, about 12 MB has to be packed (serialised), sent and unpacked before the actual matching can begin, and the more workers there are, the more data has to be copied.

- **Sequential parts.** Preparing the data and calculating the final results are done sequentially in the main program, while the workers wait.

- **Lock waiting.** If every small update needs the lock, most of the time is spent waiting for it. The lock-per-update version acquired the lock more than 800,000 times and was up to 13 times slower than the sequential program. Acquiring the lock only once per batch of work (about 16 times instead) almost eliminated this waiting time [16], [15].

An easy measure of this overhead is the serial fraction (Karp–Flatt metric), which shows how much of the execution time behaves as if it were sequential. The lower, the better.

*Table 5. Serial fraction (Karp–Flatt metric) with 4 workers for each basket size.*

|                     |                                            |                                            |
|---------------------|--------------------------------------------|--------------------------------------------|
| **Basket size (N)** | **Serial fraction, Machine A (4 workers)** | **Serial fraction, Machine B (4 workers)** |
| 100                 | 1.46                                       | 1.54                                       |
| 500                 | 0.45                                       | 0.43                                       |
| 1000                | 0.21                                       | 0.26                                       |
| 2000                | 0.26                                       | 0.26                                       |

A value greater than 1 means that the parallel program is slower than the sequential one. The serial fraction decreases quickly as the basket size increases, which indicates that the overhead is roughly constant: it is important for small baskets and becomes small for large ones. The workload itself was distributed equally, as each item is matched against the same 2000 listings.

**Tip for new users:** parallelism is beneficial only if each execution has several seconds of real work. Otherwise, the overhead will dominate.

## 5.3. Hardware and Operating-System Effects

The hardware architecture had a bigger influence than raw performance. Machine B executed the sequential program 1.8 times faster than Machine A (10.8 s vs 19.7 s for 2000 items), but both achieved approximately the same maximum speedup of 2.5.

**Worker start-up.** On Windows, only “spawn” is available, which starts every worker from scratch and copies the data to it. On Linux, “fork” can be used, which creates a clone of the main program, so the data is already present. Newer Python versions do not use plain fork by default because it is not safe with threads [12], [10]. This is why the behaviour differs between platforms.

**Fast and slow cores (Machine B).** The i9-13900H has 6 fast “performance” cores and 8 slower “efficiency” cores. Adding workers helped up to 6 (4.40 s) but made the run slower with 8 workers (4.69 s), because the extra workers were placed on slow cores and the whole job is limited by the slowest worker.

**Two threads per core (Machine A).** The i5-10210U has 4 physical cores, and each appears as two logical cores (hyper-threading). Two workers on one core share it, so increasing from 4 to 8 workers gave only a small improvement (speedup from 2.24 to 2.53 for 2000 items).

**Clock speed and heat.** A laptop runs a single busy core at a higher clock speed than when all cores are busy, and it slows down when it gets hot. This favours the sequential program and also explains why the last run in a long experiment was up to 22% slower.

**Tip for new users:** do not use more workers than you have fast cores. On these laptops, 2 workers were optimal for small problems, and for large problems the improvement was small beyond 4 workers.

## 5.4. Limitations

The experiments were done on two Windows laptops using generated data; hence, the findings indicate a trend rather than a general rule.

- **Similar hardware.** Both laptops are Intel-based and run Windows 11 and Python 3.14.0. No testing was done on cloud servers, Linux, or AMD/Apple processors.

- **Generated data.** The product names were created by the program and are in English only. Real store data with Arabic names and missing barcodes might be slower and less accurate to match.

- **Small scale.** The largest basket was 2000 items, which is the maximum our data generator allows with 2000 listings per store. The extra-large test (8 stores, 4000 listings) was not performed.

- **Single type of scaling test.** Only tests where the job size stays constant and the number of workers increases were done. Growing the job together with the workers was not tested.

- **Not all versions at all sizes.** The unprotected and lock-per-update versions were tested only with 100 items, since with 2000 items they would make 16 million shared updates and take hours to complete. At 2000 items, the batched-lock and queue versions were tested only on Machine B.

- **Variation in timing.** Each test was repeated five times and the average is reported without confidence intervals [22], [23]. Some tests varied by more than 15% between repeats.

- **Constant batch size.** Work was always sent to the workers using Python’s default batch size; other batch sizes were not tested [25].

# 6. Future Work

Future improvements include reducing the start-up cost, reducing the amount of work done per match, and testing on real data and other machines.

- **Start the workers once.** In the real application, the workers and the store data can be loaded once when the server starts and then used for all “Compare” requests. This would remove the 0.25 s start-up from each request.

- **Use shared memory.** Using shared memory, or fork on Linux, would avoid copying 1.2 MB to each worker [10]. The new free-threaded build of Python could also share the data without any copy.

- **Reduce the number of matches.** Currently, every item is matched against every listing. Grouping the listings by barcode, brand or product type first would avoid most of these comparisons [18], [19].

- **Better use of performance cores.** Using smaller batches would let the performance cores take more tasks than the efficiency cores [25].

- **Parallel construction of store data.** The index of each store can be built by a separate worker, as proposed in Stage 1.

- **More extensive testing.** Run the extra-large size, grow the job together with the workers, test on AMD, Apple and Linux machines, and test on a many-core cloud server such as AWS EC2, the platform named in our funding application. Confidence intervals should also be reported [22], [23].

- **Real store data.** Use real price data from Ninja, Lulu, Panda and Othaim, add Arabic names and barcode matching, and report matching accuracy along with speed [3], [4].
