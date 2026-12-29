# coroutine-split-call-graph

LLVM's `LazyCallGraph` renumbered the rest of the module's call graph each time
a coroutine was split, so a module with many Swift `async` functions took time
proportional to coroutines times functions. The patch counts positions from the
nearer end of the sequence, so a split changes no other position.

Status: measured, worth keeping. It helps one kind of file a lot and the others
not at all. In a large app's debug build, processor time of the compile
commands on Windows:

| | ARM64 | x86-64 |
|---|---|---|
| A generated file that lists 28,105 tests | 260 to 122 s | 249 to 109 s |
| All other jobs, debug build | -0.33% ± 0.07 | -0.07% ± 0.13 |
| All jobs, release build | 0.00% ± 0.07 | -0.04% ± 0.08 |

(The first row is the mean of three runs, side by side with other jobs.) That
file is compiled alone near the end of the build, so the rest of the build waits
for it.

All object files of the app are the same with and without the patch.

Tested: LLVM's call graph and CGSCC unit tests with a new one, 1,298 lit tests
of the passes that use the graph, and 1,749 random sequences of updates against
the old numbering.

Repository: `llvm-project`, one commit on swiftlang/llvm-project `8827b53b4532`.
It applies to LLVM's main at `d93fb0753b02` too.
