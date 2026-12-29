# identifier-checks

The Swift compiler's mangler asks for each identifier whether it must be
escaped, and the importer asks for each name whether it is valid with backticks.
Both decoded the name as UTF-8 and compared each character with a list of
ranges. Nearly all names are ASCII identifiers, so the patch looks for those
first, with a table of characters.

Status: measured, no gain. Decoding took 0.5% of the instructions, so this
is less than expected. The toolchains used a profile recorded before the change,
which has nothing for the new code; one recorded with it might give another
result.

Compile commands of a large app's builds on Windows, processor
time against the same toolchain without the patch, three copies of each, with
the standard error:

| | ARM64 | x86-64 |
|---|---|---|
| Release build | +0.12% ± 0.07 | -0.13% ± 0.12 |
| Debug build | +0.17% ± 0.02 | -0.03% ± 0.04 |

The debug figures leave out one very long job whose time depends on what runs
beside it.

All object files of the app are the same with and without the patch.

Tested: SwiftBasicTests and SwiftParseTests (with a new test), and 439 of Swift's lit tests (the
SIL debug options, ownership verification, the parser, serialization), with four
other patches applied as well. Two of them failed, both tests of embedded Swift
for which the build had no standard library. 192 object files of swift-syntax,
debug and release, are the same with and without the patches.

Repository: `swift`, one commit on swiftlang/swift main `6228f6664b2`.
