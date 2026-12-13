# windows-process-exit

Three independent changes to what happens around a process's end in a
build on Windows. Build-time report section:
"Process exit on Windows: teardown, driver busy wait, closed handle".

- swift-teardown: prototype. The frontend leaves its `ASTContext` to the
  process's exit instead of destroying it just before (`d9e0cf93f3b`).
- swift-closed-handle: a fix with a unit test. `ExecuteWithPipe` returned a
  process handle it had already closed, so macro plugin processes were never
  waited for (`ed3c2f2cfb1`).
- swift-corelibs-foundation: a fix, no test. `Process.waitUntilExit()` spun
  when called on a thread other than the launching one, which is how the
  Swift driver waits for each frontend (`8ed65ea6`). On
  swiftlang/swift-corelibs-foundation `1273fe735f10`.

Apply any of them, in any order. The teardown only pays on Windows together
with the Foundation fix.

The two swift series are two branches of swiftlang/swift. Both are stacked:
their base is the head of `lazy-cxx-conformances` (`e98a34ab25a`). Neither
needs it: each patch also applies to swiftlang/swift main `800d1edc4e9` by
itself (checked textually, not built).

Where a base above is the head of another series, apply that series first and
then this one on its branch: `bin/protopatch apply <this> <checkout> --repo
<name> --onto protopatch/<that>`.

Apply with `bin/protopatch apply windows-process-exit <checkout> --repo <name>`.
