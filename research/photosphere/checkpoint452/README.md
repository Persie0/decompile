# Checkpoint 452 — original GCam Ceres registration dispatch and Problem owner provenance

## Verified source-native starting point

Checkpoint451 [public Playground native run #43365471165](https://github.com/Persie0/Playground/actions/runs/43365471165) passed a four-image, original GCam 8.8.225 ARM64 four-pair graph/postgraph/solver-gate fixture. The six native matcher-owned pairs have statuses `[0,0,0,0,2,0]`, point-record counts `[25,15,16,11,0,19]` (86 total), no line residual rows. For the five eligible pairs, the source native code assembled first-point HuberLoss(35), exact F32→F64 cost data, 56-byte cost owner, vtable `0x3fe060`, residual dimension **2**, parameter-block sizes **[4,4,2,1]** and four source-native parameter addresses. It stopped at `0x128e04 BL 0x133ba0`, **before executing that call**. Camera/provider snapshots and native four FOV deep copies were unchanged. Explicit test ABI joins remained for original solver X2 options input, source sample table and preloop X24/X25; Android `sin` was host substituted.

The checkpoint452 work deliberately begins with **original binary static evidence**, not a claim to have run the original Ceres registration.

## Exact original APK and ELF evidence

Original GCam APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`. Extracted original `liblightcycle.so` ARM64 ELF SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Public Playground scans [#43478052323](https://github.com/Persie0/Playground/actions/runs/43478052323) and [#43478515079](https://github.com/Persie0/Playground/actions/runs/43478515079) **PASSED** against these exact binaries, with checksummed private decompile read-only checkouts. The APK and ELF were removed before uploading source-only receipts. Only public `Persie0/Playground` Actions were used.

### Problem wrapper initialization

The source solver's earlier ARM64 code creates the owner at `SP+0x4a0`:

```text
0x128a3c  add  x0,sp,#0x4a0
0x128a40  str  d0,[sp,#0x4a8]
0x128a44  bl   #0x133b48

0x133b48  str  x30,[sp,#-0x20]!
0x133b4c  stp  x20,x19,[sp,#0x10]
0x133b50  mov  x19,x0
0x133b54  mov  w0,#0xc0        192-byte internal allocation
0x133b58  bl   #0x3f19f4
0x133b5c  mov  x20,x0
0x133b60  bl   #0x1342ec     internal constructor, NOT executed here
0x133b64  str  x20,[x19]     save PImpl pointer to SP+0x4a0
0x133b68  ldp  x20,x19,[sp,#0x10]
0x133b6c  ldr  x30,[sp],#0x20
0x133b70  ret
```

Thus the caller's `X0=SP+0x4a0` points to a small stack-held wrapper; its first word is the pointer to an independently allocated **192-byte internal object**. The original separate internal initialization at `0x1342ec` is not yet source-executed or fully characterized in this checkpoint. A second wrapper entry at `0x133b74` reads and nulls this pointer and calls a destructor/free path when non-null; checkpoint452 does not execute it.

### The residual-registration call is a forwarding entry

The exact source `0x128e04 BL 0x133ba0` invokes a two-instruction forwarding entry:

```text
0x133ba0  ldr  x0,[x0]       dereference the stack wrapper
0x133ba4  b    #0x134720    tail branch to underlying native implementation
```

The forwarded implementation at `0x134720` reveals the call's intended behavior:

```text
0x134720  sub  sp,sp,#0xd0    native call frame
0x13473c  cbz  x1,#0x134c50  reject null cost owner
0x134740  ldp  x9,x8,[x1,#8] read four-int32 parameter size vector bounds
0x134744  mov  w22,w4         caller's declared parameter count (4)
0x134750  sxtw x0,w22
0x134754  sub  x27,x8,x9
0x134758  asr  x24,x27,#2    byte length / four bytes per int32 size
0x13475c  cmp  x24,x0
0x134760  b.ne #0x134c70    reject mismatched parameter block count
0x134764  mov  x23,x3       source array of parameter data pointers
0x134768  mov  x20,x2       source native HuberLoss pointer
...
0x134840  lsl  x26,x24,#3
0x134844  ldr  x8,[x21,#8]  source cost parameter sizes
0x13484c  ldr  w2,[x8,x24,lsl #2]
0x134850  ldr  x1,[x23,x26]
0x134854  bl   #0x133bd0   parameter-block object lookup / create path
...
0x1348b4  mov  w0,#0x20    request 32-byte residual object
0x1348b8  bl   #0x3f19f4
0x1348bc  ldr  x8,[x19,#0x70]
0x1348c4  mov  x1,x21      source cost owner
0x1348c8  mov  x2,x20      source HuberLoss
0x1348dc  bl   #0x14d238   residual-object initialization path
...
0x134930  ldp  x8,x9,[x25,#0x20] source residual owner vector
0x134940  str  x9,[x8],#8  append object if capacity remains
0x134944  str  x8,[x25,#0x20]
```

The pointer/count checks, parameter-block-size traversal, parameter-object handling, separate 32-byte allocation and append to an internal vector provide strong source-native structural evidence that `0x134720` is the Ceres **AddResidualBlock-like registration path**. This source binary is stripped of useful Ceres symbols in this research fixture, so this is a behavioral identification from original instructions, **not** evidence of successfully executing or registering a residual.

**Important distinction:** The `0x133ba0` entry is only a PImpl forwarding thunk. The fact that it is the caller's immediate branch target does **not** make `0x133ba0` itself the body of residual registration; that behavior is in `0x134720` and its downstream native helpers.

## Executed vs not executed

- **Source-original static scan verified:** Original entry and forwarding instructions; 192-byte internal object allocation/call to initializer `0x1342ec`; original `SP+0x4a0` wrapper construction; `0x134720` original parameter count check, size traversal, parameter-object creation and residual-vector insertion branches.
- **Previously source-native executed (checkpoint451):** Five first-point wrapper and four parameter argument assembly paths, stopping before `0x128e04`.
- **NOT executed or proven:** `0x133b48` original Problem wrapper constructor; native `0x1342ec` internal Problem constructor; entry `0x133ba0` and body `0x134720` on the source four-image VM; Ceres AddResidualBlock registration return value or side effects; all 86 observation residuals; numerical point residuals/derivatives; full optimizer/SessionImpl::Flush; Android Bionic math parity; panorama pixels.

## Reproducibility and next frontier

Source scanner: `research/photosphere/checkpoint452/scan_original_133ba0_callee_identity.py`. It pins the unchanged original ELF SHA and records opcode-by-opcode instructions at the source original solver stack owner, native wrapper initializer, `0x133ba0` forwarder and `0x134720` internal target, plus the preceding first-point call arguments. The scan includes additional nearby original entrypoints for disambiguation, rather than assuming all adjacent addresses are part of the same native method.

**Next checkpoint453:** Scan the full original `0x1342ec` 192-byte Problem initializer and the `0x14d238` residual object constructor, then attempt a **bounded** same-VM native construction of the original `SP+0x4a0` wrapper/PImpl *before* any `0x128e04` AddResidualBlock call. Fail closed if an allocator, original GOT pointer, vtable, call frame, PImpl size/ownership or ABI branch is unresolved. Do **not** substitute a synthetic Ceres Problem object to force the registration path. Only after this should bounded source-native registration and ultimately all residuals/numerical optimization be attempted.

Use GitHub Actions solely in **public `Persie0/Playground`**, with exact pinned private decompile source checkout authenticated via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; original APK/ELF are deleted before artifacts. Do not run Actions in private research or production repos. No PhotosphereRust code changes are justified by this static-only checkpoint.
