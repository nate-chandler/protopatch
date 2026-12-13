# index-store-one-writer

Prototype: with the index store on, every compile job which imports a
module writes that module's index data again. With the environment variable
`CXXIC_INDEX_LOCK` set, one job writes it and the others leave it out.
Build-time report section:
"Index store off during the build", where it is
the alternative which keeps the store.

Both repositories are needed (Clang modules' index data is written by
Clang, Swift modules' by Swift); either order.

- llvm-project: on swiftlang/llvm-project. Stacked: its base is the head of
  `clang-deferred-merge`'s `llvm-project` series (`772feb8bbc70`). The patch
  also applies to `stable/23.x` `d97deca7feb4` by itself (checked textually,
  not built).
- swift: stacked. Its base is the head of `lazy-cxx-conformances`
  (`e98a34ab25a`). The patch also applies to swiftlang/swift main
  `800d1edc4e9` by itself (checked textually, not built).

Where a base above is the head of another series, apply that series first and
then this one on its branch: `bin/protopatch apply <this> <checkout> --repo
<name> --onto protopatch/<that>`.

Not here: the two build-system alternatives which were tried (the imported
modules indexed first by targets of their own; the store's path as a
setting) are changes to the private repository of the app measured, on local
branches there.

Apply with `bin/protopatch apply index-store-one-writer <checkout> --repo <name>`.
