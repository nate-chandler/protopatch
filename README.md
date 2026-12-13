# protopatch

Prototype branches of public repositories (swiftlang's, llvm-project,
Kitware's CMake and the like), kept as patch series so they can be read and
rebuilt without being one click from a pull request upstream. Export takes
only the upstreams listed in `PUBLIC_UPSTREAMS` in `bin/protopatch`;
prototypes of any other repository stay on branches in that repository.

## Layout

```
<prototype>/
  README.md          what it is, its report section, the order to apply
  <repo>/            one folder per upstream repository it touches
    BASE             upstream, base commit, source branch, head, when
    0001-….patch     the branch's commits, as git format-patch writes them
```

Each export replaces the series and is tagged `<prototype>/<repo>/vN`. The
history of this repository keeps every earlier version. Link to the folder
for the latest, to a tag for one exact version.

## For the owner of a branch

- The clone may be shared. Change it only through `bin/protopatch`,
  which pulls, commits and pushes under a lock; never edit, commit or push in
  the clone by hand. Export and readme refuse a clone with uncommitted
  changes.
- Export after each change you want others to see:

  ```
  bin/protopatch export <prototype> <checkout> <branch> --base <upstream commit>
  ```

  `<prototype>` is a short kebab-case name, the same for every repository the
  prototype touches. The base is the upstream commit the branch starts from.
  The upstream is the checkout's `origin`; if it has none, or `origin` is a
  fork, name the public upstream with `--upstream <url>`. Export reads only
  the checkout's objects and leaves its working tree alone.
- Keep the branch linear (rebase, don't merge) and keep its commits as you
  mean others to read them: they are published as they are, not squashed.
- A prototype built on another: base it on that series' applied head and
  say so in the README.
- Export and readme refuse text with a forbidden term (see `bin/protopatch`
  for the list's format and place). The list belongs to whoever runs the
  tool and is not in this repository. Read every match; let through only a
  line which is not what its pattern means to catch, with
  `--allow-line <text of that line>`.
- Write the prototype's README in a file outside the clone and publish it
  with

  ```
  bin/protopatch readme <prototype> <file> [-m <message>]
  ```

  Say what it is, the title of its section in the build-time report, and
  which repositories to apply in what order. This repository's READMEs and
  commits name no closed-source product or repository and link no private
  document: say "a large app" or "the app's private repository", and give a
  report section by its title.

## Rebuilding a branch

```
bin/protopatch apply <prototype> <checkout> --repo <repo> [--onto <rev>]
```

makes `protopatch/<prototype>` at the base and applies the series. The
checkout needs the base commit (fetch upstream first) and a clean tree. A
series stacked on another names its author's commit as its base: apply the
lower series first, then this one with `--onto protopatch/<lower>`.

`bin/protopatch list` shows every series and its latest version.

## License

Each patch series is a change to its upstream repository and is under that
repository's license, as its own license file states. Everything else here
(`bin/`, `test/` and the READMEs) is under the Apache License 2.0 in
`LICENSE`.
