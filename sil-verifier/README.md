# sil-verifier

A cheaper version of the SIL verification that runs in every Swift compiler,
also in those without assertions. It does the same checks with less work:

- Compare with the classes of the four instructions that have checks of their
  own, instead of casting each instruction to a protocol at run time.
- Check once per kind of instruction whether it has to conform to
  `ForwardingInstruction`.
- Don't gather the uses of values without ownership.
- Compute the ownership of an operand once instead of up to five times.

It can gain at most what the whole verification costs: 1.0% to 1.1% on ARM64,
0.8% to 1.0% on x86-64. Skipping functions that no pass has changed would save
more, but it would hide passes that forget to report a change.

Status: a small gain.

Compile commands of a large app's builds on Windows, processor
time against the same toolchain without the patch, three copies of each, with
the standard error:

| | ARM64 | x86-64 |
|---|---|---|
| Release build | -0.80% ± 0.07 | -0.52% ± 0.10 |
| Debug build | -0.46% ± 0.11 | -0.15% ± 0.17 |

The debug figures leave out one very long job whose time depends on what runs
beside it. On x86-64 they are less certain than their error says: in that run,
clang's jobs differed by up to 1.5% between toolchains with the same clang. The
release figures don't have that problem.

All object files of the app are the same with and without the patch.

Tested: the 1,878 lit tests in `test/SIL` and `test/SILOptimizer` with assertions,
of which none failed; the 37 tests that expect verification errors print the
same as before. 12,000 broken SIL inputs (an operand, an ownership or the end of
a lifetime changed) give the same exit code and messages as without the patch. No input reached the
check that an instruction conforms to `ForwardingInstruction`.

Repository: `swift`, one commit on swiftlang/swift main `3e5bd8df1d2`.
