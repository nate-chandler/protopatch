# sil-pass-manager

Swift's SIL pass manager checked more than 20 debug options before and after
each run of a function pass, and read the clock twice. Function passes run
hundreds of millions of times in a build of a large app, and most runs have
little to do. The patch finds out once whether any of the options is set and
leaves out what serves them if not. The check before each sub-pass is inline
now.

Status: a small gain.

Compile commands of a large app's builds on Windows, processor
time against the same toolchain without the patch, three copies of each, with
the standard error:

| | ARM64 | x86-64 |
|---|---|---|
| Release build | -0.49% ± 0.07 | -0.23% ± 0.08 |
| Debug build | -0.26% ± 0.11 | -0.45% ± 0.21 |

The debug figures leave out one very long job whose time depends on what runs
beside it. On x86-64 they are less certain than their error says: in that run,
clang's jobs differed by up to 1.5% between toolchains with the same clang. The
release figures don't have that problem.

All object files of the app are the same with and without the patch.

Tested: SwiftBasicTests and SwiftParseTests, and 439 of Swift's lit tests (the SIL
debug options, ownership verification, the parser, serialization), with four
other patches applied as well. Two of them failed, both tests of embedded Swift
for which the build had no standard library.

Repository: `swift`, one commit on swiftlang/swift main `3e5bd8df1d2`.
