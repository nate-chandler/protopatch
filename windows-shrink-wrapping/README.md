# windows-shrink-wrapping

Shrink wrapping on Windows: a function saves registers only on the paths that
need them. LLVM leaves it off there because the unwind information has to
say where the saves happen.

- ARM64: a backport of upstream's version (llvm/llvm-project#247273 and the
  commits around it, by their author).
- x86-64: a series of eight commits on LLVM's main branch, off by default
  (`-x86-win64-shrink-wrap`). The parts of a function that run with the frame
  get unwind records of their own, the rest gets none.

## Measured

Processor time of the compile commands of a large app, three copies of each
toolchain, with the standard error:

| | Debug build | Release build | Modelled before |
|---|---|---|---|
| ARM64 | -0.52% ± 0.16 | -1.02% ± 0.08 | -0.60% |
| x86-64, first version | -0.16% ± 0.07 | -0.32% ± 0.05 | -0.88% |
| x86-64, this series | -0.38% ± 0.14 | -0.40% ± 0.08 | -0.98% |

The debug figure of this series leaves out one very long job whose time depends
on what runs beside it.

The first x86-64 version could end an epilogue with a direct `jmp` out of its
record, which Microsoft's text doesn't allow. In this series, every epilogue
ends with the return or a tail call, as without shrink wrapping. Where several
paths share a short return, it is copied behind the epilogue.

## The x86-64 series

The first four commits fix problems that exist without shrink wrapping:

| Commit | What was wrong |
|---|---|
| 1 | Chained unwind records lacked the frame register of their parent. This matters today for large functions with dynamic allocas and version 2 of the unwind information, and for every split function with a frame pointer. |
| 2 | An unwind from `__chkstk` went wrong if RAX was live and had been pushed before. Fixed for versions 1 and 2. |
| 3 | Branch alignment could put no-ops into an epilogue. Fixed for object files written directly, not for textual assembly. |
| 4 | `vzeroupper` came between the epilogue and the return. The unwinder then missed the epilogue with version 1, and version 2 was not possible. |

Commits 5 to 8 are the assembler directive `.seh_startchained`, the unwind
records for delayed prologues, the option, and the copies of short returns.

Not shrink-wrapped: functions with funclets, landing pads or an unknown
personality, with versions 2 or 3 of the unwind information, with inline
assembly, `fentry` calls or LVI hardening, with conventions that pop their
arguments, with `llvm.eh.return`, with Swift async frames, and all code for
CoreCLR.

## Tested

- Windows x86-64: stack walks by the debug help library and by the kernel, and
  `RtlVirtualUnwind` from every instruction the tests reached. Images with a
  deliberately wrong record failed. Debuggers and profilers themselves were not
  tested.
- Each commit builds and passes LLVM's x86 and assembler tests by itself.
- With the option off and no branch alignment, only commits 2 and 4 change any
  code.
- 500 random modules behave the same with the option on and off.

## Known problems

These exist on LLVM's main branch without the series, and it leaves them alone:

- Version 3 of the unwind information records the allocation of every stack
  probe at the first instruction of the probe, not at the subtraction. An
  unwind from `__chkstk`, after a stack overflow for example, goes wrong.
- Version 1 has no description of epilogues: the unwinder recognizes one by its
  instructions, up to the return or tail call. It doesn't if others come in
  between, and restores registers again that were already popped. These do:
  - the check of KCFI before an indirect tail call, which also traps there if it
    fails;
  - the instructions that clear registers for `zero-call-used-regs`;
  - `tilerelease` in functions which use AMX tiles;
  - `lfence` with speculative execution side effect suppression (`+seses`).

New with the series:

- The first unwind record of a shrink-wrapped function doesn't start at the
  function's entry. Tools that take the start of each record for that of a
  function will notice, as they do for functions split into hot and cold parts.
- Wine, judging by its rules and not by a test, doesn't recognize an epilogue in
  a chained record.

Repositories:

- `llvm-project-arm64`: upstream's 5 commits on swiftlang/llvm-project at
  `8827b53b4532`.
- `llvm-project-main`: the x86-64 series, 8 commits on llvm/llvm-project
  at `d93fb0753b02`.
- `llvm-project`: 9 commits stacked on `coff-block-counts` (`726747448a36`): the
  same 5 for ARM64, two that make them work with split functions and block
  counts, the fix of chained x86-64 records, and the first x86-64 version. The
  fix matters to every split function with a frame pointer, so
  `coff-machine-function-splitting` needs it too.
