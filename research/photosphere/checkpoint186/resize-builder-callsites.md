# Resize wrapper callsites in the source and multilevel paths

## Scope and method

This is a bounded static-callsite note for the restored, hash-verified `research/native/liblightcycle.so`. A Capstone AArch64 scan of executable ELF sections searched direct `BL` instructions targeting raw ELF VA `0x39e91c`; it found two call instructions. The note records raw ELF addresses and the neighboring argument setup, without naming stripped functions beyond their raw entry addresses.

## Direct wrapper users

- At `0x117b70`, code in raw function `0x117b10` calls `0x39e91c` after placing `3` in the stack slot for argument 9 and the source channel value in argument 10. The existing checkpoint 183 source-path trace identifies this caller as `FUN_00117b10`, which dispatches to the fast RGB8 resizer when source width and height are each at least the destination dimensions; it otherwise uses `0x117bbc`. This call is the RGB3/source-image path.
- At `0x11fbcc`, code in raw function `0x11fb6c` calls the same wrapper after placing `1` in the channel-count slot. This is the one-channel path. The function compares source and destination dimensions before calling the fast wrapper and branches to its alternate path if either source dimension is smaller.

## Multilevel-path connection

The one-channel wrapper function `0x11fb6c` has two direct callers, at `0x3212c8` and `0x321318`, both inside the large raw function that begins at `0x32114c`. The wrapper calls occur after source/destination image descriptors and working dimensions have been prepared. The containing function then runs a level-index loop (`w22` values 0, 1, and 2) and invokes helpers including `0x3297ec`, `0x32a6a4`, and `0x323f2c`. The call graph therefore connects the one-channel resize to this multilevel image-processing path. The stripped binary does not establish the exact semantic names for these descriptors or prove that each wrapper call corresponds to a distinct pyramid level.

## Dynamic evidence boundary

`research/photosphere/checkpoint183/native-resize-followup.py` directly emulates `0x39e91c`, checks the expected ELF hash, and confirms the tested RGB3 result matches execution of initializer `0x39e5c8` plus row core `0x39e718`. Its tests exercise small gray and RGB3 shapes, not the callers at `0x117b70`, `0x11fbcc`, `0x3212c8`, or `0x321318`. Thus the direct caller map above is static evidence; wrapper output parity is dynamically confirmed only for the probe cases in that script.
