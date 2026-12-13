# lazy-cxx-record-members

Prototypes C and F: a C++ record's operators and conversion functions (C)
and its fields (F) are imported when first needed, not with the record. F
is a ceiling, not a correct compiler. Shelved: fewer declarations
materialized, no time on a whole build. Build-time report section:
"Lazy import of C++ record members".

Two commits:

- `0001` is upstream's lazy constructor stack as it was on 2026-12-03
  (swiftlang/swift #93718, #93789, #94330, #95041, #95043), squashed. It is
  John Hui's work, not this project's, and is here only because the
  prototype was built and measured on it. #93718, #93789 and #94330 have
  merged since; #95041 was closed.
- `0002` is the prototype (`f8267a2d898`). It adds two letters to the
  environment variable `CXXIC_PROTO` of `cxx-operator-candidates`. To take
  it up again, rebase it onto what upstream merged instead of applying
  `0001`.

Repositories, in the order to apply them:

- swift: stacked. Its base is the head of `cxx-operator-candidates`
  (`41ddcb1875b`).

Where a base above is the head of another series, apply that series first and
then this one on its branch: `bin/protopatch apply <this> <checkout> --repo
<name> --onto protopatch/<that>`.

Apply with `bin/protopatch apply lazy-cxx-record-members <checkout> --repo <name>`.
