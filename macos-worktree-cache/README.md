# macos-worktree-cache

The toolchain side of the compile cache across worktrees on macOS: two
changes to swift-driver, each on its own. Build-time report section:
"Compile cache hits in a second worktree on macOS".

## swift-driver: the precompiled bridging header named abstractly

With compilation caching and prefix mapping, swift-driver names a module's
precompiled bridging header by the header's base name in the working
directory, which the prefix map covers, as it already names modules
abstractly. Today the jobs of such a module are given the path where the
driver wrote the precompiled header: a temporary directory which is new in
every build, under a name with the dependency scan's context hash. That path
is in each job's cache key, so no job of a module with a bridging header is
found in the cache, in another worktree or in a second build of the same
one.

One local commit, `4f63be6c`, not sent upstream. A description for a pull
request is drafted.

What was checked (macOS, 2026-12-10): in a miniature of two worktrees on one
cache the changed driver gets the module with the bridging header answered
in the second worktree and in a second build of the first; a control driver
built from the same main misses both. The new test fails without the change;
`CachingBuildTests` and `ExplicitModuleBuildTests` pass (80 tests) with
Xcode 26.4.1's toolchain. Not run on the app measured and not on Windows.

## swift-driver-reverse-map: only what begins with a mapped prefix is parsed as a path

With a prefix map, the driver reverse maps every identifier of each
swiftdeps file which it reads, so that the paths under a mapped prefix are
real ones again. Today each identifier which is an absolute path is parsed
as one and compared with every mapped prefix component by component. A
source's swiftdeps file names every header and module interface which its
module depends on, so the driver does this for every source whose job runs,
compiled or answered from the cache, and nearly all of it finds nothing to
map. The change returns a string which does not begin with a mapped prefix
as it is: the compiler puts a mapped prefix in place of the original one as
the driver hands it over, so a mapped path begins with one.

One local commit, `89f3d2b4`, not sent upstream. A description for a pull
request is drafted.

What was checked (macOS, 2026-12-16): built into the driver of
swift-6.4.2-RELEASE and run on one module of a large app (120 sources, 570
paths in each source's swiftdeps file, 21 of them under the mapped prefix)
with every job run, the driver process retires 30.5 billion instructions
where the released driver retires 46.0 billion; with no job to run, 19.7
against 20.1 billion. On swift-driver main the new unit test and the
incremental build tests with a prefix map pass (17 tests) with Xcode
26.4.1's toolchain. Not run in a whole build of the app and not on Windows.

Why it matters: with the app's path mapping on and the released driver, a
clean build on a cache which the same worktree filled is 12.5% slower than
without the mapping, and one on an empty cache 2.4% slower. In the
instructions counted, this work of the driver's is the whole difference.

## Applying

The two series do not depend on each other:

- swift-driver: on swiftlang/swift-driver main `680a1c2f` (2026-12-10).
- swift-driver-reverse-map: on swiftlang/swift-driver main `ecf5af32`
  (2026-12-15).

Apply with `bin/protopatch apply macos-worktree-cache <checkout> --repo
swift-driver`, or `--repo swift-driver-reverse-map`.

Not here: the build system's side is a change to the app's private
repository, on the branch `nate/build-time/20261210/macos-worktree-cache`
there (twelve commits). Two of them work around what the first change fixes
(the precompiled headers kept in the build tree, and named in the output
file maps) and can go once a toolchain has it.
