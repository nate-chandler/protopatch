# windows-compiler-start

A build starts the compilers thousands of times, so what they do before they look at
the source counts. Two changes for swift-frontend on Windows:

- `swift-vs-search`: each swift-frontend looked for Visual Studio three times, through
  `PATH` and COM: once to get a file system, once itself and once in clang's driver.
  Now it looks once and hands the directory on. A FIXME asked for this.
- `swift-static-syntax` and `swift-installer-scripts`: link the compiler's copy of
  swift-syntax statically, as on the other systems, rather than as 14 DLLs. These
  hold three quarters of the names that are bound at each start. The installer no
  longer lists them.

Status: written, tested and measured, both together.

Processor time of the compile commands of a large app, against the same toolchain without the two
(three copies of each, all object files the same):

| | ARM64 | x86-64 |
|---|---|---|
| Debug | -1.2% | -1.3% |
| Release | -0.9% | -0.8% |

The standard error is at most 0.16%. All of it is in Swift's commands; clang is not changed.
Compiling an empty Swift file on ARM64 takes 199 million cycles instead of 273.

- The installed toolchain grows by about 41 MB, by a trial link, as the compiler's executables,
  SourceKit, the scanner library and LLDB each get a copy.
- Setting `VCToolsInstallDir` for the build saves about 1% without any change to the compilers,
  as clang then doesn't search either. In part that is the same gain.
- Existing profiles and block counts stay valid.
- With Microsoft's linker on ARM64 swift-syntax stays a DLL: it can't link one of the objects.

Tested: for the search, 22 setups with the same clang arguments and output before and after, and
634 compiler tests, with one failure that is there without the change, too. A new test needs
Windows and hasn't run there. The toolchains for both processors with both changes write the same
object files as before.

Repositories: `swift`, one commit each on swiftlang/swift `3e5bd8df1d2`; `swift-installer-scripts`, one
commit on `7938c69`.
