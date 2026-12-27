# path-cloning-block-counts

Copies small blocks for the predecessors where that saves a jump, chosen from
counted paths instead of sampled ones, on top of `coff-block-counts`.

Status: measured, closed: the gain is too small. ARM64, processor time of the
compile commands of a large app's debug build, against the block counts
alone: -0.10% (-0.24 to +0.01). A model based on saved jumps had promised
about -1%, and SQLite takes 6.9% fewer jumps with it; that did not turn into
time. Not measured on x86-64.

Repositories:

- `llvm-project`: 8 commits, stacked on `coff-block-counts`
  (`726747448a36`). It needs a recording of its own, with path counters.
- `llvm-project-match-infer`: only the commit that lets upstream's path
  cloning work with `-basic-block-section-match-infer`, on
  swiftlang/llvm-project at `8827b53b4532`.
