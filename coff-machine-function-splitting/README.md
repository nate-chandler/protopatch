# coff-machine-function-splitting

LLVM's machine function splitter (`-enable-split-machine-functions`, which
moves the blocks a profile shows cold out of a function) made to work on
Windows (COFF), for x86-64 and ARM64, so that a toolchain built with PGO can
use it. Upstream, the splitter only works on ELF, and clang rejects
`-fsplit-machine-functions` for other targets.

Its row in the build-time report:

- "Machine function splitting on Windows"

Measured: a small gain, and `coff-block-counts` gains more, so the toolchain
uses that instead. Processor time of the compile commands of a large app's
debug build, with compilers built with IR-level PGO, against the same
compilers unsplit: -0.2 to -0.4% on ARM64, -0.7% on x86-64.

Known bug on x86-64: the unwind information of a cold part lacks its
function's frame register, so in a function with a frame pointer whose stack
pointer moves after the prologue, saved XMM registers can be restored from
the wrong place. The fix is in `windows-shrink-wrapping`.

Tested with LLVM's lit tests (21,289 across CodeGen, MC,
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
  cold part, variable ranges split at the sections' boundaries, and inline
  sites of their own for the code inlined into each cold part, under its
  `S_SEPCODE`, with the variables of the inlined functions.
  Lexical blocks that reach into a cold part are left out, and their
  variables are described in the enclosing scope. dbghelp shows no inline
  frames for addresses in a cold part, though the PDB has them. DWARF
  on COFF works as well.
- On x86-64, a call ending a section is followed by an instruction in that
  section, so its return address is covered by the section's unwind
  information (an exception thrown from a noreturn call there could
  otherwise terminate the program).
- CodeView: each section's line table starts with a location, also when
  the section's first instructions have line 0.
- On x86-64, functions are split where unwind information version 2 is
  used only where possible; a split function keeps version 1.

Still skipped: x86-64 modules that require unwind information version 2,
functions that may use the extended general purpose registers (which get
version 3), mingw targets and Arm64EC. Functions with frame setup outside
their entry block are skipped too, which on Windows doesn't happen.

Repositories:

- `llvm-project`: on swiftlang/llvm-project at `8827b53b4532`, 16 commits.
  Use with `-mllvm -enable-split-machine-functions` (clang) or
  `-Xllvm -enable-split-machine-functions` (swiftc) and a profile; without
  the option nothing changes.
