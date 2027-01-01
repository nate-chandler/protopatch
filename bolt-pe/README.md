# bolt-pe

BOLT for Windows images (x86-64). BOLT rewrites a linked program: it orders the blocks of
its functions by how often they run. Upstream it reads ELF and Mach-O. This series adds PE:
it takes an .exe or .dll and the block counts that the compiler was given, and writes the
image with its executed functions moved to a new section.

- The old code stays, and each moved function's old entry jumps to the new one, since
  references relative to the image, as in Swift's metadata, can't be recognized.
- Unwind records are kept or chained to, never made up. The whole `.pdata` is written anew.
- No relocations are needed: on x86-64 every reference in code shows in the instruction.
- Edges are inferred from the block counts, starting from the compiler's branch probabilities.
- Functions without a block address map (Swift code, assembly) and those BOLT doesn't
  understand stay where they are.

The input needs a map of its blocks and a symbol table; neither changes the code:
`-Xclang -fbasic-block-address-map -Xclang -mllvm -Xclang -emit-bb-hash -Xclang -mllvm -Xclang -pgo-analysis-map=br-prob`
for the compiler, `/map /debug:symtab /opt:ref /opt:icf` for the linker.

Status: prototype for x86-64, measured. ARM64 isn't started: its unwind records hold lengths and
places of epilogues and would have to be written anew.

Taken jumps of SQLite in an emulator, in millions. The compiler had already ordered the
blocks by the same counts:

| | taken | |
|---|---|---|
| as linked | 5.319 | |
| BOLT, block counts alone | 5.282 | -0.7% |
| BOLT, block counts and the compiler's probabilities | 5.175 | -2.7% |
| BOLT, exact counts of edges | 5.164 | -2.9% |

On a compiler: clang, LLVM's DLL and swift-frontend, built with PGO and their blocks ordered by the
same counts. Processor time of the compile commands of a large app against the images as linked (three
copies of each, all object files the same):

| x86-64 | Debug | Release |
|---|---|---|
| Code moved, nothing else | 0.0% | +0.1% |
| Small functions inlined, blocks reordered | -0.4% | -0.3% |

The standard error is 0.13% and 0.06%. All of the gain is in Swift's commands (-0.5% and -0.3%), none in clang's.
Measured again with a newer toolchain: -0.7% (standard error 0.3%) and -0.4% (0.2%), again only in Swift's. BOLT
takes about half a minute for each image.

Programs that are changed after the link (a manifest, another allocator) have to be changed
again after BOLT, which needs the image that fits the map. Swift's crash reporter takes the code to end
where the headers say and loses frames in BOLT's section; LLVM's doesn't.

Tested: BOLT's own tests (324 pass, two need Linux tools and fail without the patches, too)
and 9 new ones; a checker that walks the old and the new code side by side, on SQLite and on a DLL of
29 MB (33,146 functions moved, 68 refused); SQLite on Windows, stopped at random
instructions and unwound, and with exceptions. No unwind failed in
9.3 million stops in the code of five rewritten programs, at about 27,000 different places in each, with all
preserved registers right at the end; two programs with a damaged record failed, as they should.

Repository: `llvm-project`, seven commits on llvm/llvm-project `8827b53b4532`.
