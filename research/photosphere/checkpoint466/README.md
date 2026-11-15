# Photosphere checkpoint466 — fourth Ceres red-black map insertion and native return

## Verified predecessor

[Checkpoint465](../checkpoint465/README.md) [public Playground run #43768303339](https://github.com/Persie0/Playground/actions/runs/43768303339) passed the full original GCam 8.8.225 ARM64 four-input native chain through the source-original *fourth* dimension-one Ceres owner at `0x133ddc`. The original Ceres three-node map contains first black root with two red children. The source fourth 80-byte object is initialized but has not been registered. The original native vector owns three pointers with capacity four, and the original result array holds only the first three owners.

Source APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`; ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Opt-in checkpoint466 — candidate, not yet native verified

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES466=1` on the original four-image fixture. This flag automatically selects all prerequisite checkpoints through 465. Prior opt-in modes are unchanged when 466 is absent.

The probe starts at actual original ARM64 **`0x133ddc`**, enters the source red-black tree registration and the original source rebalance function **`0x110170`**, appends the newly registered fourth owner pointer, executes the original native return and stops at original caller **`0x134858` before the caller writes the fourth result pointer**. It does not inject nodes, patch instructions, set native register arguments or synthesize PImpl bytes.

The source key order is `fourth < third < first < second`. The test predicts a **red-parent/red-uncle recolor**: the new fourth red node is a left child of the previous third red node; original source should turn both prior children black, retain first black root, and update the PImpl leftmost and count fields. It also predicts a **no-reallocation append** to the already-native 32-byte owner-vector backing allocation (three entries used, fourth slot free). These are initial *source-backed hypotheses*, not verified facts; if the original helper executes a different branch, recolor, rotation or allocator path, the probe must fail closed and be corrected from the original trace.

## Strict post-return invariants

- Original source ARM64 opcode pins and bounded source insertion/rebalance/return PC windows; no imported memmove/free, no second malloc after the expected 48-byte native map-node allocation.
- Original PImpl tree **count=4**, original root and right child keys/owners stable, 48-byte new node source initialized with fourth input pointer and fourth original 80-byte owner; parent/child pointers and colors genuinely source-written.
- Original auxiliary owner vector begin and capacity stable at four slots, original end pointer advances exactly one element; source owner pointer ordering `[first,second,third,fourth]` with no host-generated data.
- All original Ceres owner 80-byte objects, source input four parameter pointers, original 28-byte observation, native cost/loss, original source camera, provider-owned children, matcher pair statuses and pair buffer unchanged.
- Original *result array* still `[first,second,third,0]` because the caller `0x134858` instruction has **not** executed.

## Merge and security gate

Run validation only through **public** `Persie0/Playground` GitHub Actions with read-only exact-SHA private checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Check original APK and ELF SHA256, all original earlier 454–465 native receipts, and the new checkpoint466 source-native receipt. Delete the original APK and ELF before uploading **source-only** diagnostics. Do not merge until the original native 466 path passes.

This work does **not** establish fourth parameter result-array completion, residual block registration, Ceres nonlinear optimizer behavior, exposure equalization, natural Android capture or device panorama pixel parity. Imported `malloc` remains the declared host VM allocator, not Android Bionic. No PhotosphereRust code change is justified by this bookkeeping checkpoint.
