# cxx-interop-import-cost

Two fixes for what a Swift frontend job pays with C++ interoperability on
Windows: IRGen finds `#pragma comment` declarations without deserializing
every declaration of every Clang module, and `LibcShims.h` declares the C
runtime's functions as imports. Build-time report section:
"C++ interop import cost".

Merged upstream as swiftlang/swift#94934 on 2026-12-04, reworded
(`5eac940d439`, `d8b0e17084d`). The series is here because the other swift
series of this project (`std-namespace-walk`, `lazy-cxx-conformances` and
the ones on top of them) are stacked on these two commits, as they were
built and measured.

Repositories, in the order to apply them:

- swift: on swiftlang/swift main `800d1edc4e9`.

Apply with `bin/protopatch apply cxx-interop-import-cost <checkout> --repo <name>`.
