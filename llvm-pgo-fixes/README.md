# llvm-pgo-fixes

Four independent LLVM fixes found while building the Windows toolchain with
PGO. Each is one commit on swiftlang/llvm-project at `8827b53b4532`.

- `llvm-project-branch-relaxation`: when a branch between two sections is out
  of range, use a trampoline between any two sections, not only from hot to
  cold code. Without it hot branches are inverted; ARM64 compilers split by
  temperature got about 6.5% slower. With a test.
- `llvm-project-profile-inference`: bound the rounds in which profile
  inference distributes flow evenly. They grow with the counts: with exact
  counts instead of samples, they held up one link for an hour.
- `llvm-project-epilogue-tail-merge`: don't merge tails inside a Windows
  epilogue, which left it without an end ("Missing .seh_endepilogue"). No
  test. Upstream's llvm/llvm-project#250376 has since fixed a related case.
- `llvm-project-icf-unwind`: lld-link's `/opt:icf` folds equal cold parts of
  functions with different stack frames, so that one range has two unwind
  entries which disagree. Needed for the block splitting prototypes here
  (`coff-machine-function-splitting`, `coff-basic-block-sections`); 36 ranges in
  three images of a compiler had it. Harmless until something unwinds through a
  call that doesn't return. With a test; lld's COFF tests give the same results
  as before.
