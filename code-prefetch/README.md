# code-prefetch

Code that isn't in the second-level cache when it is to run stalls the processor
for about as long as an access to the third-level cache takes. LLVM can insert
prefetches of code where a basic block sections profile has directives for them
(`InsertCodePrefetch.cpp`), but only for ELF, only on X86, and not together with
`-basic-block-section-match-infer`.

This series makes it work on COFF, on AArch64 (`PRFM PLIL2KEEP`) and with
match-infer. Nothing changes without directives in the profile.

Status: written and tested, not measured, since a model leaves nothing to gain on
the machines that we build on.

From instruction traces of 20 pieces of Swift compile jobs, run through a model of
the Neoverse N2's caches (processor time saved):

| Second-level cache | 1 MB | 512 KB |
|---|---|---|
| Prefetches chosen from a trace and tried on the same trace | 0.90% | 2.44% |
| Chosen on one half of the traces, tried on the other | 0.09% | 1.20% |
| Chosen from block counts, the best of 30 settings | 0.02% | 0.09% |

Our ARM64 machine has 1 MB for each core. A benchmark there shows that the
instruction itself works: a call to code outside of the second-level cache takes
12 ns instead of 34 to 41 when the code was prefetched in time. On x86-64, Ice
Lake ignores the instruction (`PREFETCHIT1`); newer processors don't.

Block counts say how often a line of code runs, not when. Calls come in bursts,
so a line that rarely runs is in the cache far more often than its count
suggests. A useful choice needs a trace, and a small second-level cache.

Tested: four new tests; the tests of MC, of CodeGen for X86 and AArch64 and of
DebugInfo/COFF, 13,993 in all; and SQLite with its test workload, built for both
Windows targets with up to 25,000 prefetches in random places: the same output as
without. Nothing of it was run on Windows itself, except for the benchmark.

Repository: `llvm-project`, three commits on llvm/llvm-project `8827b53b4532`.
