# clang-deferred-merge

Clang's `MultiOnDiskHashTable` merged all of a declaration context's
on-disk lookup tables into one in-memory table at the first lookup. A Swift
job with C++ interoperability then looks up a few dozen names. The change
puts the merge off until lookups have paid for it or a module file is about
to be written; module files do not change. Build-time report section:
"Clang's deferred merge of lookup tables".

The same change in two forms. Apply one of them:

- llvm-project: the fix on swiftlang/llvm-project `stable/23.x`
  (`d97deca7feb4`), one commit, `772feb8bbc70`. The toolchains which were
  measured are built from this.
- llvm-project-upstream: the fix and its regression test on
  llvm/llvm-project main (`a4384646d473`), one commit, `1873a0ce36a2`. This
  is the form meant for upstream review; not sent.

No Swift repository changes with it.

Apply with `bin/protopatch apply clang-deferred-merge <checkout> --repo <name>`.
