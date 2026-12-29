# hot-code-alignment

Aligns functions and blocks where `coff-block-counts` says they are hot and
mostly jumped to, and nowhere else (`-bbsections-align-functions`,
`-bbsections-align-blocks`, `-bbsections-align-hot-count=N`).

Status: measured; kept on x86-64 only. Processor time of the compile
commands of a large app's debug build:

| | ARM64 | x86-64 |
|---|---|---|
| On top of `coff-block-parts-order` | +0.06% | -0.22% |
| On top of the block counts alone | -0.05% | -0.34% ± 0.08 |

The x86-64 release build gained 0.82% ± 0.04 on top of
`coff-block-parts-order` (three copies of each toolchain, standard error).
On the block counts alone it gained 0.18% ± 0.08. `coff-block-parts-order`
costs 0.26% in that build without the alignment, but the two together, with the
order that knows calls through pointers, are the best: -0.58% ± 0.05 against the
block counts alone, and -0.62% ± 0.11 in the debug build.

The first commit is independent of the rest: ARM64 COFF objects get the
padding of a code alignment in one piece.

Repositories:

- `llvm-project`: 3 commits, stacked on `coff-block-counts`
  (`726747448a36`).
