# source-location-order

`SourceManager::isBefore` and `isAtOrBefore` looked up the buffers of both
locations before they compared them. Scope lookup compares billions of times in
a build of a large app, nearly always inside one buffer. The patch remembers the
range of the last buffer and compares at once, inline, if both locations are in
it.

Status: no use. No gain shown on ARM64, and a small loss on x86-64.

Compile commands of a large app's builds on Windows, processor
time against the same toolchain without the patch, three copies of each, with
the standard error:

| | ARM64 | x86-64 |
|---|---|---|
| Release build | -0.10% ± 0.07 | +0.34% ± 0.07 |
| Debug build | -0.12% ± 0.13 | +0.44% ± 0.18 |

The debug figures leave out one very long job whose time depends on what runs
beside it. On x86-64 they are less certain than their error says: in that run,
clang's jobs differed by up to 1.5% between toolchains with the same clang. The
release figures don't have that problem.

All object files of the app are the same with and without the patch.

Tested: SwiftBasicTests (one test is new) and SwiftParseTests, and 439 of Swift's
lit tests, with four other patches applied as well. Two of them failed, both
tests of embedded Swift for which the build had no standard library.

Repository: `swift`, one commit on swiftlang/swift main `3e5bd8df1d2`.
