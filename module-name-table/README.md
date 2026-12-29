# module-name-table

Each Swift module file starts with a table of the names of its blocks and
records, about 500 of them, which only serves `llvm-bcanalyzer`. The compiler
read the table of every module it loaded and dropped the result. The patch
skips it, as the reader did already where it only validates a module. The same
goes for the dependency files. Reading the names took 0.5% of the instructions
that the compiler executed for a large app.

Status: measured, a small gain in release builds, none shown in debug builds.

Compile commands of a large app's builds on Windows, processor
time against the same toolchain without the patch, three copies of each, with
the standard error:

| | ARM64 | x86-64 |
|---|---|---|
| Release build | -0.14% ± 0.06 | -0.22% ± 0.09 |
| Debug build | -0.03% ± 0.03 | -0.09% ± 0.06 |

The debug figures leave out one very long job whose time depends on what runs
beside it.

All object files of the app are the same with and without the patch.

Tested: SwiftBasicTests and SwiftParseTests, and 439 of Swift's lit tests (the
SIL debug options, ownership verification, the parser, serialization), with four
other patches applied as well. Two of them failed, both tests of embedded Swift
for which the build had no standard library. 192 object files of swift-syntax,
debug and release, are the same with and without the patches.

Repository: `swift`, one commit on swiftlang/swift main `6228f6664b2`.
