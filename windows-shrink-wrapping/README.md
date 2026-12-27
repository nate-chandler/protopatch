# windows-shrink-wrapping

Shrink wrapping on Windows: a function saves registers only on the paths that
need them. LLVM leaves it off there because the unwind information has to
say where the saves happen.

- ARM64: a backport of upstream's version (llvm/llvm-project#247273 and the
  commits around it, by their author).
- x86-64: a prototype, off by default (`-x86-win64-shrink-wrap`). The parts of
  a function that run with the frame get unwind records of their own, the
  rest gets none.

Status: measured. Processor time of the compile commands of a large app's
debug build, three copies of each toolchain, with the standard error:

| | Change | Modelled before |
|---|---|---|
| ARM64 | -0.52% ± 0.16 | -0.60% |
| x86-64 | -0.16% ± 0.07 | -0.88% |

Release builds are being measured. One round on ARM64 gave -1.0%.

Tested on Windows on both architectures: from every instruction the tests
reached, `RtlVirtualUnwind` found the right caller, stack pointer and
registers; C++ and SEH exceptions were caught; images with a deliberately
wrong record failed.

Risk on x86-64: an epilogue in the middle of a function ends with a direct
`jmp` out of its record. Windows' unwinder accepts that, but Microsoft's text
allows only a jump through memory there. LLVM's tail calls already do the
same. Debuggers and profilers were not tested.

Left out: functions with a personality, funclets, and on x86-64 inline
assembly, conventions that pop their arguments and Swift async frames.

Repositories:

- `llvm-project-arm64`: upstream's 5 commits on swiftlang/llvm-project at
  `8827b53b4532`.
- `llvm-project`: 9 commits stacked on `coff-block-counts`
  (`726747448a36`): the same 5, two that make them work with split functions
  and block counts, a fix of chained x86-64 unwind records, which lacked the
  frame register of their parent, and the x86-64 prototype. The fix matters
  to every split function with a frame pointer, so
  `coff-machine-function-splitting` needs it too.
