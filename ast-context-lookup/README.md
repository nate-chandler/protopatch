# ast-context-lookup

In the Swift compiler, `DeclContext::getASTContext()` walked up to the module,
two parents on average, and looked at the kind of each. Nearly every accessor of
a declaration calls it. In a debug and a release build of a large app these were
11.7 billion calls, 0.6% to 0.8% of the instructions that the compiler executed.

A declaration that is a context stored its parent twice. The patch keeps it once
and uses the free field for the AST context, as modules did already. No object
grows.

Status: not decided. It measured slower, but the comparison isn't fair: the
profile was recorded without the patch, so the functions that the patch changes
(about 2.7% of all counts) were built without one. It has to be measured again
with a profile of its own. On a Mac, in compilers without PGO, it executes
0.2% (optimized) and 0.3% (`-Onone`) fewer instructions.

Compile commands of a large app's builds on Windows, processor
time against the same toolchain without the patch, three copies of each, with
the standard error:

| | ARM64 | x86-64 |
|---|---|---|
| Release build | +0.55% ± 0.20 | +0.32% ± 0.10 |
| Debug build | +0.92% ± 0.13 | +0.69% ± 0.18 |

The debug figures leave out one very long job whose time depends on what runs
beside it. On x86-64 they are less certain than their error says: in that run,
clang's jobs differed by up to 1.5% between toolchains with the same clang. The
release figures don't have that problem.

All object files of the app are the same with and without the patch.

Tested: the unit tests of AST, Sema, Basic and Parse, and 13,519 lit tests with
assertions. The one that fails for a reason other than a plugin or library that
wasn't built, `ClangImporter/modern_c_array_objc`, also fails without the patch.
A new assertion compares each result with the module's AST context.

Repository: `swift`, one commit on swiftlang/swift main `3e5bd8df1d2`.
