# ast-context-lookup

In the Swift compiler, `DeclContext::getASTContext()` walked up to the module,
two parents on average, and looked at the kind of each. Nearly every accessor of
a declaration calls it. In a debug and a release build of a large app these were
11.7 billion calls, 0.6% to 0.8% of the instructions that the compiler executed.

A declaration that is a context stored its parent twice. The patch keeps it once
and uses the free field for the AST context, as modules did already. No object
grows.

Status: a small gain, keep.

Compile commands of a large app's builds on Windows, processor time against the
same toolchain without the patch, three copies of each, with the standard error:

| | ARM64 | ARM64, copies in the other order | x86-64 |
|---|---|---|---|
| Debug build | -0.41% ± 0.05 | -0.45% ± 0.15 | -0.59% ± 0.08 |
| Release build | -0.33% ± 0.12 | -0.15% ± 0.13 | -0.46% ± 0.03 |

The C++ jobs, whose compiler is the same in both toolchains, show what else
differs between the copies: on ARM64, those that were copied to the disk first
were up to 0.3% faster. So the two orders have to be averaged there: -0.4% in
debug and -0.2% in release builds. On x86-64 the C++ jobs differed by -0.19% ±
0.17 and -0.11% ± 0.17.

An earlier measurement had it slower by 0.3% to 0.9%. That comparison wasn't
fair: the profile had been recorded without the patch, so the functions that the
patch changes (about 2.7% of all counts) were built without one. For the figures
above both toolchains were built with one profile, merged from a recording with
the patch and one without it.

All object files of the app are the same with and without the patch. On a Mac,
in compilers without PGO, it executes 0.2% (optimized) and 0.3% (`-Onone`) fewer
instructions.

Tested: the unit tests of AST, Sema, Basic and Parse, and 13,519 lit tests with
assertions. The one that fails for a reason other than a plugin or library that
wasn't built, `ClangImporter/modern_c_array_objc`, also fails without the patch.
A new assertion compares each result with the module's AST context.

Repository: `swift`, one commit on swiftlang/swift main `3e5bd8df1d2`.
