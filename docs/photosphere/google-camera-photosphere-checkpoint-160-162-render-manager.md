# Photo Sphere checkpoints 160–162: typed session-manager and render-queue ownership

Date: 2026-10-20. Target: Google Camera 8.8.225.510547499.09 (version code 66251366).

APK SHA-256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.
ARM64 liblightcycle.so SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

All addresses below are raw ELF virtual addresses, not Ghidra's additional 0x100000 load-base convention.

## Reproducible evidence

| Checkpoint | Public run | Result | Purpose |
| --- | --- | --- | --- |
| 160 | [39458645265](https://github.com/Persie0/Playground/actions/runs/39458645265) | Passed | Relocation-aware exact global accesses and ELF unwind function ranges |
| 161 | [39458881018](https://github.com/Persie0/Playground/actions/runs/39458881018) | Passed | Manager creation, concrete RTTI/vtable and virtual methods |
| 162 | [39459722916](https://github.com/Persie0/Playground/actions/runs/39459722916) | Passed | Owned queue/renderer factories and concrete method tables |

Sources: [160](https://github.com/Persie0/Playground/blob/main/scripts/photosphere_manager_160.py), [161](https://github.com/Persie0/Playground/blob/main/scripts/photosphere_manager_161.py), [162](https://github.com/Persie0/Playground/blob/main/scripts/photosphere_manager_162.py). Each run verifies both original hashes before analysis. Capstone 5.0.6 and pyelftools 0.32 are pinned.

The first scanner decodes 1,045,100 executable-segment entries with skip-data handling and recovers 8,546 FDE ranges. This is a decoder inventory, not a count of actually executed instructions. It deliberately forgets register constants across branches, so its missing stores are not negative evidence. In particular, the manager installation below was found by reviewing the complete enclosing Init routine, not by claiming the first linear scan tracked every branch.

No original app or native library was executed. No device/session fixture was acquired.

## 1. Manager initialization is now tied to the actual JNI symbol

The exported symbol containing raw `0xeda20..0xedb8c` is:

`Java_com_google_android_apps_lightcycle_panorama_LightCycleNative_Init`.

It obtains the address of global `0x4170c8` via GOT relocation at `0x412010` and loads the current manager at `0xeda54`. When the global is null, the branch at `0xeda58` reaches factory `0x10efd0` from `0xeda84`; the returned object is installed into that global through `x21` at `0xeda90`.

Factory `0x10efd0..0x10f05c` allocates a 0x20-byte object, writes its actual vptr `0x3fd408` at `0x10f008`, creates a 1600-by-1200 LinearCamera using `0x331344`, and stores the camera at owner offset +0x10. It calls `0x11a0c8` and `0x118ae8`; the latter returns the owned object stored at manager +0x08.

This closes the concrete type/initialization question for the manager global in the inspected binary. It does not establish every later lifetime/race behavior on a phone.

## 2. Concrete SessionManagerImpl method table

The anonymous-namespace RTTI string starts at `0x6290e`; the broad printable-string match starts one byte earlier at `0x6290d` and includes a leading dollar byte. Looking up relocations to the unadjusted printable-string start misses this type. Checkpoint 161 checks both starts, follows the real RTTI relocation, and requires a zero offset-to-top plus executable destructor slots.

Concrete type: `cityblock::portable::(anonymous namespace)::SessionManagerImpl`.
Typeinfo: `0x3fd450`. Vptr: `0x3fd408`.

| Slot | Native method | Established role |
| --- | --- | --- |
| +0x00 | 0x10f05c | Destructor slot |
| +0x08 | 0x10f0ac | Deleting destructor slot |
| +0x10 | 0x10f0fc | Capture-session construction/configuration dispatch |
| +0x18 | 0x10f270 | Forwards finalization/enqueue arguments to owned queue +0x10 |
| +0x20 | 0x10f2e0 | Tail dispatch to owned queue +0x18 |
| +0x28 | 0x10f2f0 | Tail dispatch to owned queue +0x20 |
| +0x30 | 0x10f300 | Tail dispatch to owned camera +0x78 |

The inspected compiled methods make those receiver identities explicit: +0x18/+0x20/+0x28 load manager +0x08 before dispatch, while +0x30 loads manager +0x10.

The earlier broad candidate at `0x3fd468` was an inheritance/RTTI neighborhood, not this concrete manager's address point. Data after +0x30 in this concrete table are not more manager methods.

## 3. Owned queue and renderer are concretely identified

Factory `0x118ae8..0x118bb0` materializes queue vptr `0x3fda60`. Its RTTI identifies `SessionRendererQueueImpl`. Factory `0x11a0c8..0x11a0e8` materializes vptr `0x3fdac0`, whose RTTI identifies `SessionRendererImpl`.

The separate capture-session builder vptr `0x3fd478` is `CaptureSessionBuilderImpl`, not the render manager.

| Owner | Slot | Concrete target |
| --- | --- | --- |
| SessionRendererQueueImpl, vptr 0x3fda60 | +0x10 | 0x118d54 |
| SessionRendererQueueImpl, vptr 0x3fda60 | +0x18 | 0x11976c |
| SessionRendererQueueImpl, vptr 0x3fda60 | +0x20 | 0x119d34 |
| SessionRendererImpl, vptr 0x3fdac0 | +0x10 | 0x11a0e8 |

Thus the statically established render chain is:

1. JNI RenderNextSession reads global 0x4170c8.
2. SessionManagerImpl +0x20 enters 0x10f2e0.
3. That method dispatches to SessionRendererQueueImpl +0x18, 0x11976c.
4. The queue obtains a pending record under a lock, releases the lock before rendering, and invokes its owned renderer +0x10 at 0x119b34.
5. SessionRendererImpl +0x10 enters 0x11a0e8.
6. That method calls stitcher factory 0x31c614 at 0x11a140, then invokes the returned stitcher's +0x18 at 0x11a184.

This is stronger than matching the numeric +0x18 slot on unrelated objects. It confirms the synchronous native call chain at this boundary; broader Java threading, scheduling and device timing remain separate questions.

## 4. The previously unknown third global callsite is GetNextSessionStorage

The original exported symbol enclosing raw `0xee9dc..0xeed94` is `LightCycleNative_GetNextSessionStorage`. Its manager +0x28 call therefore reaches queue +0x20, concrete `0x119d34`.

That queue method inspects the front pending record under its lock and constructs a returned descriptor. It is not the FilePathSessionStorage metadata writer just because it accesses storage-related state. This resolves the unnamed third manager callsite from checkpoint 158.

## 5. Narrowed metadata-write follow-up

The known FilePathSessionStorage writer relocation remains:

`vptr 0x40cc50, slot +0x18 -> 0x319b74`.

The typed render chain above reaches post-render helper `0x119ff0` from queue `0x119b68`, after the renderer's success branch. Raw registers show its receiver in x23, obtained through a capture/provider virtual chain near `0x119a14..0x119a30`; output structures come from the render call. The existing checkpoints did not type that helper's writer receiver conclusively.

**Next precise target:** inspect complete `0x119ff0`, the provider +0x80/+0x38 chain that produces x23, and the storage constructor. Require actual concrete storage ownership and its virtual call before declaring the writer's provenance closed. No claim is made here that this helper is already proven to invoke the nine-key writer.

## 6. Independent implementation consequence

There is enough architectural and behavioral knowledge to seed [PhotosphereCleanroom](https://github.com/Persie0/PhotosphereCleanroom) from the independently authored PhotosphereRust engine, preserving provenance and excluding original implementation material. That does not make the engine a 1:1 app replacement.

A verified Java post-render mismatch was identified in the existing Rust engine: its typed reader called the strict raw parser, which rejected malformed/no-comma lines, and used Rust's Unicode trim instead of Java's control/ASCII trim. The new repository keeps the strict ordered parser separate and adds an explicitly named structural Java parser. Behavioral regression tests and engine validation are recorded in that repository.

Full parity still needs original-device captures, calibration/lens data, per-stage image comparisons, solver/mask/pyramid validation, all-mode lifecycle coverage and camera/UI integration. Passing host/cross-compilation tests does not settle these gaps.

## Checkpoint 163 follow-up

The typed writer handoff identified as the next target above is now established. See [checkpoint 163](google-camera-photosphere-checkpoint-163-typed-metadata-writer.md): SessionImpl +0x80 returns its owned storage, storage +0x38 produces a concrete FilePathSessionStorage clone, and post-render helper 0x119ff0 calls that receiver's +0x18 writer after rendering succeeds. The earlier uncertainty is retained above as the historical scope of checkpoints 160–162.
