# coff-import-hints

A program imports a function of a DLL by name and with a hint: the place of the
name in the DLL's sorted table of names. The loader looks there first, and searches the
table only if it finds another name. Import libraries from lld-link have no hints, so nearly
every import is searched for, at each start of the program. The patch writes them, as
link.exe does.

This matters for compilers, which are started thousands of times in a build:
swift-frontend has 5,870 imports by name, clang 2,443.

Status: written, tested and measured.

Millions of cycles for one start (`--version`), median of 100, the same images with the hints corrected:

| | ARM64 | with hints | x86-64 | with hints |
|---|---|---|---|---|
| clang | 128.6 | 126.5 | 76.6 | 74.8 |
| swift-frontend | 251.4 | 234.4 | 141.1 | 138.5 |
| lld-link | 75.0 | 73.1 | 45.0 | 43.4 |

Processor time of the compile commands of a large app, with the hints in the compilers' images corrected
(three copies of each, all object files the same):

| | Debug | Release |
|---|---|---|
| ARM64 | -0.1% | -0.1% |
| x86-64 | -0.2% | 0.0% |

That is within what copies of one compiler differ by. From the cycles for each start one expects 0.3% in a debug build and 0.1%
in a release build on ARM64.

Tested: a new test, and lld's COFF and MinGW tests: 538 pass, two fail with and without the patch.

Repository: `llvm-project`, one commit on llvm/llvm-project `8827b53b4532`.
