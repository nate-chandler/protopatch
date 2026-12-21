# coff-basic-block-sections

LLVM's basic block sections (`-fbasic-block-sections=list` and `=all`, which
put a function's blocks, or the clusters of them a list names, in sections of
their own for the linker to place) made to work on Windows (COFF), for x86-64
and ARM64. Upstream, they only work on ELF. It is stage 1 of a layout of hot
and cold code across functions on Windows; stage 2, clusters chosen from an
instrumented profile and placed by lld-link, is in progress.

Not measured yet. Tested with LLVM's lit tests (CodeGen, DebugInfo, MC/COFF,
clang's driver and lld COFF) and with runtime tests on Windows ARM64 and
x64, linked with lld-link and link.exe, splitting with the machine function
splitter, with `=all` and with a list: stack walks, C++ exceptions, SEH and
dbghelp symbolization through every section.

It builds on `coff-machine-function-splitting`: the series' first 12
commits are that prototype's v2, and the 7 after them add:

- Basic block sections on COFF: each cluster goes in a section of its own
  named after the function's section, associative with it if that is a
  COMDAT, and the blocks no cluster names go in `.text$split`. Each section
  gets the unwind information of a function fragment.
- Windows exception handling: EH pads and funclets stay in the entry
  section, and the ip2state and SEH scope tables get ranges for each
  section.
- clang accepts `-fsplit-machine-functions` and `-fbasic-block-sections`
  for Windows x86-64 and ARM64 (`=all` on x86-64 only, as on ELF).
- Two fixes which apply to machine function splitting as well:
  - on x86-64, a call ending a section is followed by an instruction in
    that section, so its return address is covered by the section's
    unwind information (an exception thrown from a noreturn call there
    could otherwise terminate the program);
  - CodeView: each section's line table starts with a location, also when
    the section's first instructions have line 0.

Still skipped: the same as `coff-machine-function-splitting`, and the
`=all` mode on ARM64. The ip2state table of a function with C++ exception
handling relies on the linker keeping the function's sections in object
order, as lld-link and link.exe do today.

Repositories:

- `llvm-project`: on swiftlang/llvm-project at `8827b53b4532`, 19 commits.
  Use with `-fbasic-block-sections=list=<file>` or `=all` (clang); without
  the option nothing changes.
