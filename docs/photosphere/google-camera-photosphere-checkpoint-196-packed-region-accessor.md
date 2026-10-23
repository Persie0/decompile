# Checkpoint 196: packed region-coordinate accessor at `0x32a474`

## Correction to the recovered handoff

The recovered checkpoint 193–194 note called `0x32a474` a “normalizer node ABI.” Fresh disassembly and execution supersede that label: the function is an indexed container accessor that returns a raw 64-bit value from a nested entry. It does not perform pixel normalization. The identity of the returned node type and the downstream normalization operation are still unresolved.

The audited library is Google Camera 8.8.225.510547499.09 `liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Static caller and instruction evidence

Direct `BL 0x32a474` callers in `.text` are `0x3238b4`, `0x323cc0`, `0x324004`, `0x324060`, `0x329a14`, `0x32d060`, `0x32d250`, and `0x32d260`.

Selected instructions show this object access sequence:

1. Read the vector begin/end pointers from owner offset `+0x10` and derive its element count from the byte difference divided by eight.
2. Sign-extend the requested 32-bit index and branch to the native diagnostic path when the index is outside the count.
3. For index zero, read a dedicated pointer at owner offset `+8`. For a positive index, read `vector[index]` using an eight-byte element stride.
4. Follow the selected entry's pointer at `+8`, then return the 64-bit field at the next object's `+8`.

At caller `0x324004`, the caller splits the returned low and high 32-bit halves and combines them with other bounds. This supports interpreting the halves as a signed x/y coordinate pair, but that interpretation is a strong inference from caller use, not a recovered C++ type declaration.

The static assertions and direct routine probe are preserved in `checkpoint196/region-coordinate-accessor-probe.py`. Run with the checkpoint 195 pinned requirements and the same hash-pinned binary:

```sh
python3 -m pip install -r ../checkpoint195/requirements.txt
python3 region-coordinate-accessor-probe.py > region-coordinate-accessor-fixtures.json
```

The original native binary is not included. The script refuses to run against a different SHA-256.

## Executed native accessor cases

The probe executes `0x32a474` in Unicorn using a synthetic object graph matching the observed offsets. It sets a deliberately different vector element zero so the dedicated index-zero path is independently visible, then uses distinctive signed pairs for index zero, one, and two. All three native calls returned to the sentinel and transported the expected raw 64-bit values:

| Index | Signed pair supplied | Native return |
|---:|---:|---:|
| 0 | (7, -11) | `0xfffffff500000007` |
| 1 | (-23, 41) | `0x00000029ffffffe9` |
| 2 | (305419896, -2) | `0xfffffffe12345678` |

This confirms the selected field path for the synthetic layout, not a captured original Google heap object, parent operation, or panorama output.

## Port decision and next work

No app code was added for this accessor. The clean-room app has no corresponding C++ vector-node ABI, and porting this getter would not change pixel values. The separately validated checkpoint 195 interleave helper remains the only code change from this investigation, and it remains disconnected from the production RGB renderer.

Next, trace the accessor's concrete owners and follow the returned packed pair into the parent operation at `0x32114c`; identify where normalization, color conversion, and source-region coverage actually happen. The actual YCbCr-to-RGB ownership, seam-selection behavior, full parent lifecycle, device image equality, capture-point placement, and phone performance remain unproven. Complete Google Camera 1:1 parity is not established.
