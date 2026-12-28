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

- An earlier draft (an output file map of its own for the emit-module edge)
  leaves a module stale after a change to an imported module, as the commit
  message says, and is not exported.

## Results: release builds on Windows

Clean release builds of a large app (optimized, not whole-module, Ninja) with
the `CMake-4.4.5` series. Mean wall time of the build step, three builds each
unless the row says otherwise.

| | ARM64, 32 cores | x86-64, 16 cores, 32 threads |
|---|---|---|
| Separate emission off | 865 s | 901 s |
| On | 353 s (-59%) | 466 s (-48%) |
| On, with fewer jobs: ninja `-j 24`, `CMAKE_Swift_NUM_THREADS=8` (one build) | not measured | 408 s (-55%) |
| Off and on, without an index store (one build each) | not measured | 867 and 418 s (-52%) |
| Processor time, on against off | +8% | +23% |
| Peak committed memory of the build, off and on | 16-17 and 38-39 GB | 16-17 and 26-30 GB |

The setting has to be passed on to Swift projects which are built as external
projects.

**Memory.** With fewer jobs the peak on x86-64 was 21 GB. That build was also
faster than the three with the default number of jobs, but because it stalled
less, not because of the limits. The stalls are probably contention on the
index store: the builds without one hardly had any. No trace was taken.

**Outputs.** Builds with separate emission off and on differ in the same files
as two builds with it off. The `.swiftmodule` files are identical; objects and libraries
are too, apart from debug information, time stamps and `.sw5hash`. PDB files
were not compared. In the one build with separate emission and without an index
store, 195 objects and two libraries made of them differ in those left-out
parts from all other builds, which is not explained.

**Is the fix needed?** For rebuilds, yes. For clean builds probably not: the
order which released CMake adds costs 5 s in a simulation of the build. Clean
release builds with a released CMake were not measured.
