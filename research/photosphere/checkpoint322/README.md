# Checkpoint 322 — original logger lazy initialization and secondary outputs

Original Google Camera 8.8.225.510547499.09
`liblightcycle.so` (ARM64), SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Context

Checkpoint321 source-executed the threshold `STLR/LDAR` and
the `0x3b8144` output-dispatch receiver loop, ending before
the two original paths:

- `0x3b8254` — lazy output-owner initialization;
- `0x3b81ac` — secondary logger branch when `W3 & 1 == 0`.

`native_original_output_branches.py` source-executes unmodified
ARM64 from `0x3b8144` through both paths, using synthetic
pre-allocated memory. Exactly **29 original opcodes are
individually pinned**. The experiment includes **9 case
executions, 6 original secondary receiver virtual `BLR`
calls**.

## Initialization at `0x3b8254`

When the atomic lazy-init guard byte at original `0x42d818`
is zero, the original code enters `0x3b8254` before
receiver dispatch. It executes these original calls:

1. `0x3f45dc` — lock/guard acquisition, returns a value
   tested by `CBZ W0` at `0x3b8268`;
2. If the test is nonzero, `0x3f19f4` allocation,
   `0x3b8514` object construction,
   global owner pointer store at `0x3b8288`,
   and `0x3f4734` guard release;
3. The original path returns to `0x3b8170`, with its
   regular early return at `0x3b81a8` for test `W3 & 1`.

Source original store `0x3b8288` is verified against memory
after execution. When the guard acquisition is stubbed to
zero, the original allocation/constructor/unlock calls
are skipped. When stubbed nonzero, they occur in the
listed order, with the allocated synthetic pointer stored
as owner.

**Unexecuted:** the actual native lock/allocator/constructor
and unlock implementation, actual real initialized object,
and repeated multithreaded initialization. Those helper
entries use return-only shims in this experiment.

## Secondary output at `0x3b81ac`

On the initialized path with `W3 & 1 == 0`, the original
code calls `0x3f73a8` (here substituted with a synthetic
pointer to a one-byte thread-local test value). The next
original conditional branch chooses:

- When the TLS byte is **1**, the original source loads
  message span `[begin, end-1]` and severity, then branches
  at `0x3b81dc` to the *Android-output entry*
  `0x3b86fc`. The controlled test registers are
  `X0=0x247000`, `X1=0x247011`, `W2=1`.
  The destination implementation is **not executed**.
- When the TLS byte is **0**, original code calls
  `0x3b9f84` (stubbed), reads global owner's paired
  receiver begin/end, calls each receiver's virtual
  method at vtable offset `+0x10` via original
  `BLR` at `0x3b8220`, then writes **0** back
  to the test TLS byte at original `0x3b8248`.
  It branches at `0x3b8250` to alternate output
  `0x3bb4b0` with `X0` pointing at the global owner.
  The destination implementation is **not executed**.

The source-original callback order and ABI return address
`0x3b8224` are checked for 0, 1, 2 and 3 secondary
receivers, with only the synthetic callback method entries
replaced by RET instructions. Output message preparation,
TLS access, tail output implementations and real native
callbacks remain unverified.

## Boundaries

This checkpoint **does not** establish actual Android
message delivery, process-global logger state, exact
receiver type, exceptional behavior or unconditional
diagnostic return. The modeled Rust counterpart is
deliberately isolated from the production stitching
pipeline and does not allocate/free or invoke real
receiver callbacks.

Full Photo Sphere capture, camera calibration/correction,
line-finder integration, seams and final pixels remain
separate 1:1 parity gaps.

Source execution and validation use only the **public
`Persie0/Playground`** GitHub Actions, with read-only
private checkout credentials
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
