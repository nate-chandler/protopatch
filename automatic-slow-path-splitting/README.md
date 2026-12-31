# automatic-slow-path-splitting

An LLVM pass that moves rarely taken paths into functions of their own. Off by
default: `-mllvm -split-slow-paths`.

Many small functions do their usual work without a call and with few registers,
but call something on a rare path: a cache is filled, a buffer grows. Every call
pays for the stack frame and the saved registers of that path. Shrink wrapping
doesn't help when values are live across the call, or when both paths share the
code that follows.

With an IR-level profile, the pass finds these paths, moves each to a function
of its own **with a copy of all code that can run after it**, and enters it with
a tail call. What is left of the original needs no frame. It splits only if at
most half of the calls take the path, the values it needs fit into argument
registers, and at least one instruction per call is saved.

`slow-path-splitting` does the same by hand for two functions. CodeExtractor (hot/cold
splitting, partial inlining) calls the region it moves and continues after it, so
the original keeps its frame.

Status: keep. It gains on ARM64 more than on x86-64, where at most four values
can be passed to a slow path.

Compile commands of a large app's builds on Windows, processor time with
compilers built with the pass against the same compilers without it, three
copies of each, with the standard error. Each toolchain has block counts of its own:

| | ARM64 | x86-64 |
|---|---|---|
| Debug build | -0.94% ± 0.08 | -0.40% ± 0.06 |
| Release build | -1.06% ± 0.09 | -0.38% ± 0.08 |

A model of the executed instructions predicted -1.6% and -1.4%.

The debug figures leave out one very long job whose time depends on what runs
beside it.

All object files of the app are the same with and without the pass, except for
three C++ files of the x86-64 release build. In four functions there, the first
patch, which isn't behind the option, turns a last call into a jump.

swift-frontend grows by 0.5% on ARM64 and 0.15% on x86-64.

To use it:

- Record block counts with the option on. The functions and blocks are others.
- The IR-level profile can stay: the pass runs after it is read.
- Functions without a profile aren't changed.

Not split, among others: functions with C++ exceptions or SEH, varargs,
coroutines, `swifttailcc`, Swift's `self` and error parameters, and functions
with an attribute the pass doesn't know.

The first patch is needed by the second and also repairs a bug: on x86-64, a
function that returns its result through a pointer could end in a jump to a
`swiftcc` function, which doesn't return that pointer in rax as the caller expects.

Tested: clang built with the pass makes the same 636 object files as without;
26,488 tests of clang have the same result. LLVM's code generation tests pass
with the option off. SQLite compiled for both Windows targets with the pass,
also with extreme settings, gives the right output, and its unwind information
is right by a model of the unwinder. No exception was thrown through a slow
function on Windows.

Repository: `llvm-project`, two commits on swiftlang/llvm-project `8827b53b4532`.
