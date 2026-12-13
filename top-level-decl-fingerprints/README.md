# top-level-decl-fingerprints

Finer-grained incremental Swift builds across module boundaries, for modules
built without library evolution. Today a change to a module's `.swiftmodule`
recompiles every file of every module that imports it. With these branches a
module publishes a fingerprint for each declaration it provides, the frontend
records which of them each source file used, and the driver recompiles a file
only when a fingerprint it used has changed.

Measurements and status:
"Top-level decl fingerprints"
in the build-time report.

This is a prototype under review, not a proposal. Each series' `BASE` file
names the branch and commit it was exported from.

Repositories, in the order to apply them:

- swift, on swiftlang/swift `main` at `6bbbba45b8b4`
- swift-driver, on swiftlang/swift-driver `main` at `053868d430de`

The two series are one change: build the compiler and the driver from the
same export. The driver reads records that only this compiler writes, and a
driver from one version can reject the records of another.

Not here: the build-system side, 16 commits to the private repository of the
app measured, which make its CMake build schedule Swift targets on the
published fingerprints. They are on the branch
`nate/build-time/20261213/top-level-decl-fingerprints` of that repository,
based on `936a0a67d71e`.

Apply with `bin/protopatch apply top-level-decl-fingerprints <checkout> --repo <name>`.
