# separate-module-emission

A fix to CMake's Ninja generator for Swift. With
`Swift_SEPARATE_MODULE_EMISSION` (CMake 4.4) a target's module is emitted in
a build edge of its own, so that the targets which import it need not wait
for its compilation. As released, that edge and the target's compile edge
share the Swift driver's incremental state: after a change to one source the
whole target is compiled again, and the compile edge is ordered after the
emit-module edge. The change takes the emit-module edge out of the driver's
incremental mode and drops that order, so that incremental builds work with
separate emission and the two edges run at once (CMake issue #27748). Not
proposed upstream yet.

Its measurements (clean builds and rebuilds of a large app, per host and per
shape of the build) are in the build-time report: "Separate module emission
without slower rebuilds".

Repositories. The two series are the same change on two bases; apply one:

- `CMake`: on CMake's master (`f80f633b`), the one for the merge request. It
  applies unchanged to master of 2026-12-10 (`88db83cb`) and to `release`
  (4.5.1).
- `CMake-4.4.5`: on the tag `v4.4.5`, the CMake which was built and measured.
  It does not apply to `release`.

Apply with `bin/protopatch apply separate-module-emission <checkout> --repo
<CMake|CMake-4.4.5>`.

Not here:

- The app's part is the branch `build_time_exploration_sme` of its private
  repository, one commit: CMake 4.4.5 for its build, and two changes which
  separate emission needs there. It does not turn separate emission on; the
  measured builds chose that when they were configured.
- An earlier draft (an output file map of its own for the emit-module edge)
  leaves a module stale after a change to an imported module, as the commit
  message says, and is not exported.
