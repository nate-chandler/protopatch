# machine-outliner

LLVM's machine outliner enabled on Windows for the Swift toolchain's own
build, with function sections and a call-graph profile for Swift code as two
smaller experiments on the way. Measured on Windows ARM64, compilers without
assertions: outlining everywhere at `-O2` cuts the compilers' code by 13.7%
but slows builds of a large app by about 5% (instruction-cache misses); outlining only
cold code under PGO cuts it by 8.2% with the app's builds unchanged (-0.4%, -1.9 to
+1.1, over 118 builds). Function sections for Swift code: SDK and runtimes
-7% code, no build-time effect. The call-graph profile: no benefit. Nothing
is proposed upstream yet.

Its rows in the build-time report:

- "Machine outliner"
- "Function sections for Swift code"
- "Call-graph profile for Swift code (on function sections)"

The LLVM series is the branch's commits as they are; the rest (branch
`machine_outliner` in both repositories) was uncommitted and is made into
commits by file.

Repositories, in the order to apply them (they are independent):

- `llvm-project`: on swiftlang/llvm-project `stable/23.x` at `ed2f1986ee43`.
  0001 to 0007 are the outliner changes (Windows unwind info, ARM64 on
  Windows, X86 instruction sizes and cost model, ENDBR and pseudos, indirect
  thunks, minsize functions by default). 0008 adds exports to the LLVM DLL
  which an `-Oz` build with assertions, `check-swift` and some test programs
  need: build fixes, separate from the outliner.
- `swift`: on swiftlang/swift `main` at `6bbbba45b8b`.
  - 0001 `build.ps1` options: `-OptimizeForSize`, `-MachineOutliner`,
    `-SwiftFunctionSections`, `-PGOInstrument`, `-PGOProfile`,
    `-SwiftCallGraphProfile`, `-TestNoAsserts`. Only parts of it are meant
    for landing; the commit message says which.
  - 0002 the hidden `-swift-call-graph-profile` option (shelved: no benefit).
  - 0003 and 0004 are **not for landing**: the measurement patch
    (`SWIFT_MEASURE_DIR`, LLVM time traces and SIL pass times per job) and a
    Concurrency availability workaround so programs built by the Mac
    toolchain start. They are here so the measured toolchains can be rebuilt
    as they were.

Apply with `bin/protopatch apply machine-outliner <checkout> --repo <name>`.
