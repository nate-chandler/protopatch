# batches-sized-by-source

A prototype of a rule of the Swift driver's own for batch mode: a hidden
option, `-driver-batch-source-size-limit <bytes>`, with which the driver
compiles a module in as many swift-frontend processes (batches) as its source
calls for and spreads the source evenly over them. Today the driver cuts a
module into max(`-j`, files / 25) batches of equal file counts, so a module of
a few small files gets a process for each file, and every process first loads
everything the module imports. With the option the number of batches is source
/ limit, rounded up, where a file counts as its size and 4,096 bytes of its
own; it is never more than today's and never fewer than files / 25. It is
computed over the files a pass compiles, so an incremental build gets the
batches that fit what it recompiles, which a count from the build system
cannot give. The batches are formed by size (the largest file first, each to
the batch with the least source so far). Without the option nothing changes.

**Parked** since 2026-12-10, and not proposed upstream. The work it came
from is about batch counts informed by the build graph, which a rule in the
driver does not see; the prototype stays as it is and is
not worked on.

Its row in the build-time report is "Batches sized by source in swift-driver".
The numbers there are computed, not timed: for the clean build of the app measured a limit of
270,000 bytes gives about the batches of the planner's size rule, which was
timed as a plan file. No build of the app has been made with the patched driver.

Repositories, in the order to apply them:

- `swift-driver`: on `053868d4`, the driver of the toolchains which the app's
  builds were measured with.

Apply with `bin/protopatch apply batches-sized-by-source <checkout> --repo
swift-driver`.

What was checked (macOS, 2026-12-10): the driver's suite `CompileJobTests`
passes, 37 tests, one of them new; the other suites were not run. On a made-up
module of twelve files the option forms five batches with the large file alone
where the default forms six pairs, and after three files were touched it
starts one process where the default starts three.

Open:

- the limit's value: the fits for macOS and Windows differ by a factor of
  two, and a rebuild of a few files would want a smaller limit than a clean
  build;
- whether it should be the default or stay an option;
- the entry in swift's `Options.td`, from which `Options.swift` is generated
  (it is edited by hand here);
- a Windows build of the driver.
