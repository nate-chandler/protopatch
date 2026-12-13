# cxx-operator-candidates

Prototypes A and B for the C++ operator candidates: when Swift looks for an
operator's witness, the importer leaves out the C++ operators (A) and the
Swift modules' operators (B) which cannot pass the lookup's filter, before
importing them. Shelved: a small module gains, a whole build does not.
Build-time report section:
"C++ operator candidates".

One local commit, `41ddcb1875b`. The prototypes are switched on by the
environment variable `CXXIC_PROTO`, read letter by letter; the commit
message has the letters and the known problem.

Repositories, in the order to apply them:

- swift: stacked. Its base is the head of `lazy-cxx-conformances`
  (`e98a34ab25a`).

Where a base above is the head of another series, apply that series first and
then this one on its branch: `bin/protopatch apply <this> <checkout> --repo
<name> --onto protopatch/<that>`.

Apply with `bin/protopatch apply cxx-operator-candidates <checkout> --repo <name>`.
