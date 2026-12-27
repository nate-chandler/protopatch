# sil-lookup-hash

The Swift compiler looks a SIL function up in every module it has loaded, and
hashed the function's name again for each. Now it hashes the name once and
remembers which modules have the function.

Status: measured, worth having on its own, with or without PGO. The compiled
code is the same. A large app on Windows:

| ARM64 | Compiler without PGO | with PGO |
|---|---|---|
| Release build, wall time | -29% (1,386 to 981 s) | -34% |
| Release build, Swift frontend's processor time | -19% | -21% |
| Debug build, Swift frontend's processor time | -2.1% | -1.7% |

| x86-64 | Compiler without PGO | with PGO |
|---|---|---|
| Release build, wall time | -22% (1,366 to 1,060 s) | -26% |
| Release build, Swift frontend's processor time | -15% | -16% |
| Debug build, Swift frontend's processor time | not measured | -1.7% |

The gain depends on the job: half of the modules gain about 1% or less, a
tenth 42% or more, and one job went from 123 to 8 s. Those are the jobs which
import hundreds of modules and visit the vtables of large class hierarchies.

Repositories:

- `swift`: 2 commits on swiftlang/swift main `6228f6664b2`. Tested with 4,619
  lit tests in an assertions build, no failures.
- `swift-as-measured`: the same two on `3e5bd8df1d2`, which the measured
  toolchains were built from.
