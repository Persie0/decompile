# Retained boundary output is needed for the blender join

The complete original mask caller populates the source owner's `+0x70` vector of per-level boundary triples as well as modifying coefficients. The subsequent parent path passes that source owner as argument one to `0x323bc4`.

Four selected original instruction assertions independently retain its receiver ancestry: `0x323be8` copies argument x1 into x20; `0x323c7c` saves x20 at stack+0x10; `0x323c94` restores it in the level loop; `0x323ca8` loads the source data field `[x20+0x70]`. This is distinct from the earlier virtual method slot `+0x70` at `0x323bf8`. The selected assertions and ELF digest are recorded in `boundary-output-consumer.json`; no complete native function body is reproduced.

The initial independent coefficient-only prototype therefore omitted observable native output needed to join the later blending/contrast merge. The final API returns owned ordered records per level, with checked allocation before any coefficient mutation. A fixture-first record assertion fails on the omitted-output prototype and passes after retention. The live differential checks all 10,124 records, in order, alongside all 196,709 coefficients.

This closes output ownership for the isolated mask primitive. It does not establish the downstream merge/normalization formula or complete production integration.
