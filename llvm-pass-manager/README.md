# llvm-pass-manager

LLVM's legacy pass manager, which runs code generation, does some work for each
pass and function that only timers and crash reports need. The patch leaves it
out where it can't have an effect:

- On Windows there is no signal that asks a running compiler for its stack trace,
  so don't check for one each time a stack trace entry is made or destroyed.
- Look up a pass's timer only if passes are timed.
- Make a time trace entry for each pass only if there is a time trace.

The first is most of it: such entries took 0.6% of the instructions that the
compilers executed for a large app.

Status: no gain shown, at most 0.1% to 0.4%.

Compile commands of a large app's builds on Windows, processor
time against the same toolchain without the patch, three copies of each, with
the standard error:

| | ARM64 | x86-64 |
|---|---|---|
| Release build | -0.11% ± 0.07 | -0.06% ± 0.18 |
| Debug build | -0.08% ± 0.11 | -0.37% ± 0.18 |

The debug figures leave out one very long job whose time depends on what runs
beside it. On x86-64 they are less certain than their error says: in that run,
clang's jobs differed by up to 1.5% between toolchains with the same clang. The
release figures don't have that problem.

All object files of the app are the same with and without the patch.

Tested: 19,001 lit tests of LLVM and Clang with assertions give the same results
with and without the patches (595 fail in both, for tools that weren't built);
IRTests and SupportTests pass. The output of `-ftime-trace`, `-ftime-report` and
`-debug-pass` has the same content.

Repository: `llvm-project`, two commits on swiftlang/llvm-project
`8827b53b4532`.
