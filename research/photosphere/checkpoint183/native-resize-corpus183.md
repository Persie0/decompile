# Native resize wrapper corpus183

This is a new, hash-guarded corpus of fresh executions through original wrapper `0x39e91c`. It contains 216 calls: 108 one-channel cases and 108 interleaved RGB3 cases, covering 12 source/destination shapes with nine input seeds per shape and channel count. The active source inputs total 14,256 bytes. It is a new deterministic corpus, not a recovery of the earlier lost 216-case vector set.

Run `python3 research/photosphere/checkpoint183/native-resize-corpus183.py`. It verifies the restored ELF SHA, recreates every test input, runs the native wrapper, checks state dimensions/channel count and wrapper success, records active output bytes and hashes, checks destination-row padding, and compares the resulting JSON SHA-256 with `ac94e34ef817a6ee55abc748d0281d037f903eca583358fc682161138170a971`. The exact case inputs, active outputs, state words and call counts are in `native-resize-corpus183.json`.

The source/destination shapes `(src_w,src_h,dst_w,dst_h)` are:

`(1,1,1,1)`, `(2,2,2,2)`, `(3,3,3,3)`, `(5,3,5,2)`, `(5,5,3,3)`, `(7,5,4,3)`, `(9,3,8,2)`, `(11,7,6,4)`, `(8,7,5,7)`, `(3,9,3,8)`, `(6,4,5,3)`, and `(12,8,1,1)`.

For each case, active input byte at `(y,x,c)` is `(y*41 + x*17 + c*73 + seed*29 + case*11) & 255`. Seeds run from 0 through 8. Source row padding is filled with `0xd3`; destination storage begins as `0xa5`. Source and destination strides vary independently: source adds 0, 1, or 3 padding bytes per row according to the seed; destination adds 0, 2, or 1 padding bytes according to `(seed+case) mod 3`. Of 216 cases, 144 use padded source rows and 144 use padded destination rows. Destination row padding remained `0xa5` in every case with destination padding.

The wrapper ABI used in every run is eight register arguments in `x0`–`x7`, followed by argument nine (destination stride) in its own 8-byte slot at entry `[sp]`, then argument ten (channel count) in the next 8-byte slot at `[sp+8]`. The native initializer, row core, LUTs and wrapper execute from the ELF. The probe intercepts allocator addresses `0x3f1a90` (`malloc`), `0x3f1aa0` (`free`) and `0x3fbba0` (`memset`). Observed totals were 216 `malloc`, 0 `free`, and 216 `memset` calls. Thus this corpus tests the native transform while substituting these three external memory helpers; it does not test allocation failure or production allocation behavior.

The corpus verifies these exact generated cases and layouts. It does not recover the earlier lost input corpus, prove behavior for arbitrary dimensions or strides, establish every Q30 boundary, or constitute a full 1:1 port into the production builder.
