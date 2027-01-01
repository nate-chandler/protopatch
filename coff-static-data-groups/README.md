# coff-static-data-groups

LLVM can put jump tables, constants and variables into hot and unlikely sections, by the
profile of the code that uses them, but only for ELF; for COFF it ended in a fatal error.
These patches add it for COFF, with the groups `.rdata$hot`, `.rdata$unlikely` and the same
for `.data` and `.bss`, which the linker sorts by their names.

String literals are the larger part of it. They are COMDATs in the MSVC ABI and need an option of
their own. The last patch lets lld-link merge the tails of strings within each group.

Options: `-split-static-data`, `-split-static-data-comdat-strings`; in clang also
`-fpartition-static-data-sections`.

Status: written and tested, measured only together with three other small changes.

Processor time of the compile commands of a large app, all four changes together against the
same toolchain without them (three copies of each, all object files the same):

| | ARM64 | x86-64 |
|---|---|---|
| Debug | -0.7% | -0.5% |
| Release | -0.6% | -0.4% |

The standard error is 0.1% on ARM64 and 0.05% on x86-64. How much of it comes from this one
is not known; all four together saved 0.2% of the page faults of Swift and 0.6 to 1.3% of
clang's. The four are this one, `cheap-cold-calls`, `coff-import-libcalls` and
`coff-import-hints`, which alone gave 0.0 to -0.2%.

A model of the pages that a compile touches says 555 of 1,557 fewer for Swift and 400 of 1,177
for clang. At about a microsecond each that is 0.03% and 0.1% of a compile.

The code doesn't change, so existing profiles and block counts stay valid.

Tested: five new tests, 11,801 of LLVM's, clang's and lld's tests, and SQLite on both
targets. 349 object files have the same instructions with and without the options.

Repository: `llvm-project`, five commits on llvm/llvm-project `8827b53b4532`.
