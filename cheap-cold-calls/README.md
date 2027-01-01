# cheap-cold-calls

A value that is needed after a call has to be in a register that the called function
preserves, and every call of the function around it pays for saving that register, even if
the call in question hardly ever happens.

With `-cheap-cold-calls`, a call that happens in at most 5% of the calls of its function
goes through a thunk with the calling convention `preserve_most`. The thunk saves
the other registers, so that the function around it can keep its values in registers it
needn't save. A function is only changed if the profile says that this saves instructions.
No backend needed a change.

The first patch is a bug fix that stands alone: on x86-64, functions with LLVM's `coldcc`
return garbage if the result isn't in RAX only. clang doesn't emit that convention.

Status: written and tested, measured only together with three other small changes.

Processor time of the compile commands of a large app, all four changes together against the
same toolchain without them (three copies of each, all object files the same):

| | ARM64 | x86-64 |
|---|---|---|
| Debug | -0.7% | -0.5% |
| Release | -0.6% | -0.4% |

The standard error is 0.1% on ARM64 and 0.05% on x86-64. How much of it comes from this one
is not known. The four are this one, `coff-static-data-groups`, `coff-import-libcalls` and
`coff-import-hints`, which alone gave 0.0 to -0.2%.

By a model of the executed instructions, the thunks included: -0.27% on ARM64 and -0.52% on
x86-64, which past changes of this kind turned into at most -0.17% and -0.15% of time.

- It needs block counts of its own. The IR profile stays valid.
- On ARM64 the unwind codes of the thunks need Windows 11.
- Left alone: indirect calls, functions with a personality or setjmp, variadic calls,
  arguments in memory or special registers, functions without a profile.

Tested: six new tests, 10,867 of LLVM's tests, SQLite on both targets with up to 1,883 thunks,
and the unwind information of 24 programs at every instruction. No exception was thrown
through a thunk on Windows itself.

Repository: `llvm-project`, two commits on llvm/llvm-project `8827b53b4532`.
