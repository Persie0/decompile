# Checkpoint 321 — original logger output dispatch and atomic threshold

Original GCam 8.8.225.510547499.09 ARM64 `liblightcycle.so`,
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

This checkpoint follows checkpoint320's original source-executed
severity-one logger finalizer/flush code to the *output path*
at `0x3b8144` and further establishes the global logging
threshold's ELF ownership and release/acquire operations.

## Original threshold: `0x42d854` in `.bss`

`scan_original_output_threshold.py` scans **800,909 original ARM64
instructions**, 8,546 ELF unwind entries, all 130 references to
the broader `0x42d000` page, and relevant function bodies.
The threshold address is within the source ELF's `.bss`
(`SHT_NOBITS`) and a `PT_LOAD` memory range but is **not file-backed**.
A normal ELF loader starts this range at zero; the actual live
value can subsequently change.

Exact original ARM64 setter `0x3b8794–0x3b87a0`:

```asm
0x3b8794  adrp x8, #0x42d000
0x3b8798  add  x8, x8, #0x854
0x3b879c  stlr w0, [x8]
0x3b87a0  ret
```

Getter `0x3b87f4–0x3b8800`:

```asm
0x3b87f4  adrp x8, #0x42d000
0x3b87f8  add  x8, x8, #0x854
0x3b87fc  ldar w0, [x8]
0x3b8800  ret
```

Source-executing these **unmodified** instructions with nine
synthetic signed input values (including `INT_MIN`, `-1`,
zero, `INT_MAX`) proves the 32-bit bit pattern is preserved.
The original `STLR` preserves 4-byte neighbors, and the
original `LDAR` reads back exactly the stored unsigned W0
bit pattern. This supports the Rust `AtomicU32`
`Ordering::Release`/`Acquire` model. The original process's
runtime global value and who/when calls the setter are **not
measured**.

## Original output helper: `0x3b8144–0x3b829c`

The helper contains **86 original ARM64 instructions**.
The executed bounded path is:

1. Read original atomic initialization flag via
   `LDARB W8,[0x42d818]` at `0x3b8168`.
2. When bit zero is clear, branch to initialization entry
   `0x3b8254` **before** calling receivers. We stop there;
   the initializer is not executed.
3. When initialized, load a receiver-pointer array. Each
   entry is called in order through the object's vtable
   method at offset `+0x10` (original `BLR X8` at
   `0x3b818c`, callback return to `0x3b8190`).
4. **Only after all receivers have been invoked** does
   original `0x3b8198` check bit zero of input `W3`.
   When set, the helper returns at `0x3b81a8`;
   when clear, it proceeds to the secondary output path
   `0x3b81ac`. We stop before executing that path.

`native_original_atomic_dispatch.py` executes the original
threshold getter/setter and output dispatch instructions from
the hash-pinned ELF using Unicorn. For receiver callbacks,
only synthetic vtable method entries are replaced by RET-only
test shims; the dispatcher itself remains original code.
The original initializer/secondary logger implementations
are **not executed**.

Observed: **9 atomic tests, 11 dispatch tests, 17 virtual method
calls, 22 exact original opcode pins**. Tests cover
0/1/2/3/4 receivers, ready vs not-ready initialization flags,
and W3 return/secondary flags. The output helper can call
receivers even when a later flag returns early. This is a
source execution result, not an interpretation from a C++ API name.

## Parity boundary

The companion Rust module models only an owned atomic threshold
and a bounded trace of these original receiver calls and branch
boundaries. It does not invoke real Android virtual method
callbacks, publish logs, initialize native output sinks or
change production stitching.

Actual Android initialization configuration, threshold writes,
device receiver objects, native virtual call effects and final
Photo Sphere capture/pixel parity remain **unverified**.

All GitHub Actions run in **public `Persie0/Playground`**
with read-only private checkouts using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
