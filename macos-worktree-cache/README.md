# macos-worktree-cache

The toolchain side of the compile cache across worktrees on macOS. With
compilation caching and prefix mapping, swift-driver names a module's
precompiled bridging header by the header's base name in the working
directory, which the prefix map covers, as it already names modules
abstractly. Today the jobs of such a module are given the path where the
driver wrote the precompiled header: a temporary directory which is new in
every build, under a name with the dependency scan's context hash. That path
is in each job's cache key, so no job of a module with a bridging header is
found in the cache, in another worktree or in a second build of the same
one. Build-time report section:
"Compile cache hits in a second worktree on macOS".

One local commit, `4f63be6c`, not sent upstream. A description for a pull
request is drafted.

Repositories, in the order to apply them:

- swift-driver: on swiftlang/swift-driver main `680a1c2f` (2026-12-10).

Apply with `bin/protopatch apply macos-worktree-cache <checkout> --repo
swift-driver`.

What was checked (macOS, 2026-12-10): in a miniature of two worktrees on one
cache the changed driver gets the module with the bridging header answered
in the second worktree and in a second build of the first; a control driver
built from the same main misses both. The new test fails without the change;
`CachingBuildTests` and `ExplicitModuleBuildTests` pass (80 tests) with
Xcode 26.4.1's toolchain. Not run on the app measured and not on Windows.

Not here: the build system's side is a change to the app's private repository, on
the local branch `nate/build-time/20261210/macos-worktree-cache` there (seven
commits), with three further changes kept as patch files. Two of the branch's commits work around what this change fixes (the
precompiled headers kept in the build tree, and named in the output file
maps) and can go once a toolchain has it.
