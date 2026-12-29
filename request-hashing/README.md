# request-hashing

The Swift compiler's request evaluator looks up keys of one or two pointers in
hash tables all the time. Hashing such a key took two calls of
`llvm::xxh3_64bits` in LLVM's support library, which is a DLL on Windows.

- `swift`: the hash of a request leaves out the request's type, since each type
  has a table of its own. One pointer is hashed inline.
- `llvm-project`: `hash_combine` hashes 4, 8 or 16 bytes inline. The values are
  the same as before.

Each works without the other.

Status: measured, a small gain. Compile commands of a large app's builds on
Windows, processor time against the same toolchain without the patches, three
copies of each. The standard error is 0.03 to 0.12:

| | ARM64 release | ARM64 debug | x86-64 release | x86-64 debug |
|---|---|---|---|---|
| Both | -0.53% | -0.81% | -0.66% | -1.11% |
| `swift` alone | -0.34% | -0.63% | +0.25% | -0.77% |
| `llvm-project` alone | -0.17% | -0.19% | +0.12% | -0.84% |

The standard error covers different copies of one toolchain, not the chance
effects of a different code layout. Those are probably why each patch alone
seems to lose on x86-64 in release builds. The debug figures leave out one very
long job whose time depends on what runs beside it.

All object files of the app are the same with and without the patches. The
toolchains used a profile recorded before the change.

Tested: 13,683 of Swift's tests with the first patch, with no failure that the
compiler without it doesn't have. LLVM's ADT and support unit tests and Clang's
AST and unit tests with the second; a new test compares the inline hash with the
library's.

Repositories:

- `swift`: one commit on swiftlang/swift main `3e5bd8df1d2`.
- `llvm-project`: one commit on swiftlang/llvm-project `8827b53b4532`.
