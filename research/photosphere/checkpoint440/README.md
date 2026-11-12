# Checkpoint440 — native six-pair postgraph gate and four-vector FOV handoff

## Verified starting point

[Public Playground checkpoint439 #43103348098](https://github.com/Persie0/Playground/actions/runs/43103348098) verified the checksum-pinned original GCam 8.8.225 ARM64 library `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Its original postgraph helper completed on the **six original matcher-generated** pair records: five status 0, one status 2, six source-native status reads, zero pair-status writes. The exact imported symbol at `0x3fbcb0` is `sin`, replaced only for the controlled Unicorn test by host `math.sin`. This is NOT Bionic bit-exact math or a natural full Flush.

## New native execution

The status loop reads `ldr w11, [x10, #0x40]` at `0x11cf10` and executes `cbnz w11, #0x11cefc` at `0x11cf14`. The new observer records, per original source-owned pair:

- the original 128-byte record index, endpoint/status data and observed `W11`;
- the **actual native next PC** after the original `CBNZ`, rather than a host-imposed eligibility decision;
- whether the original branch goes to nonzero skip `0x11cefc` or falls through to the native status-zero path `0x11cf18`.

No pair status, score, descriptors or graph bytes are modified by this observer.

After original postgraph returns, the new FOV probe attempts source-original finalizer `0x11ec00..0x11ec3c`, invoking the unchanged native four owner-copy helpers:

| Estimator source | FOV destination | Native helper | Contents |
| --- | --- | --- | --- |
| `+0xf8` | `owner+0x48` | `0x124098` | six 128-byte matcher pair records |
| `+0x110` | `owner+0x60` | `0x124880` | four 24-byte node/tree records |
| `+0x128` | `owner+0x78` | `0x12512c` | two 12-byte pair-index triangles |
| `+0x140` | `owner+0x90` | `0x12512c` | two 12-byte image-index triangles |

The downstream FOV owner pointer `estimator+0x270` and zero-initialized destination headers are an explicitly test-supplied **ABI join**. The unexecuted original solver phase between postgraph and copy is deliberately skipped; a complete natural finalizer is NOT claimed. A preexisting nonzero owner pointer is never overwritten. Native source vectors remain immutable in the test. On success, the FOV backing allocations must not alias the source. Pair matrices/scores/statuses/endpoints and triangle payloads are compared exactly. 24-byte node/tree payloads may require deep-copy pointer relocation, so only node count and independent ownership are asserted.

The probe reports **actual native execution errors** rather than forging a completed copy. The next status-zero nested-weight math and Ceres remain separate, unresolved boundaries, even if this copy succeeds.

## Run

```sh
PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_FOV440=1 \
 python3 research/photosphere/checkpoint395/native_third_original_postlink_tree_frontier.py
```

Validate only through **public** `Persie0/Playground` Actions using a read-only, exact-SHA private research checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 before native execution. Never archive the proprietary APK or ELF; upload only text receipts. No private-repository Actions, no synthetic status transitions, and no production Rust changes without proven native semantics.
