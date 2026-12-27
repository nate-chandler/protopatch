# coff-block-counts

Counts how often each machine basic block of an instrumented program runs,
on Windows (COFF), and lays the program out by those counts: what Propeller
does on ELF from sampled branch records, without needing them.

Status: measured, worth having. Processor time of the compile commands of a
large app, with compilers built with IR-level PGO, against the same compilers
without this:

| | ARM64 | x86-64 |
|---|---|---|
| Debug build, all commands | -2.7 to -3.1% | -1.3 to -1.6% |
| Debug build, clang alone | about -5% | about -2.6% |
| Release build, all commands | -2.5 to -2.9% | -2.0% |
| Release build, clang alone | about -5% | about -3% |

The wall time of a clean release build showed no certain difference in three
builds: -0.2% on ARM64 (single builds between -2.1 and +2.4%), -1.3% on x86-64
(0.0 to -3.2%).

About a third of the ARM64 gain comes from the order of the functions
(without it: -2.2%).

How it is used:

1. Build with the IR profile and `-machine-block-instrumentation`; run the
   program. Each image adds its counts to a `.bbcounts` file in the
   directory `LLVM_MACHINE_BLOCK_PROFILE_DIR` names.
2. `llvm-profdata block-info` reads the blocks from the object files,
   `llvm-profdata block-profile` makes a basic block sections profile and an
   order of functions from both.
3. Build again with `-basic-block-sections-profile=<file>
   -basic-block-section-match-infer`, and link with `/order:@<file>`.

Blocks are matched by their hashes, so the counts must be recorded again
when the code changes.

Repositories:

- `llvm-project`: 7 commits, stacked on `coff-basic-block-sections` (its
  v6, `8699757762fa`). Apply that first, then this with
  `--onto protopatch/coff-basic-block-sections`.

The counts can make the profile inference it uses run for hours; take
`llvm-pgo-fixes`' profile inference series too. `coff-block-parts-order`,
`hot-code-alignment` and `path-cloning-block-counts` are further uses of the
counts; `coff-block-layout-combined` is the tree which was measured last.
