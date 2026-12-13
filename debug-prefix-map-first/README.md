# debug-prefix-map-first

A draft alternative to swiftlang/swift#95183, "[DebugInfo] Apply prefix maps
to all files". Debug info names a file as a directory (what its path shares
with the compilation directory) and a name. The pull request keeps that
division and adds one special case, so that a `-debug-prefix-map` option for
a directory below the common prefix applies. The draft applies every option
to the file's whole path and to the compilation directory first and divides
the results, as Clang's `CGDebugInfo::createFile` does, and the special case
goes. It belongs to the compile cache across worktrees, where the debug info
must not name the worktree: the build system's change for Windows
waits for the pull request to drop a `-file-compilation-dir` workaround.
Build-time report section:
"Compile cache hits in a second worktree on Windows".

Two commits. The first is the pull request's as it stood on 2026-12-09
(`92332b04eaf`); the second is the draft (`3bd79977f71`), local only. Whether
the draft replaces the pull request's change is not decided; if it does, it
would be squashed into that commit.

Repositories, in the order to apply them:

- swift: on swiftlang/swift main `fa7623ad4e9`.

Apply with `bin/protopatch apply debug-prefix-map-first <checkout> --repo
swift`.

What was checked, with a frontend relinked from the one changed source
(not a full build):

- macOS (2026-12-09 and 10): the 49 tests which name a prefix map pass, apart
  from three which fail the same way without the change. The records differ
  from the pull request's in 8 of 26 cases tried; the second commit's message
  lists them by kind.
- Windows (2026-12-10, an x64 VM): the Windows test passes through lit with
  the draft's frontend (13 RUN commands) and fails with the pull request's;
  of 425 tests the same 13 fail as without the draft.
