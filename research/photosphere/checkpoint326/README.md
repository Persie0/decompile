# Checkpoint 326 — original FOV registration producer and record collector

Source-original Google Camera 8.8.225.510547499.09 ARM64
liblightcycle.so, SHA256
878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1

## Exact ELF unwind-owned functions

scan_original_registration_collector.py checksum-verifies the exact ELF
and decodes both original function ranges from .eh_frame:

| Original function | FDE | Source ARM64 instructions |
| --- | --- | ---: |
| Registration producer | 0xf1d48–0xf213c | 253 |
| Pair-result collector | 0x318770–0x318990 | 136 |

Total: 389 source-original instructions and 50 BL/BLR callsites.

### Registration producer 0xf1d48

The function begins by checking that its output pointer X4 is
non-null. It reads a 32-bit index/data vector descriptor from X3,
copies that input data to temporary storage, constructs registration
arguments, and calls an original virtual registration method at
0xf1e04.

If that virtual registration returns an unsuccessful W0 bit,
original 0xf1e08 branches to a diagnostic/failure path.

On a successful path it queries image count, iterates over
records with a source-visible 0x24-byte input stride and performs
numerous virtual calls for per-image processing. Final cleanup and
return occur at 0xf206c–0xf2090, with an exact source
AND W0,W22,#1: only the low bit of internal W22 reaches the caller.
Do not assume high status bits affect the registration success check.

The actual registration virtual method, robust residuals, camera
optimizer, image allocations and output state producer are
not yet source-executed.

### Pair-record collector 0x318770

The original FOV estimator calls 0x318770 to build the vector that
checkpoint325's acceptance gate consumes. The collector's source
scans a different vector of **128-byte input pair records**. For
each record it reads signed i32 endpoint indices from +0x44
and +0x48, compares them against the requested image index
stored in W1, and skips records that contain neither endpoint.

If either endpoint matches, it requires the second index to be
strictly greater than the first before invoking the original
result-construction helper at 0x3170a4. Otherwise it reaches
the original diagnostic entry 0x318928. This source check is
performed before the output record is constructed.

The source also contains original output allocation and construction
calls at 0x1246e8 and 0x318b28. This checkpoint deliberately
stops before these helpers and therefore **does not establish the
complete output vector**, memory ownership, constructed camera
pair metrics, or the real result status at +0x40.

## Executed original machine-code evidence

native_original_pair_selection.py executes the source-original
ARM64 collector and producer return epilogue from the SHA-pinned
binary in Unicorn, with controlled 128-byte input records.

- **14 collector cases**: zero/multiple unmatched records,
  matching first or second endpoint, later-record matching,
  negative signed indices, reversed endpoints and equal indices.
- For a candidate record it stops at **0x318834** before
  construction. For an invalid order it stops at **0x318928**
  before diagnostics. For no match it executes the original
  return and stops at the synthetic return address **0x230300**.
- **8 producer return cases** execute the original
  0xf206c–0xf2090 function epilogue with controlled W22
  statuses (0,1,2,3,4,5,INT_MAX,UINT_MAX), checking W0=status&1.
- **18 exact original opcode pins**.

The source-only selection and return instructions execute
unmodified. Original constructor 0x3170a4, native registration
virtual calls, output allocation, diagnostics and Android device
capture are **not** executed.

A previous failed run read synthetic record bytes relative to the
caller's SP, not the original function's post-prologue SP. It was
corrected and original machine-code execution succeeded. The
new fixture stores compact source PCs/case records; the public
Playground artifacts retain complete instruction traces.

## Companion Rust model

PhotosphereCleanroom now has an isolated native_fov_collector
module parsing the original 128-byte input format, selecting the
first matching record, validating ascending signed endpoints and
returning the exact source branch boundary. It also contains
the source-original producer W22&1 return model.

**It is intentionally NOT wired into production FOV calibration**:
the original robust registration producer, complete collector
output vector and actual registration record data are still
unknown. The application continues to use its validated Rust
adjacent-pair implementation and checkpoint325 acceptance gate.
Changing live camera geometry to an unsupported native record
assumption would worsen output rather than improve parity.

All GitHub Actions run in **public Persie0/Playground**.
Private repositories are checked out read-only with
secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN.
Full original FOV numerical, camera calibration and final pixel
1:1 parity remain unverified.
