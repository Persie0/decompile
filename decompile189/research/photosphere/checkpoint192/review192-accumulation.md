# Independent review: checkpoint 192 accumulation evidence

## Confirmed from the retained evidence

- The probe executes the original pinned ARM64 arithmetic blocks under Unicorn. It does not calculate outputs with the Python clamp formula: the emulator's stored value is read back as `actual`, then compared with that formula. Each signed-short and signed-byte block receives the full 7×7 cross product, including source zero, source/destination minimum values, both saturation directions, and unsaturated mixed-sign values. The fixture contains all 49 native outputs for each type. In particular, `(src=0,dst=-32768)` remains `-32768`, and `(src=-32768,dst=-32768)` becomes `-32767`; byte cases analogously preserve `-128` for zero source and clamp a nonzero contribution to `-127`.
- The zero skip, signed loads, add, and stores are asserted at their instruction addresses. The probe also exercises the compare/select clamp branches through native execution; those individual `cmp`/`csel` instructions are not listed in `assert_selected_instructions.py`, so the pinned numerical execution is the relevant clamp evidence.
- The boundary-consumer sequence loads the incoming and stored counts, performs `add w8,w9,w8`, and writes the sum. Missing keys go through a distinct insertion path. This confirms coordinate-keyed duplicate accumulation. Because this is a 32-bit `w` add, its machine-level arithmetic wraps modulo 2^32; neither the report nor fixtures demonstrate a boundary-count overflow case.
- I independently decoded the stated merge range `0x323f2c..0x3252b8` from the digest-pinned ELF and found 1,251 instructions and no vector-register operands. The scalar signed add/clamp branch descriptions are consistent with those instructions.

## Limits and porting assumptions

- The source-zero short case establishes why the merge must skip a zero incoming sample: a generic clamp of the destination would change the reserved `-32768` value to `-32767`. Nonzero input always enters the add/clamp path, including when either operand is the signed minimum.
- Boundary-count overflow behavior is instruction-supported as 32-bit wraparound, but no overflow fixture exercises it. A parity port should either use `wrapping_add` or establish a domain bound before using checked addition. The plausible production bound (few pyramid levels and small per-record occupancy) is an assumption here, not proved by this evidence.
- The coordinate-map arithmetic is supported by selected instructions only; no full boundary-map caller execution or duplicate-key numeric differential is present. Map iteration order is unresolved.
- The isolated instruction-block probes do not establish a standalone `0x323f2c` call, the caller's image-view/iterator semantics, every runtime branch/mode, the later weighted-float formula at `0x324f80+`, channel identity for parent calls, or whole-render parity. The report correctly keeps those outside its claim.
- The probe regenerates its JSON fixture in place and has no output-path option. I did not run it, so the reviewed fixture remained unchanged.
