# llvm-ir-verifier

The Swift compiler ran LLVM's IR verifier four times for each module, also in
compilers built without assertions. Clang and Swift's own SIL verifier do that
by default only with assertions. The patch makes the IR verifier's default the
same: `-enable-llvm-verify` turns it on in other compilers.

It is a choice, not a pure gain: a release compiler would no longer report
broken IR as such, but compile it or crash later.

Status: measured, together with `module-name-table` and `identifier-checks`,
which have next to no effect on their own.

Compile commands of a large app's builds on Windows, processor
time against the same toolchain without the patches, three copies of each, with
the standard error:

| | ARM64 | x86-64 |
|---|---|---|
| Release build | -1.56% ± 0.07 | -1.86% ± 0.07 |
| Debug build | -3.01% ± 0.02 | -3.50% ± 0.10 |

The debug figures leave out one very long job whose time depends on what runs
beside it.

All object files of the app are the same with and without the patch.

Tested: SwiftBasicTests and SwiftParseTests, and 439 of Swift's lit tests (the
SIL debug options, ownership verification, the parser, serialization), with four
other patches applied as well. Two of them failed, both tests of embedded Swift
for which the build had no standard library. 192 object files of swift-syntax,
debug and release, are the same with and without the patches.

Repository: `swift`, one commit on swiftlang/swift main `6228f6664b2`.
