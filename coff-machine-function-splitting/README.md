# coff-machine-function-splitting

LLVM's machine function splitter (`-enable-split-machine-functions`, which
moves the blocks a profile shows cold out of a function) made to work on
Windows (COFF), for x86-64 and ARM64, so that a toolchain built with PGO can
use it. Upstream, the splitter only works on ELF, and clang rejects
`-fsplit-machine-functions` for other targets.

Its row in the build-time report:

- "Machine function splitting on Windows"

Not measured yet. Tested with LLVM's lit tests (21,289 across CodeGen, MC,
DebugInfo, llvm-pdbutil, llvm-readobj, ObjectYAML and lld COFF, none
failing because of the series) and with runtime tests on Windows ARM64 and
emulated x64, linked with lld-link and link.exe: stack walks, C++
exceptions, SEH and dbghelp symbolization through cold parts.

What it does:

- A split function's cold blocks go in `.text$split`, a COMDAT associative
  with the function's section: the linker places all cold code after
  `.text` and `.text$hot`, and keeps or drops it with its function.
- New `.seh_startfragment` / `.seh_endfragment` directives give each cold
  part unwind information: chained unwind information on x86-64, and
  fragment unwind information (`end_c`, then the function's prolog codes)
  on ARM64.
- On ARM64, a block branched to from the other section gets a symbol of
  its own, since a BRANCH26 relocation carries no offset.
- Functions with MSVC C++ exception handling or SEH are split too: their
  ip2state and scope tables cover the cold part.
- CodeView: a line table for each section, an `S_SEPCODE` record for each
  cold part, and variable ranges split at the sections' boundaries. DWARF
  on COFF works as well.

Still skipped: x86-64 unwind information version 2 and 3, functions with
frame setup outside their entry block, mingw targets and Arm64EC.

Repositories:

- `llvm-project`: on swiftlang/llvm-project at `8827b53b4532`, 12 commits.
  Use with `-mllvm -enable-split-machine-functions` (clang) or
  `-Xllvm -enable-split-machine-functions` (swiftc) and a profile; without
  the option nothing changes.
