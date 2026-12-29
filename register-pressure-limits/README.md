# register-pressure-limits

A backport of two upstream changes to LLVM's `RegisterClassInfo`, with their
author and messages kept: llvm/llvm-project#210751 puts the register class of
each pressure set into a table, llvm/llvm-project#215752 asks the target less
often about callee-saved registers. Before, the class was searched for among all
register classes each time: 1.1% of the instructions that the compilers
executed for a large app on ARM64, 0.1% on x86-64.

Status: measured, a small gain. The next merge from upstream brings the changes
anyway. Compile commands of a large app's builds on Windows, processor time
against the same toolchain without the patches, three copies of each, with the
standard error:

| | ARM64 | x86-64 |
|---|---|---|
| Release build | -0.51% ± 0.08 | -0.37% ± 0.09 |
| Debug build | -0.23% ± 0.09 | -0.13% ± 0.12 |

The x86-64 gain is more than the change can explain, so part of it is chance,
such as a different code layout. The debug figures leave out one very long job
whose time depends on what runs beside it.

All object files of the app are the same with and without the patches.

Repository: `llvm-project`, two commits on swiftlang/llvm-project
`8827b53b4532`.
