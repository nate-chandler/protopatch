# early-block-counts

Would give the counts of `coff-block-counts` to the passes before register
allocation as well, not only to the final layout.

Status: stopped before it was finished, because an estimate said it can't
pay. Modelled change in the compilers' executed instructions, nothing timed:

| Counts loaded | ARM64 | x86-64 |
|---|---|---|
| after instruction selection | -0.07 to -0.11% | -0.03 to -0.06% |
| before register allocation | -0.04 to -0.06% | -0.06 to -0.07% |

The estimated block frequencies already agree with the recorded ones by about
94%, so there is little left to correct.

The series is the state it was stopped in, one commit without tests. It
includes the code that made the estimates, marked `SCRATCH`; the same code
made those for `windows-shrink-wrapping` and for splitting off slow paths.
See `windows-toolchain-pgo` for the latter.

Repositories:

- `llvm-project`: 1 commit, stacked on `coff-block-counts`
  (`726747448a36`).
