# coff-temperature-split

Repairs the split by temperature of `coff-basic-block-sections`
(`-mfs-split-by-temperature`), which made ARM64 compilers slower.

Status: repaired, but closed: no better than plain machine function
splitting. Processor time of the compile commands of a large app's debug
build, against compilers with IR-level PGO alone:

| | ARM64 | x86-64 |
|---|---|---|
| Machine function splitting | -0.2 to -0.4% | -0.7% |
| Split by temperature, before the repair | about +6.5% | -0.2% |
| Split by temperature, repaired | +0.2% | not measured |

Cause of the loss: on ARM64, `BranchRelaxation` put its trampolines after the
last block that isn't cold, which was in the warm part, so branches from hot
to warm code were inverted and hot code took half again as many branches.

- *Use trampolines between all sections in BranchRelaxation*: the repair. It
  is useful by itself; `llvm-pgo-fixes` has it on the upstream base.
- *Keep frequently joined blocks together when splitting by temperature*:
  no split across an edge that runs often (`-mfs-hot-edge-psi-cutoff`).

Repositories:

- `llvm-project`: 2 commits, stacked on `coff-block-counts`
  (`726747448a36`), of which they need nothing.
