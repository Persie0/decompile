# Checkpoint 328 — source-original FOV output record construction and growth

Source ELF: Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`,
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Decoded ELF-owned functions

Public [disassembly run 42154402837](https://github.com/Persie0/Playground/actions/runs/42154402837):

| Function | FDE | ARM64 instructions | Role |
| --- | --- | ---: | --- |
| `0x1246e8` | `0x1246e8–0x124880` | 102 | Copy/construct one 128-byte result record |
| `0x318b28` | `0x318b28–0x318ce8` | 112 | Grow result vector, relocate and insert |
| `0x318770` | `0x318770–0x318990` | 136 | Collector with direct and growth branches |
| `0x3170a4` | `0x3170a4–0x3171cc` | 74 | Temporary selected-record construction |

The collector invokes direct copy `0x1246e8` at
`0x318860` when `begin != end_capacity`.
When full it calls `0x318b28` at `0x3188b4`;
the grower invokes the *same* copy constructor at `0x318ba4`.

The original constructor loads a single 64-bit word from source +0x40
at `0x124720` and writes it to destination +0x40 at
`0x12472c`; this contains the complete u32 status and first
signed endpoint. It loads and writes the second endpoint (+0x48)
at `0x12471c` and `0x124728`.
Neither branch masks the status.

Two nested owned array descriptors start at +0x50 and +0x68.
When populated, the constructor allocates and copies 28-byte and
36-byte elements. The allocation sizes are determined from their
respective begin/end pointers. The +0x28 field has a separate
member-copy helper `0x3f1e70`, not decoded here.

The grower selects max(len+1, 2*old_capacity) records and requests
128 bytes per record from local allocator `0x3f19f4`. The relocation
loop transfers the +0x40/+0x48 fields while moving existing records'
owned memory and clearing source ownership members; it does not
deep-clone preexisting nested vectors.

## Source execution

Public [Playground run 42154988460](https://github.com/Persie0/Playground/actions/runs/42154988460)
passed 12 cases and 9 opcode pins:
7 direct-constructor cases with status words including high bits and
populated nested arrays; 5 growth cases with 0, 1, 2 and 3 records,
validating capacity changes, old statuses, appended status/endpoints,
and ownership behavior.

The full original `0x1246e8` and `0x318b28` functions executed
in Unicorn in bounded memory scenarios. Only external ABI boundaries
were replaced with test-only stubs:
`0x3f19f4` allocation, `0x3f1a98` release,
`0x3fbb60` memcpy, `0x3f1e70` member copy.
The original Android allocator and opaque member-copy implementation
were not executed. This is not a full producer/registration run.

Reproduce after obtaining checksum-verified `original.so`:

```sh
python3 -m pip install capstone unicorn
python3 research/photosphere/checkpoint328/native_original_output_vector.py \
  original.so --output checkpoint328-original-vector-exec.json
```

The source-original binary is *not* committed. Only the public
Playground workflow downloads it from the private release and
verifies both APK and ELF hashes.

## Rust companion and parity boundaries

The companion `PhotosphereCleanroom` checkpoint328 module preserves
the source-observed status/endpoint fields and nested row copies
without copying native pointer ownership. Native vector capacity
is modeled logically. Production FOV calibration remains unchanged.

**Still missing**: source-executed +0x28 member, registration producer,
real generated pair records, numerical optimizer, camera state, and
device-level panorama output. The checkpoint does not establish
1:1 numerical or pixel parity.

GitHub Actions always run in public `Persie0/Playground`, with
read-only private checkout using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
