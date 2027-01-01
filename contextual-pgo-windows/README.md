# contextual-pgo-windows

LLVM's contextual PGO (compiler-rt's `ctx_profile`) counts blocks separately for each path of
calls below a root function. ThinLTO then inlines in a copy of the code for each root, with counts
that stay right. Upstream it is made for Linux servers: the runtime has no output of its own, there
is no tool to merge profiles, and the contextual profile replaces the ordinary one.

This series makes it usable for programs that run and end, on Windows and macOS, x86-64 and ARM64:

- the runtime writes a file when the process ends (`LLVM_CTX_PROFILE_FILE`), with a limit for its
  memory and recursion folded;
- `llvm-ctxprof-util merge` adds up the files of many processes, and can make each function that the
  root calls through a pointer a root of its own (LLVM's pass manager calls the passes that way);
- the contextual profile is used together with the ordinary IR profile, which stays in force outside of
  the roots; the program's summary decides what is hot.

Status: works, measured, and slower: closed. Recorded and used for LLVM's code generation, in which the compilers
spend 13 to 15% of their instructions.

`llc` on ARM64 macOS, ThinLTO, trained on 48 compilations and measured on 12 others, 60 roots:

| | instructions | code |
|---|---|---|
| ordinary ThinLTO with the IR profile | 0 | 29.6 MB |
| the same, `-profile-summary-cutoff-hot=999000` | -1.7% | 34.7 MB |
| contextual profile with that option | -2.3% | 54.4 MB |

So contexts save about 0.6% of the instructions for 57% more code. Three times as much comes from an
option that LLVM has already: it takes the code with 99.9% of the counts for hot, not that with 99%.

In cycles that was no gain on the Mac either: +0.2% for the option, +0.8% for contexts with it.

On Windows ARM64 (Neoverse N2), three toolchains whose compilers are linked with ThinLTO and the same IR profile,
without block counts. Processor time of a large app's compile commands and, apart from them, of code
generation alone from the same bitcode; three copies of each, all object files the same:

| | code generation, debug | code generation, release | whole compile, debug | whole compile, release |
|---|---|---|---|---|
| 99.9% of the counts are hot, against 99% | +3.2% | +2.7% | +6.8% | +7.2% |
| contexts, against the row above | +2.6% | +1.0% | +0.8% | +1.1% |

The standard errors are 0.05 to 0.3%. LLVM's DLL has 118 MB with contexts and 86 MB without. Both changes save instructions and
lose more by the larger code: page faults go up by 2 to 7% with the option, and by 0.5 to 3% more in code generation with
contexts. Contexts with LLVM's usual threshold were not built into a toolchain; `llc` saves 0.5% of its instructions with them
for 40% more code. x86-64 was not measured: its processor's instruction cache is half as large.

To link a library with many roots on Windows, give the linker the roots' modules in a response file: 60 of them
don't fit on a command line.

Tested: the runtime with 24 checks on Windows (x86-64 and ARM64, static and DLL C runtime) and 36 on macOS; LLVM's tests in the 13 directories that the series
touches (1,561, no failure); with the options off, object files and bitcode are the same as before.

Repository: `llvm-project`, 24 commits on llvm/llvm-project `8827b53b4532`, the first nine from upstream's later history.
