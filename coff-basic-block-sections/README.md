# coff-basic-block-sections

LLVM's basic block sections (`-fbasic-block-sections=list` and `=all`, which
put a function's blocks, or the clusters of them a list names, in sections of
their own for the linker to place) made to work on Windows (COFF), for x86-64
and ARM64. Upstream, they only work on ELF. On top of them, a layout of hot,
warm and cold code across functions, chosen from an instrumented profile and
placed by lld-link: what Propeller does on ELF, without its sampled branch
records, which the machines it was tried on can't record.

Measured. The sections themselves are what `coff-block-counts` builds on,
which pays. The split by temperature does not: processor time of the compile
commands of a large app's debug build, with compilers built with IR-level
PGO, rose by about 6.5% on ARM64 and fell by 0.2% on x86-64, less than with
plain machine function splitting. `coff-temperature-split` has the cause and
a repair, which only makes it even.

Tested with LLVM's lit tests (CodeGen, DebugInfo, MC/COFF,
clang's driver and lld COFF) and with runtime tests on Windows ARM64 and
x64, linked with lld-link and link.exe, splitting with the machine function
splitter, with `=all` and with a list: stack walks, C++ exceptions, SEH and
dbghelp symbolization through every section.

It builds on `coff-machine-function-splitting`: the series' first 16
commits are that prototype's v6, and the 11 after them add:

- Basic block sections on COFF: each cluster goes in a section of its own
  named after the function's section, associative with it if that is a
  COMDAT, and the blocks no cluster names go in `.text$split`. Each section
  gets the unwind information of a function fragment.
- Windows exception handling: EH pads and funclets stay in the entry
  section, and the ip2state and SEH scope tables get ranges for each
  section.
- clang accepts `-fsplit-machine-functions` and `-fbasic-block-sections`
  (`=all` included) for Windows x86-64 and ARM64.
- The blocks of unlikely functions, and of those of unknown hotness, that a
  list leaves out of every cluster go in a section named after the
  function's followed by `$split`, which the linker places right after
  it, instead of `.text$split`, which it places before those functions.
- Splitting by temperature (`-mfs-split-by-temperature`, with
  `-mfs-hot-psi-cutoff`): besides the cold blocks, a function's hot blocks
  go in `.text$hot` and its warm ones in `.text`, as parts of their own.
- Call graph profile edges for the calls in each part, weighted by the
  profile's block counts.
- lld-link orders those parts: a code section without a COMDAT leader is
  named after the function at its start, for `/order`, for the call graph
  sort (on by default) and for `/print-symbol-order`. So the hot parts of
  different functions are placed together in `.text$hot`.

With LLVM's default options, a function with any hot block is hot as a
whole and goes in `.text$hot`, so its warm parts are what get split out;
separate hot parts form with `-profile-guided-section-prefix=false`. Separate
hot parts weren't measured. Functions with C++ exception handling are
split by temperature as well: their ip2state table is sorted by the names
of the parts' sections, the order the linker places them in. Their parts
in a section with the name of the function's own (a cluster, or the warm
part when the function is in `.text`) get no call edges of their own, so
the linker's call graph sort can't place them before the function's entry.

Still skipped: the same as `coff-machine-function-splitting`. With `=all`
on ARM64, a branch between sections that spills x16 moves the stack
pointer without unwind codes for it. lld-link orders each of `.text`,
`.text$hot` and `.text$split` separately. The ip2state table of a function
with C++ exception handling relies on the linker placing a function's
sections in the order of their names, and those with the same name in
object order, as lld-link and link.exe do today.

Repositories:

- `llvm-project`: on swiftlang/llvm-project at `8827b53b4532`, 27 commits.
  Use with `-fbasic-block-sections=list=<file>` or `=all` (clang), or with
  `-enable-split-machine-functions -mfs-split-by-temperature` and a profile;
  without the options nothing changes.
