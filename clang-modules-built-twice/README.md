# clang-modules-built-twice

On Windows swift-driver gives the emit-module job no MSVC runtime library
flags (`-D_MT -D_DLL`), which the compile jobs get, so the two kinds of job
use different module cache directories and every Clang module is built
twice. The fix passes the flags to the emit-module job, with a driver test.
Build-time report section:
"Clang modules built twice on Windows".

One local commit, `bd63d470`, not sent upstream.

Repositories, in the order to apply them:

- swift-driver: on swiftlang/swift-driver `8c41dc5e8437`.

Apply with `bin/protopatch apply clang-modules-built-twice <checkout> --repo <name>`.
