# Checkpoint 327 — native FOV pair record status transfer

Source-original Google Camera 8.8.225.510547499.09
ARM64 `liblightcycle.so`, SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## New finding

Checkpoint326 identified the 128-byte input record format
and `0x318770` index selection. After selection the collector
calls `0x3170a4` at `0x318848`, passing the source as X0,
the temporary destination as X2 and a masked flag in W1.

The helper has a 74-instruction original ELF FDE:
`0x3170a4–0x3171cc`.
Its unmodified instructions set X20 to the source and X19 to
the destination, then perform:

```asm
0x317128  ldr w8, [x20, #0x40]
0x31712c  str w8, [x19, #0x40]
```

The 32-bit status is copied **without bit masking**.
Do not confuse this with the original registration producer's
`AND W0,W22,#1` *return* mask.

The disassembly additionally pinpoints `0x318b28–0x318ce8`
as a separate 112-instruction vector relocation/constructor
helper, called from `0x3188b4` when collector output
capacity is exhausted. Its complete behavior is not proven.

## Original-code evidence

Public [Playground run #42148963136](https://github.com/Persie0/Playground/actions/runs/42148963136)
succeeded with the original ELF checksum verified.

- Original disassembly covers 136 collector instructions,
  74 selected-record helper instructions, and 112 relocation
  helper instructions.
- Six original opcode pins were checked.
- Eight synthetic source record statuses were tested:
  0, 1, 2, 3, 9, 0x10000, 0x80000000, 0xffffffff.
  The original 0x3170c4..0x31712c fragment executed
  30 instruction PCs in each case.
- Every destination +0x40 uint32 was bitwise identical
  to the input +0x40 uint32.
- Nonlocal calls at 0x3f2d5c and 0x3cd2bc used explicit
  RET stubs. The original code around those calls was
  left unmodified.

Run `native_original_status_copy.py original.so --output
checkpoint327-original-status-transfer.json` after obtaining
the checksum-verified library. The private APK/ELF is not
committed; the public Playground workflow handles download
and verification.

## Limits and next research

The helper's full construction/cleanup, collector vector
push/growth, real registration result producer, generated
status words, camera optimizer and actual device output
remain unverified. Source execution of a bounded fragment
must not be advertised as execution of the full helper.

Next priority: reproduce the record insertion call at
`0x318860` (`0x1246e8`) and growth path at `0x3188b4`
(`0x318b28`), then verify the exact output record
statuses observed by checkpoint325's `+0x40` gate.
Keep numerical production calibration unchanged until the
producer and output records are proven.

Companion Rust source-copy model and eight-case fixture:
`Persie0/PhotosphereCleanroom`, checkpoint327 validation
documentation. All Actions validation is hosted in public
`Persie0/Playground` with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN` for read-only private checkout.
