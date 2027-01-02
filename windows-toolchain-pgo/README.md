# windows-toolchain-pgo

Builds the Windows Swift toolchain's compilers with profile-guided
optimization, and lists every experiment made on top of it, with its result
and where its patches are. The training workload and the benchmark are both
builds of a large app.

The PGO options for the released toolchains are in compnerd/swift-build
(#1228, #1242). The series here has the options of `utils/build.ps1` that the
experiments need, which go further.

## Results

Processor time of the compile commands of the app's debug and release builds,
each command run with every toolchain within seconds. The first two rows are
against compilers without PGO, the others against compilers with IR-level PGO
unless they say otherwise. Where the objects were compared they were the same
from every toolchain, except from those which also shrink-wrap the app's ARM64
code and from the one with `windows-class-casts`, which changes Swift code.

Copies of one toolchain differ as well, so a single pair of toolchains tells
differences only above about 0.5 to 1% on ARM64 and 0.2% on x86-64. Results
marked * come from three copies of each toolchain, which tell about 0.2%. Those
marked ** too; they are against PGO with the SIL name hashed once, and their
debug figures leave out one very long job whose time depends on what runs beside
it. Those marked *** are like **, but against the second combined toolchain below;
their x86-64 debug figures are uncertain by about 1%. Those marked **** are like
**, but against the third combined toolchain without the row's change. Those marked
***** are like **, but against the third combined toolchain.

| Experiment | ARM64 debug | ARM64 release | x86-64 debug | x86-64 release | Outcome | Patches |
|---|---|---|---|---|---|---|
| IR-level PGO of the compilers | -20.5% | -16.4% | not measured | -17.0% | in use | `swift` here |
| Hash a SIL name once | -2.1% (Swift jobs) | -17.9% | not measured | -13.7% | keep | `sil-lookup-hash` |
| The same, with PGO | -1.5% | -20.0% | -1.6% | -15.2% | keep | `sil-lookup-hash` |
| Layout by block counts | -2.7%* | -2.5%* | -1.3 to -1.6% | -1.9%* | keep | `coff-block-counts` |
| Rarely run blocks placed apart, on the block counts | -0.5%* | -0.9%* | -0.4% | +0.3%* | keep; on x86-64 only with the next row | `coff-block-parts-order` |
| Alignment of hot code, on the row above | none | not measured | -0.2% | -0.8%* | keep on x86-64 | `hot-code-alignment` |
| Alignment, on the block counts alone | not measured | not measured | -0.3%* | -0.2%* | less than the two rows above together: -0.6%*, -0.6%* | `hot-code-alignment` |
| Shrink wrapping | -0.5%* | -1.0%* | -0.4%** | -0.4%** | keep | `windows-shrink-wrapping` |
| Clang's lookup tables merged later | -3.2%** | -1.2%** | -3.9%** | -2.0%** | keep | `clang-deferred-merge` |
| Casts to final Swift classes without a call | -0.3%** | -1.6%** | -0.2%** | -1.9%** | keep | `windows-class-casts` |
| Keys of the Swift compiler's requests hashed inline | -0.8%** | -0.5%** | -1.1%** | -0.7%** | keep | `request-hashing` |
| Call graph not renumbered for each coroutine | one long job halved, others -0.3%** | 0.0%** | one long job halved, others -0.1%** | 0.0%** | keep | `coroutine-split-call-graph` |
| Register pressure limits from a table, a backport | -0.2%** | -0.5%** | -0.1%** | -0.4%** | small gain | `register-pressure-limits` |
| Compilers built for newer processors: ARMv8.2, x86-64-v2 | +0.1%** | +0.1%** | -0.1%** | +0.2%** | no use | none: a compiler option |
| Two slow paths split off by hand, on all rows marked keep | -0.1%*, no gain shown | -0.4%* | not measured | not measured | small gain on ARM64 | `slow-path-splitting` |
| Cost of the first use of a saved register | -0.1%*, no gain shown | +0.4%* | -0.3% | +0.2%* | no use | option `regalloc-csr-first-time-cost=16384` |
| Training on rebuilds too | +0.1%*, no gain shown | +0.6%* | -0.3% | -0.2% | no use on ARM64, little on x86-64 | none: a profile |
| LLVM's IR verifier off in release compilers, with the next two rows | -3.0%*** | -1.6%*** | -3.5%*** | -1.9%*** | open: a choice, see there | `llvm-ir-verifier` |
| Names in module files not read | 0.0%*** | -0.1%*** | -0.1%*** | -0.2%*** | next to nothing | `module-name-table` |
| Faster check for ASCII identifiers | +0.2%*** | +0.1%*** | 0.0%*** | -0.1%*** | no use | `identifier-checks` |
| Cheaper SIL verification | -0.5%*** | -0.8%*** | -0.2%*** | -0.5%*** | small gain | `sil-verifier` |
| SIL pass manager without debug checks | -0.3%*** | -0.5%*** | -0.5%*** | -0.2%*** | small gain | `sil-pass-manager` |
| LLVM pass manager without timers and signal checks | -0.1%*** | -0.1%*** | -0.4%*** | -0.1%*** | no gain shown | `llvm-pass-manager` |
| Source locations compared without a lookup | -0.1%*** | -0.1%*** | +0.4%*** | +0.3%*** | no use | `source-location-order` |
| AST context found without a walk | -0.4%** | -0.2%** | -0.6%** | -0.5%** | keep | `ast-context-lookup` |
| Slow paths split off by the compiler, everywhere | -0.9%**** | -1.1%**** | -0.4%**** | -0.4%**** | keep | `automatic-slow-path-splitting` |
| Faster start of swift-frontend: one search for Visual Studio, swift-syntax linked statically | -1.3%***** | -0.9%***** | -1.3%***** | -0.8%***** | keep | `windows-compiler-start` |
| Cold calls made cheap, hot and cold data apart, no thunks for C runtime calls, import hints: all four together | -0.7%***** | -0.6%***** | -0.5%***** | -0.4%***** | small gain | `cheap-cold-calls`, `coff-static-data-groups`, `coff-import-libcalls`, `coff-import-hints` |
| BOLT for the compilers' images, on the block counts and the faster start; on the fourth combined toolchain -0.7% (debug), -0.4% (release) | not built | not built | -0.4%***** | -0.3%***** | small gain, for Swift only | `bolt-pe` |
| Stricter threshold for hot code in all of LLVM | +0.4%***** | +0.8%***** | -0.3%***** | +0.2%***** | no use | option `profile-summary-cutoff-hot=999000` |

The compile commands of the release build were not run with these:

| Experiment | ARM64 | x86-64 | Outcome | Patches |
|---|---|---|---|---|
| PGO of the driver and the Swift runtime | none in wall time | none in wall time | see below | `swift` here |
| Swift code profiled in the frontend instead, for the SIL optimizer | none in wall time | none in wall time | left out | `swift` here |
| Context-sensitive PGO | -1.2 to -1.6% | -0.9% | left out: -0.25% on the block counts | option `-PGOCSInstrument` |
| Machine function splitting | -0.2 to -0.4% | -0.7% | replaced by the block counts | `coff-machine-function-splitting` |
| Function order alone | -0.8% | -0.6% | part of the block counts | linker option `/order` |
| Ext-TSP placement, cold code for size, hot/cold splitting, with function splitting | -0.6% | -0.8% | left out | options of LLVM |
| Selects to branches by profile | not measured | -0.5% | left out | option of LLVM |
| Split by temperature | +0.2% after a repair | -0.2% before it | closed | `coff-temperature-split` |
| Stricter threshold for hot blocks | none | not measured | closed | `block-layout-hot-threshold` |
| Path cloning, on the block counts | -0.1% | not measured | closed | `path-cloning-block-counts` |
| Block counts for earlier passes | -0.1% modelled | -0.1% modelled | stopped | `early-block-counts` |
| Contextual PGO of LLVM's code generation: a profile for each path of calls, with ThinLTO | +0.8%/+1.1% (debug/release) | not measured | slower: larger code | `contextual-pgo-windows` |
| Code prefetched where a profile says so | at most -0.1% modelled | the processor ignores it | written and tested, not measured: see there | `code-prefetch` |
| Function order for the start of a process, for code that rarely runs | 0.0%/-0.1% (debug/release) | not measured | no gain | `startup-function-order` |
| Targets of indirect calls that the profile runtime lost | +0.1%/0.0% (debug/release) | -0.2%/0.0% | a fix without a gain shown | `indirect-call-targets` |
| Import hints, for the start of a process | -0.1%/-0.1% | -0.2%/0.0% | small gain, by the cycles of a start | `coff-import-hints` |
| Vtable profiles: compare the vtable, not the function | at most -0.06% estimated | at most -0.08% estimated | not built | none |
| Memory in 64 KB pages | at most -0.3% estimated | at most -0.5% estimated | not built | none |

The changes marked "keep", the register cost and the training on rebuilds in
one toolchain, which also had the driver's and the runtime's PGO, against PGO
of the compilers alone. The two that turned out to be of no use on ARM64 are
still in it:

| | ARM64 | x86-64 |
|---|---|---|
| Processor time, debug build | -7.2% | -4.2% |
| Processor time, release build | -25.7% | -18.6% |
| Wall time, clean debug build | -7% | -3% |
| Wall time, clean release build | -37% | -29% |

Most of the gain in release builds comes from `sil-lookup-hash`. It saves more
wall time than processor time, because the jobs it helps most are the ones the
end of the build waits for.

A second combined toolchain has the rows marked "keep", the two slow paths
split by hand and the register pressure limits, and was trained anew. It leaves
out the register cost, the training on rebuilds, and the PGO of the runtime.
Against compilers without PGO, three copies of each for the processor time and
two builds of each for the wall time:

| | ARM64 | x86-64 |
|---|---|---|
| Processor time, debug build | -26% | -25% |
| Processor time, release build | -39% | -36% |
| Wall time, clean debug build with tests | -26% | -16% |
| Wall time, clean release build | -46% | -40% |

More than a third of the debug build on x86-64 is a step that lists the app's
tests, which the compilers don't affect.

The rows marked *** except `identifier-checks`, all together on top of it: -2.9%
(debug) and -2.3% (release) on ARM64, -3.9% and -2.8% on x86-64. Most of that is
`llvm-ir-verifier`.

The third combined toolchain has those rows and the split slow paths as
well, and was trained anew, which gave another -1.7% (debug) and -1.9% (release)
on ARM64 and -0.8% on x86-64. Against compilers without PGO, three copies of each
for the processor time and two builds of each for the wall time:

| | ARM64 | x86-64 |
|---|---|---|
| Processor time, debug build | -31% | -29% |
| Processor time, release build | -43% | -38% |
| Wall time, clean debug build with tests | -38% | -23% |
| Wall time, clean release build | -51% | -43% |
| Wall time, rebuild after an edit of one file | -22% | not measured |

The builds behind these wall times don't write an index store, those of the
second toolchain did: the two tables' wall times can't be compared.

The fourth combined toolchain adds the two rows marked ***** with the faster start and the
four small changes. Against the third, three copies of each: -1.4% (debug) and -1.0%
(release) on ARM64, -1.1% and -0.9% on x86-64. That is less than the two rows
together, on both: on top of the faster start the small changes still help clang, but
hardly swift-frontend. Why isn't known. Together with the third toolchain's figures that
makes, against compilers without PGO:

| Processor time | ARM64 | x86-64 | x86-64, with BOLT |
|---|---|---|---|
| Debug build | -32% | -29% | -30% |
| Release build | -43% | -39% | -39% |

Its wall times, two builds of each, without BOLT. They are within 1 point of the third
toolchain's, as the last step is too small to show in two builds:

| Wall time | ARM64 | x86-64 |
|---|---|---|
| Clean debug build with tests | -39% | -22% |
| Clean release build | -50% | -44% |

Compilers with assertions gain as much from a profile recorded with them:
wall time of a clean debug and release build -24% and -21% on ARM64, -14% and
-21% on x86-64. A profile recorded without assertions gives them 1 to 3%.

A change to the app's build rather than to the toolchain was measured with a
toolchain from these experiments (PGO and `sil-lookup-hash`): with each Swift
module emitted in a build edge of its own, a clean release build takes 59% less
wall time on ARM64 and 48% less on x86-64. It needs more memory. See
`separate-module-emission`.

Another one: a clean build whose tree nobody rebuilds needn't record what a
rebuild would want to know. Without `-incremental` for the Swift driver and with
`-disable-incremental-llvm-codegen` for the frontend, with a toolchain from these
experiments, three builds of each:

| Wall time | ARM64 | x86-64 |
|---|---|---|
| Clean debug build with tests | -14% | -8% |
| Clean release build | -9% | -9% |

Measured again with the fourth combined toolchain and with compilers without PGO, two builds of
each: -15% and -10% (debug and release) on ARM64 and -8% and -11% on x86-64 with the first, -10%,
-7%, -8% and -5% with the second. Building again afterwards compiled nothing.

The compile jobs account for about half of it (processor time -7% in debug and -4%
in release builds). The rest is the driver, which reads the dependency graph of
every imported module for each module it builds, about a second each time. The
objects are the same.

A third one: the compilers look for Visual Studio at each start, clang once and
swift-frontend three times. With `VCToolsInstallDir` set to the directory they find, they
don't. The third combined toolchain with the variable against the same without it:

| Processor time | ARM64 | x86-64 |
|---|---|---|
| Debug build | -1.1% | -1.1% |
| Release build | -0.8% | -0.8% |

For swift-frontend that is in part the same gain as `windows-compiler-start`. The
value has to follow updates of Visual Studio, as nothing checks it.

A runtime built with a compiler's profile is not meant to be shipped: programs
use it too. It was measured only.

## Repositories

- `swift`: 6 commits on swiftlang/swift `3e5bd8df1d2`.
  1. `-PGOInstrument` and `-PGOProfile`
  2. `-PGOAssertions`: PGO for compilers with assertions, to measure it
  3. `-PGOSwift`, `-PGODriver`, `-PGORuntime`
  4. `-PGOLLVMFlags`, `-PGOLinkerFlags`, `-PGOCSInstrument`,
     `-PGOBlockCounts` and others: LLVM's options for the experiments above
  5. Counters of frontend-level profiles on COFF (swiftlang/swift#63164)
  6. No assertion failure on a profile with inconsistent counts

To rebuild the last toolchain's sources: this series and
`sil-lookup-hash/swift-as-measured` on swift, and on llvm-project
`coff-basic-block-sections`, `coff-block-counts`, then
`coff-block-layout-combined`.
