# coff-import-libcalls

memcpy, memcmp, strlen and similar functions are builtins, so the compiler calls them without a
`dllimport` declaration. In a program that uses the C runtime as a DLL each call goes to a
thunk of the linker, which jumps through the import address table.

With `-coff-import-libcalls`, a late pass turns them into calls through the table
(`call *__imp_memcpy(%rip)`): one jump less for each. Cold code and code for size keep the shorter
direct calls.

Status: written and tested, measured only together with three other small changes.

Processor time of the compile commands of a large app, all four changes together against the
same toolchain without them (three copies of each, all object files the same):

| | ARM64 | x86-64 |
|---|---|---|
| Debug | -0.7% | -0.5% |
| Release | -0.6% | -0.4% |

The standard error is 0.1% on ARM64 and 0.05% on x86-64. How much of it comes from this one
is not known. The four are this one, `cheap-cold-calls`, `coff-static-data-groups` and
`coff-import-hints`, which alone gave 0.0 to -0.2%.

These calls are 0.12% of all instructions that the compilers execute, so about 0.05% of time was
expected. In LLVM's and clang's own code, 99% of the calls that run are converted.

- Only for programs that use the runtime's DLLs. With the static runtime the linker warns, or
  doesn't find the function.
- Blocks keep their ids and hashes, so existing block counts stay valid.

Tested: a new test for each target, about 10,400 of LLVM's tests, and SQLite on both targets.

Repository: `llvm-project`, one commit on llvm/llvm-project `8827b53b4532`.
