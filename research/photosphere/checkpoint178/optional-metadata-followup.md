# Optional GPano metadata: provenance follow-up

This note records the bounded follow-up to the Photo Sphere optional-metadata audit. It separates recovered consumers and parsers from metadata producers. The source APK and stripped ARM64 ELF audited by the project are Google Camera 8.8.225.510547499.09 (SHA-256 values and JADX provenance are in `../implementation-map.md`). No full metadata parity is established.

## Verified consumer contract

The post-render Java consumer is `p000.eyb` (`LightCycleStitchTask`). It reads `session.meta` into a key/value map, then uses `Integer.valueOf` for the optional `source_photos_count`, `pose_heading`, and `yaw_correction_deg` values. Parse failure is caught and treated as a missing optional integer; the associated GPano attribute is omitted. Heading is emitted only when both heading inputs parse, using Java `int` addition (two's-complement overflow) and signed remainder after adding 720. The source-count field is also a signed `int` at this consumer boundary.

The Rust port now retains the raw imported map in `ImportedGoogleCameraSession.gpano_metadata` and offers `apply_gpano_metadata(&mut StitchConfig)` for an explicit opt-in by callers (`engine/src/session_storage.rs`). Supplying `Some(empty_map)` selects omission for absent optional fields; `None` retains the pre-existing inferred heading/count policy. That explicit call is the integration point for import clients. Automatically wiring imported metadata into every stitch would change policy for callers that currently rely on the default, so it needs a separate public API contract.

The Rust XMP consumer in `engine/src/gpano.rs` already uses optional `i32` parsing and wrapping heading arithmetic. The producer-side gap is intentional: do not synthesize source count, pose heading, dates, or GPS from image count, source poses, filesystem times, or EXIF absent provenance.

## Producer evidence and boundary

The native `session.meta` writer at raw ELF VA `0x319b74` (also identified as `FUN_00419b74` in the later Ghidra reports) opens the file with append mode and writes exactly nine rows: `version`, `filepath`, the six full/crop geometry values, and `yaw_correction_deg`. The adjacent native parser at raw `0x319d40` also recognizes `source_photos_count` at its record field `+0x4c`; a recognized input key is not evidence that this writer emits it. See `research/implementation-map.md`, sections 17 and 55–63, and the referenced checkpoints 87–91.

The native source-count literal has one known native cross-reference: the parser. No producer for it was identified in the inspected ELF. The recovered Java `eyb` consumer reads `first_photo_time`, `last_photo_time`, and `pose_heading`, but the inspected Java only assigns the metadata path and does not pre-seed these rows. The `exm` Java path writes capture orientations; that is not a `session.meta` producer. The date-format pattern `BcwGDRhrTsnlj.VnAvXx` is present as a declaration in JADX, but no assignment or use that supplies it was recovered. Searches of the bounded local Java subset do not establish an assignment elsewhere.

Accordingly, the evidence does **not** establish who supplies `source_photos_count`, either photo timestamp, `pose_heading`, or the date pattern at runtime. A second writer, an indirect native caller, or a runtime append remains possible. The native writer’s append behavior also means that absence from its fixed nine rows does not prove absence from a completed session. A real saved session or a complete writer/caller trace is needed to close that boundary. Checkpoints 172/177 are the next upstream leads; their full source files are not present in this checkout, so this note does not claim to have independently re-audited their raw artifacts.

## Concrete compatibility follow-up

`Integer.valueOf(String)` delegates to Java integer parsing, which accepts an ASCII leading `+`/`-` and decimal digits recognized by `Character.digit(char, 10)`. Consequently BMP Unicode decimal digits can parse on the active Java runtime; supplementary-plane digits arrive as surrogate `char`s and are rejected by this per-char conversion. The exact BMP digit repertoire depends on Android's Unicode tables. Rust `str::parse::<i32>()` accepts ASCII digits only, so the current port has a narrow runtime-dependent mismatch for exotic Unicode numeral strings. Ordinary ASCII metadata, sign handling, and overflow omission are covered. Do not broaden this to Unicode `White_Space`: Java's earlier `String.trim()` only removes code units `<= U+0020`, and the Rust raw-map parser mirrors that boundary.

If exact handling of malformed or exotic numeric strings becomes a requirement, add a separately tested UTF-16-code-unit parser matching the target Android `Character.digit` table (or establish that the runtime table is stable for the supported Android range). Keep this low priority until a captured fixture or a product contract depends on it; current API behavior is safe omission, not fatal failure.

The most useful next evidence is a stock-device session containing `session.meta`, original final JPEG, source JPEGs, and capture timing/location, or a targeted full-source audit of all Java and native paths that append to `session.meta`. Compare the exact optional keys and values in that artifact before implementing any producer. For date output, first recover where the pattern is assigned and what time zone/value feeds it; a declaration alone cannot justify a formatter.

## Reviewed local implementation points

- `engine/src/session_storage.rs`: raw-map preservation and explicit `apply_gpano_metadata` opt-in.
- `engine/src/java_metadata.rs`: Java `BufferedReader.readLine` / `String.trim` shape and duplicate-key behavior.
- `engine/src/gpano.rs`: optional XMP emission and signed wrapping heading calculation.
- `engine/docs/START_POSE_AND_METADATA.md` and `engine/docs/PARITY.md`: consumer contract and outstanding producer/runtime limits.
- `research/implementation-map.md`: recovered `eyb`, native writer/parser and current producer boundary.

## Full JADX archive recheck (2026-10-21)

I restored the original source-only archive from `Persie0/decompile` at commit `39d0e53` using the 26 raw ZIP chunks in `decompiled/google-camera/8.8.225.510547499.09/part-000` through `part-025`. The repository directory README records 11,855 JADX Java files, 12,693,580 ZIP bytes, and expected archive SHA-256 `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65`. The reconstructed ZIP is present at `research/original-java-restored/sources.zip`; its actual size and SHA-256 match those recorded values. The extracted tree under `research/original-java/` contains 11,855 `.java` files.

This is a new complete Java-source recheck, distinct from the earlier bounded-file inference:

- A full-tree search for `session.meta` finds only `p000/foc.java` assigning `new File(file, "session.meta").getAbsolutePath()` to `LocalSessionStorage.f6807h`, and `p000/eyb.java` reading that field. The other `f6807h` hits are its field declaration and `toString`; there is no Java `session.meta` writer.
- Full-tree literal searches for `first_photo_time`, `last_photo_time`, `source_photos_count`, and `pose_heading` return only the four map-reader branches in `p000/eyb.java` (around decompiled lines 394–400). There is no Java producer of these exact keys in this archive.
- The `eyb` path reads `first_photo_time` and `last_photo_time` through `eyr.m8056e(Map.Entry)`, which calls `Long.parseLong(value)` and wraps the result in `new Date(milliseconds)`; malformed values return null. It parses the three integer fields through `eyr.m8053b`, which calls `Integer.valueOf(value)` and catches `NumberFormatException`. GPano `FirstPhotoDate` and `LastPhotoDate` are emitted only when the corresponding parsed dates are non-null, using the XMP date wrapper with GMT. `SourcePhotosCount` is emitted for a non-null parsed integer. Pose heading is emitted only when both `pose_heading` and `yaw_correction_deg` parse, with Java `int` arithmetic `(pose + correction + 720) % 360`.
- The `BcwGDRhrTsnlj.VnAvXx` full-tree search returns exactly a field declaration in `com/google/android/libraries/performance/primes/transmitter/clearcut/Hbk/BcwGDRhrTsnlj.java` and one use in unrelated `p000/C0167es.java`, where it initializes a `DecimalFormat` inside a date/time formatter. The full archive has no Java assignment to `VnAvXx`; the decompiled holder declares many similarly injected string fields without initializers. This disproves treating that identifier as a recovered GPano date pattern. JADX may omit generated/injected initialization code, so no runtime value is inferred.

The complete Java scan therefore strengthens the earlier conclusion: no Java producer for the optional session keys or Java `session.meta` writer was recovered; the one known native count cross-reference remains the native parser, not a producer. It also narrows the date-pattern question: the named string is a general XMP date formatter dependency and its initialization is absent from the reconstructed source. It does not rule out an indirect native writer or runtime-generated data. The next evidence required is a completed stock-device session or a native output-path trace.
