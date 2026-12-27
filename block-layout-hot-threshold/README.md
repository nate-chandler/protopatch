# block-layout-hot-threshold

Moves a function's rarely run blocks to a second cluster when a basic block
sections profile lays it out (`-bbsections-hot-count=N`), instead of keeping
every block that ran at all in the hot one.

Status: measured, closed: no gain. ARM64, processor time of the compile
commands of a large app's debug build, against the layout by block counts
without it:

| Hot blocks are those with | Change |
|---|---|
| 99.9% of the executions | +0.05% (within the noise) |
| 99.99% of the executions | +0.23% |

Object files grow by 0.5 to 0.8%. Not measured on x86-64.
`coff-block-parts-order` splits by how often a block runs *in its function*
instead, and that does pay.

Repositories:

- `llvm-project`: the option, on swiftlang/llvm-project at `8827b53b4532`,
  1 commit.
- `llvm-project-windows`: what was measured: the same with a fix for
  functions in three parts, 2 commits stacked on `coff-temperature-split`
  (`a9ceb775fc12`).
- `llvm-project-print-thresholds`: `llvm-profdata block-profile` prints the
  counts at 99, 99.9 and 99.99%, 1 commit stacked on `coff-block-counts`
  (`726747448a36`).
