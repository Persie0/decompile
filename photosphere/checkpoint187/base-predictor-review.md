# Independent review: native level-zero predictor probe

Reviewed `native_base_predictor.py`, `native_base_predictor_compare.py`, `native-base-predictor.md`, their emitted corpora, and the pinned AArch64 ELF at SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (4,286,776 bytes). No production code was edited.

## Result

I found no arithmetic, descriptor, stride, padding, or Q7 overflow blocker for the stated unsigned-byte input domain. The hardened rerun passed 14 direct predictor fixtures, the 169-shape predictor corpus, 8 Q7 wrapper cases, and 169 paired predictor-versus-higher-reducer cases. I additionally ran all 256 constant byte values through a 8×7 predictor plane and all 256 through the native Q7 wrapper; outputs remained exact and Q7 values stayed in `[0, 32640]`. Per-call completion and interception evidence is in [`native-base-predictor-verification.json`](native-base-predictor-verification.json).

The equivalence claim is valid for **all** byte-domain input planes, not just sampled fixtures: every phase has nonnegative coefficients summing to 16, followed by `(sum+8)>>4`. Consequently each horizontal intermediate remains in `[0,255]`. Storing it as u8 cannot change its integer value relative to the i16 reducer's scratch plane. Both native functions use the same endpoint phases and rounding, so the vertical pass receives identical values and yields identical output. This proof depends on the source domain being 0–255; it does not extend to arbitrary signed-i16 inputs.

## Checks against the ELF and harness

- The probe verifies the whole ELF SHA-256 before mapping each `PT_LOAD` segment at its ELF virtual address. It starts Unicorn directly at `0x3a3d48`; the Q7 mode starts at `0x3a3a8c`, which calls `0x3a3d48` and then executes native halfword shifts. The cross-check separately enters `0x3a4740` through `native_color_reduce.py`.
- Source and destination descriptors use the native fields consumed by the functions: data pointer `+0`, width `+8`, height `+0xc`, and byte row stride `+0x14`. Source stride is `width+3`; output stride is `2*out_width+4` bytes. The probes assert required output dimensions and read each active i16 output with the declared destination stride.
- The only functional interception is the temporary one-channel 8-bit image constructor call at `0xf0b28`, plus no-op handling for the unused wrapper destructor `0x3f1a98`. The constructor hook installs dimensions, data pointer and stride. Static `0xf0c44` code confirms that a one-channel, 8-bit image has row stride equal to width, matching the synthetic temporary descriptor. The filter, byte writes, halfword writes, vector paths and Q7 loop execute as mapped ELF code. The hook zeroes synthetic scratch, but all logical horizontal intermediate pixels are written by the native first pass before the vertical filter reads them; scratch-allocation padding is not part of the active descriptor.
- Each call now asserts the Unicorn program counter reaches the `0x70000000` return sentinel, records a hit on the native predictor entry (and on a Q7 scale instruction for `0x3a3a8c`), and requires exactly one constructor interception followed by exactly two destructor interceptions. A call that stops at the instruction-count cap or misses the expected native/hook path fails before its pixels are accepted.
- Horizontal intermediate evidence is consistent: `0x3a3d48` uses byte loads/stores (`ldrb`/`strb`, e.g. `0x3a3ec4/0x3a3ee4`), while final output uses halfword stores. Its temporary constructor receives the computed output width, height rounded up to odd, one channel and 8 bits. The higher reducer `0x3a4740` uses signed-halfword loads/stores for its intermediate and result.
- Destination row padding is initialized to `0xa7` and checked untouched after every row. The direct corpus covers 169 odd/even width/height combinations over `[3,4,5,6,7,8,9,15,16,17,32,33,34]`, so it covers both endpoint parities and widths around vector/tail boundaries. Fixture cases add impulses and padded strides.
- Q7 scaling at `0x3a3a8c` is an i16 left shift by 7 (NEON and scalar implementations). For the predictor's unsigned-byte result, the maximum is `255*128 = 32640`, below signed-i16 maximum `32767`; no wrap or saturation is possible. The wrapper performs modulo-halfword shift semantics in general, but all 0–255 predictor outputs are in the safe range.

## Review caveats

The generated corpora are finite samples, and the predictor probe does not capture/compare each temporary horizontal byte plane directly. The all-input equivalence conclusion instead follows from the nonnegative sum-16 kernels, observed native u8 intermediate stores, identical native phases, and the bound above. If the report wants purely empirical language, call out the mathematical proof explicitly as above.

The probes do not capture/compare every intermediate scratch byte directly; the byte-store instruction, native output comparisons and all-domain range argument support the intermediate-equivalence conclusion. The scope limits are correctly stated: this is the predictor and Q7 wrapper, not an execution of the complete `0x3297ec` builder, residual writes at `0x325e50`, or downstream collapse. The fixture does not establish full-image builder layout or behavior.

## Independent rerun

Commands rerun successfully:

```sh
python3 research/photosphere/checkpoint187/native_base_predictor.py
python3 research/photosphere/checkpoint187/native_base_predictor.py --corpus
python3 research/photosphere/checkpoint187/native_base_predictor.py --q7
python3 research/photosphere/checkpoint187/native_base_predictor_compare.py
python3 research/photosphere/checkpoint187/native_base_predictor_verify.py
```

The 256-value constant-plane checks were also run directly against `0x3a3d48` and `0x3a3a8c` via the probe's `run()` entry point. The verification aggregator records 608 predictor, 264 Q7 and 169 higher-reducer native entry invocations, each with return PC, watched-instruction hits, exact hook counts and output hash.
