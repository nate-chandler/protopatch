# lazy-cxx-conformances

The Clang importer derives a C++ record's conformances to the Cxx module's
protocols when they are first asked for, not when the record is imported.
The iterator protocols are still derived at import. Build-time report section:
"Lazy derivation of C++ conformances".

One local commit, `e98a34ab25a`, not sent upstream.

Repositories, in the order to apply them:

- swift: stacked. Its base is the head of `std-namespace-walk`
  (`274d5349c5d`), which is on `cxx-interop-import-cost`.

Where a base above is the head of another series, apply that series first and
then this one on its branch: `bin/protopatch apply <this> <checkout> --repo
<name> --onto protopatch/<that>`.

Apply with `bin/protopatch apply lazy-cxx-conformances <checkout> --repo <name>`.
