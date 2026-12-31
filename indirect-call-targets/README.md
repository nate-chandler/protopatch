# indirect-call-targets

PGO turns an indirect call into a direct one if the profile says that it mostly
goes to one function. On Windows many of those targets get lost while the profile
is recorded, for two reasons in the profile runtime:

- With `%m` in the file name, each process merges its counts into the file of an
  earlier one. The targets are addresses. If the image was loaded elsewhere the
  addresses from the file mean nothing in the new process, and the names can't be
  found afterwards. The runtime now finds the distance between the two images from the
  function addresses in both, and corrects the values. Position independent programs on
  other systems have the same problem.
- On Windows the file was never truncated before the merged profile was written, since
  a mapped file can't be. If the new profile is smaller, the end of the old one stays,
  and llvm-profdata rejects the file.

Status: written, tested and measured.

Calls whose target is unknown, in a profile of the compilers from builds of a large app:

| | Without | With |
|---|---|---|
| x86-64 | 36% | 8% |
| ARM64 | 18% | 7 to 8% |

Processor time of the compile commands of a large app, with the compilers trained anew with the fix,
against those trained without it (three copies of each, all object files the same):

| | Debug | Release |
|---|---|---|
| ARM64 | +0.1% | 0.0% |
| x86-64 | -0.2% | 0.0% |

Copies of one compiler differ by 0.1 to 0.3%, so no gain is shown. The profile is right now, but the calls whose
targets had been lost weren't worth much here.

Tested: a new test for each patch.

Repository: `llvm-project`, two commits on llvm/llvm-project `8827b53b4532`.
