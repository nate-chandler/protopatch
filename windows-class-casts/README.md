# windows-class-casts

On Windows, Swift code that casts to a final class (`x as? LoadInst`) called
the class's metadata accessor to get the address it compares with. The call is
not inlined. The patch compares with the address itself, as other platforms do
for classes whose metadata is initialized at run time. A class in another DLL
keeps the call, because its metadata's address might not be exported.

It matters for the Swift compiler: the optimizer passes written in Swift cast
instructions to their classes all the time. Accessors were 3.6% (ARM64) and
3.0% (x86-64) of the instructions that the compiler executed in the builds
below.

Status: measured, worth keeping for release builds. Compile commands of a large
app's builds on Windows, processor time against the same toolchain without the
patch, three copies of each, with the standard error:

| | ARM64 | x86-64 |
|---|---|---|
| Release build | -1.59% ± 0.07 | -1.87% ± 0.05 |
| Debug build | -0.34% ± 0.08 | -0.22% ± 0.10 |

The debug figures leave out one very long job whose time depends on what runs
beside it.

It changes the code of Windows programs too: 142 of about 12,000 object files of
the app's debug build differ, and so do 88 of about 10,000 in its release build.
The app itself was not timed.

Tested: IRGen's tests and a new one; casts to final classes of the same module,
of a static library and of a DLL, run on both architectures.

Repository: `swift`, one commit on swiftlang/swift main `6228f6664b2`.
