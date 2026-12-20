§

The next steps are to cut the start-up cost, do less work per match, and test on real data and other machines.

1. **Start the workers once.** In the real app, the workers and store data can be loaded once when the server starts and reused for every "Compare" request. This removes the 0.25 s start-up from each request.
2. **Share the data instead of copying it.** Shared memory or fork on Linux would avoid copying 1.2 MB to every worker [10]. Python's new free-threaded build could share it with no copy at all.
3. **Skip impossible matches.** Today every item is compared with every listing. Grouping listings by barcode, brand or product type first would skip most comparisons [18], [19].
4. **Give more work to fast cores.** Smaller batches would let performance cores take more tasks than efficiency cores [25].
5. **Build the store data in parallel.** Each store's index can be prepared by its own worker, as planned in Stage 1.
6. **Test more widely.** Run the extra-large size, grow the job with the workers, add AMD, Apple and Linux machines, and try a many-core cloud server such as AWS EC2, the platform in our funding application. Report confidence intervals [22], [23].
7. **Use real store data.** Collect real prices from Ninja, Lulu, Panda and Othaim, add Arabic names and barcode matching, and report matching accuracy next to speed [3], [4].

§
