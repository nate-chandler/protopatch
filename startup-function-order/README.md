# startup-function-order

lld can order functions by the traces of a temporal profile
(`-pgo-temporal-instrumentation`), so that a program touches fewer pages while it
starts, but only for ELF and Mach-O. The first patch adds this to lld-link:
`/irpgo-profile:<file> /bp-startup-sort:function`. An `/order` file takes
precedence: the functions listed there come first, and the profile orders the
others. The second patch looks each function of the traces up only once, which
saves 5 of 7 seconds of processor time in a link of 125,000 sections with a
profile of 195 MB.

Status: written, tested and measured on ARM64. No gain, so not used, and not
measured on x86-64.

Measured with all compile commands of a large app, on top of PGO with block counts,
where an order file from the counts places all code that ever ran. Here that file
was cut to the part that makes up 99% or 99.9% of the runs, and the profile ordered
the rest. Processor time against the full order file, three copies of each:

| ARM64 | Debug | Release |
|---|---|---|
| 99% | 0.00% ± 0.06 | -0.06% ± 0.10 |
| 99.9% | -0.01% ± 0.11 | -0.09% ± 0.08 |

Page faults per compile job fell by 190 to 360 for Swift (0.3 to 0.5%) and by 210 to
240 for C++ (1.1 to 1.3%) with the 99% cut. A model of the layout had promised 1,800
and 1,200. Why it is so far off was not looked into, since a page costs about a
microsecond and all of the promise was worth 0.13%.

It may do more for a program without an order file, or one that starts from disk;
neither was tried.

Tested: three new tests, and all of lld's tests: 3,225, of which the same four fail
with and without the patches. Without the options the output is the same as before.

Repository: `llvm-project`, two commits on llvm/llvm-project `8827b53b4532`.
