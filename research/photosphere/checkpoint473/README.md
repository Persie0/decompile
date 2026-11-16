# Photosphere checkpoint473 — original ARM64 first residual-vector 8-byte allocation

## Verified predecessor

[Checkpoint472](../checkpoint472/README.md), [public Playground run #43886954919](https://github.com/Persie0/Playground/actions/runs/43886954919), **passed** the complete original GCam 8.8.225 source-native Ceres chain through the original caller after the first residual-owner constructor. The actual caller took its **residual-vector no-capacity path** and stopped before its source-original **`0x134994 BL #0x3f19f4`**, requesting **8 bytes** in `X0`. The first residual was constructed and contained a copied four-parameter pointer array, but **not yet appended** to the Ceres Problem residual vector.

Original APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Opt-in source native checkpoint473 — verified

Run with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES473=1`. The flag implies and validates every earlier original source-native predecessor through checkpoint472. Other opt-in modes remain unchanged.

`live_first_residual_vector_allocation.py` resumes the **exact same native VM** at original `0x134994 BL #0x3f19f4`; it pins the source ELF opcode and validates `X0=8` at the true ARM64 callsite, then observes the declared **host-substituted** native malloc import and source return at `0x134998`. It records the aligned allocation pointer and its 8-byte payload. It continues only original ARM64 caller instructions in the bounded `0x134998..0x134d00` window, stopping before a new BL/BLR/RET/BR or before a direct unconditional branch to a target outside the verified window. Unexpected PCs and source changes fail closed.

The probe snapshots the 192-byte Ceres Problem PImpl, four original 48-byte red-black tree nodes, four original 80-byte parameter owners, original source four-entry parameter-vector header and storage, both original four-parameter pointer arrays, source 32-byte residual owner containing original cost/Huber-loss/parameter-array pointer plus original `W4=0` metadata, 28-byte observation, and original point/cost/loss inputs. Only the residual-vector portion of the source auxiliary owner header at offsets `+0x18..+0x2f` is eligible for mutation by source-native vector growth; actual byte offsets and original before/after begin/end/capacity pointers are captured and asserted without Python repairs. The other state must remain byte-for-byte unchanged.

**Append detection is conditional on the actual native result**, not on the fact that malloc ran. The probe reports `original_residual_source_first_owner_append_observed=true` *only if* original native writes make the residual-vector begin equal the new allocation, end equal begin plus 8, capacity at least end, and the newly allocated memory actually contains the first constructed residual-owner pointer. An empty or not-yet-committed vector is reported as unregistered rather than simulated.

## Validation and limits

Validate only through **public `Persie0/Playground` GitHub Actions**; checkout exact private decompile source SHA read-only via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK/ELF hashes, predecessors 454–472, native 473 trace and owner-vector postconditions, original matcher/camera/point invariants, binary cleanup on success or failure and source-only diagnostic upload.

Original imported `malloc` remains a VM **host substitute**, not Android Bionic parity. This checkpoint alone does not establish all source Ceres residuals registered, residual cost/Jacobian evaluation, nonlinear optimization, exposure harmonization or panorama pixel parity. Do not change PhotosphereRust based only on unobserved internal Ceres effects.

## Public source-native verification — 16 November 2026

[Public Playground Actions run #43891927064](https://github.com/Persie0/Playground/actions/runs/43891927064) **PASSED** every stage: exact private research source SHA checked out read-only, Python syntax, source-original GCam APK/ARM64 ELF integrity, all native predecessor receipts through checkpoint472, this original 8-byte residual vector allocation and actual source append, camera/provider/matcher/point/Ceres checks, deletion of original proprietary APK/ELF, and source-only diagnostic upload. Public `Persie0/Playground` Actions pinned private research commit **`9c36736127d4575f2057515129a1947ca0f64b76`** using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No private-repository Actions ran.

The original ARM64 execution recorded **26 instruction-entry events**, one of which is the explicitly declared host-substituted malloc import. The original source path was:

```text
0x134994  bl   #0x3f19f4             original 8-byte malloc request (X0=8)
0x3f19f4  host-malloc-import          existing VM substitute, not Bionic
0x134998  mov  x24, x0               retain new 8-byte allocation
0x13499c  b    #0x1349a4
0x1349a4  add  x26, x24, x26, lsl #3
0x1349a8  ldr  x8, [sp, #0x30]       original constructed residual owner
0x1349ac  add  x27, x24, x27, lsl #3
0x1349b0  cmp  x23, #1
0x1349b4  str  x8, [x26], #8         ORIGINAL first residual-owner append
0x1349b8  b.lt #0x1349cc
0x1349cc  stp  x24, x26, [x25, #0x18]  commit vector begin/end
0x1349d0  str  x27, [x25, #0x28]    commit vector capacity
0x1349d4  cbz  x22, #0x1349e0
0x1349e0  ldrb w8, [x19, #0xc]
0x1349e4  cbz  w8, #0x1349f8
0x1349f8  ldr  w8, [x19]
0x1349fc  cmp  w8, #1
0x134a00  b.ne #0x134ac4
0x134a04  mov  x23, x19
0x134a08  ldr  x24, [x23, #0x98]!
0x134a0c  cbz  x24, #0x134a4c
0x134a4c  mov  x24, x23
0x134a50  ldr  x22, [x23]
0x134a54  cbnz x22, #0x134ab8
0x134a58  mov  w0, #0x30           next request: 48 bytes
0x134a5c  bl   #0x3f19f4           STOP BEFORE next native malloc
```

The source-native first residual-vector storage is **`0x7829e020`** (fixture pointer). Original native code changed the source-owned auxiliary residual vector header **`[begin,end,capacity]`** from `[0x0,0x0,0x0]` to **`[0x7829e020,0x7829e028,0x7829e028]`**, with changed byte offsets `[24,25,26,27,32,33,34,35,40,41,42,43]` in the original 56-byte owner header. The one occupied 8-byte allocation contains **the exact constructed residual-owner pointer**; this was checked against original source registers, native memory and the completed checkpoint471 constructed owner. Allocated 8-byte storage SHA256 at the checkpoint473 stop: **`0066eae4e5fe042804c13816078963e7c90392b49f775bd54b30088b515c6c15`**. Addresses and hashes are fixture-specific.

All four original 48-byte Ceres parameter red-black tree nodes, all four original 80-byte parameter owners, the 192-byte Problem PImpl, original four-parameter pointer vector and source result arrays, new constructed residual's 32-byte metadata and copied 32-byte four-owner pointer array, original point/cost/Huber loss, source cameras and matcher-owned data remained byte-for-byte unchanged.

**Precise scope:** The first source residual owner is **genuinely appended to the original Ceres auxiliary residual vector**, not merely allocated or predicted. The original caller then requests **48 additional bytes** at **`0x134a5c BL #0x3f19f4`** (`X0=0x30`) and has not executed that next call. Its surrounding source code reads from original Problem PImpl `+0x98` and checks for a previously existing owner; this strongly suggests additional residual bookkeeping, but the 48-byte allocation and any red-black tree insertion or full registration beyond this call remain unverified.

**Next checkpoint474:** execute the original source `0x134a5c BL #0x3f19f4` 48-byte allocation under the existing declared VM host allocator and follow original ARM64 residual-owner registration/lookup/insertion until the next dependency. Verify node provenance, changes to any source Ceres residual-owned map and retained first residual-vector entry before claiming a completed registration. Still not verified: all 86 residual blocks, Ceres numeric residual/Jacobian calls, optimization, exposure harmonization or final panorama pixels. No PhotosphereRust port is justified from this internal bookkeeping milestone alone.
