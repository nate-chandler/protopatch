# coff-block-layout-combined

The LLVM changes which the measured toolchains were built from, merged on top
of `coff-block-counts`: `coff-block-parts-order`, `hot-code-alignment`, the
fixes of `llvm-pgo-fixes`, the ARM64 half of `windows-shrink-wrapping`, and a
fix for functions which ThinLTO renamed. The features are in their own
prototypes; read them there.

Status: measured, as part of a toolchain with everything that paid off (see
`windows-toolchain-pgo` for its contents and results).

Repositories:

- `llvm-project`: 16 commits, stacked on `coff-block-counts`
  (`726747448a36`). Shrink wrapping is one squashed commit here. The
  x86-64 toolchains also had the fix of chained unwind records from
  `windows-shrink-wrapping`.
