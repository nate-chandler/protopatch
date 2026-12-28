# slow-path-splitting

Two small, often called functions of the Swift compiler had a stack frame, and
saved registers in it, only for their rare slow path. The slow path is a
function of its own now, so the common path needs no frame:

- `SILModule::getBuiltinInfo`: filling the cache for a builtin seen the first
  time.
- `SmallPtrSetImplBase::insert_imp_big`: growing the set.

Status: measured, a small gain on ARM64. The compiled code is the same. Compiler
processes of a large app's build on Windows ARM64, processor time against the
same toolchain without these patches (with everything marked "keep" for ARM64
in `windows-toolchain-pgo`), three copies of each, with the standard error:

| | Swift and C++ | Swift frontend | Clang |
|---|---|---|---|
| Release build | -0.42% ± 0.13 | -0.45% ± 0.13 | +0.12% ± 0.17 |
| Debug build | -0.13% ± 0.12 | -0.16% ± 0.13 | +0.24% ± 0.20 |

Only the release build's Swift gain stands clear of the noise. x86-64 is not
measured. The toolchain with the patches had its profile recorded anew.

What to know when splitting other functions this way:

- The slow path has to be a member function: LLVM's hot/cold splitting put a
  local one back.
- The fast path must not return through memory: `insert_imp_big` returned a
  `std::pair`, which kept the frame on Windows. It returns the bucket alone now,
  and whether the pointer is new shows in the number of entries.

Repositories, each works without the other:

- `swift`: `getBuiltinInfo`, on swiftlang/swift main `3e5bd8df1d2`.
- `llvm-project`: `SmallPtrSet`, on swiftlang/llvm-project `8827b53b4532`.
