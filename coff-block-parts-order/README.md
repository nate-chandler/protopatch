# coff-block-parts-order

Two more uses of `coff-block-counts`: blocks which run in only a few of a
function's calls become a part of the function with its own place in the
linker's order (`llvm-profdata block-profile --split-ratio`), and calls
through pointers, taken from the IR profile, count for that order.

Status: measured, worth having. Processor time of the compile commands of a
large app's debug build, against the layout by block counts alone:

| | ARM64 | x86-64 |
|---|---|---|
| Both (a part for blocks run in under 2% of the calls) | -0.48% | -0.36% |
| Parts, with direct calls alone in the order | -0.14% | |
| Calls through pointers alone | -0.03% | |

These come from one pair of toolchains each. Three copies of each toolchain
on ARM64, with the standard error: -0.53% ± 0.26 in the debug build, -0.90%
± 0.17 in the release build. The x86-64 release build got 0.33% slower with one
pair; three copies are being measured.

Three of the commits are fixes for branch relaxation between sections on
ARM64, which functions in more than two parts need.

Repositories:

- `llvm-project`: 6 commits, stacked on `coff-block-counts`
  (`726747448a36`).
