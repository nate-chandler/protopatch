# std-namespace-walk

The first member lookup into a C++ namespace deserialized every member of
that namespace in every loaded module (`ClangImporter::loadExtensions`) and
did nothing with most of them. The change skips the namespaces which have
nothing for the loop to act on. Build-time report section:
"`std` namespace walk at type checking".

One local commit, `274d5349c5d`, not sent upstream; its message is to be
rewritten before it is.

Repositories, in the order to apply them:

- swift: stacked. Its base is the head of `cxx-interop-import-cost`
  (`88da3d3876b`). The patch also applies to swiftlang/swift main
  `800d1edc4e9` by itself (checked textually, not built).

Where a base above is the head of another series, apply that series first and
then this one on its branch: `bin/protopatch apply <this> <checkout> --repo
<name> --onto protopatch/<that>`.

Apply with `bin/protopatch apply std-namespace-walk <checkout> --repo <name>`.
