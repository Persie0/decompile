# Photosphere checkpoint466 — fourth Ceres red-black map insertion and native return

## Verified predecessor

[Checkpoint465](../checkpoint465/README.md) [public Playground run #43768303339](https://github.com/Persie0/Playground/actions/runs/43768303339) passed the full original GCam 8.8.225 ARM64 four-input native chain through the source-original *fourth* dimension-one Ceres owner at `0x133ddc`. The original Ceres three-node map contains first black root with two red children. The source fourth 80-byte object is initialized but has not been registered. The original native vector owns three pointers with capacity four, and the original result array holds only the first three owners.

Source APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`; ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Opt-in checkpoint466 — source-original native verified

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES466=1` on the original four-image fixture. This flag automatically selects all prerequisite checkpoints through 465. Prior opt-in modes are unchanged when 466 is absent.

The probe starts at actual original ARM64 **`0x133ddc`**, enters the source red-black tree registration and the original source rebalance function **`0x110170`**, appends the newly registered fourth owner pointer, executes the original native return and stops at original caller **`0x134858` before the caller writes the fourth result pointer**. It does not inject nodes, patch instructions, set native register arguments or synthesize PImpl bytes.

The source key order is `fourth < third < first < second`. The test predicts a **red-parent/red-uncle recolor**: the new fourth red node is a left child of the previous third red node; original source should turn both prior children black, retain first black root, and update the PImpl leftmost and count fields. It also predicts a **no-reallocation append** to the already-native 32-byte owner-vector backing allocation (three entries used, fourth slot free). These hypotheses were confirmed by the original source-native public execution below. The probe still fails closed if the original helper executes a different branch, rotation or allocator path.

## Strict post-return invariants

- Original source ARM64 opcode pins and bounded source insertion/rebalance/return PC windows; no imported memmove/free, no second malloc after the expected 48-byte native map-node allocation.
- Original PImpl tree **count=4**, original root and right child keys/owners stable, 48-byte new node source initialized with fourth input pointer and fourth original 80-byte owner; parent/child pointers and colors genuinely source-written.
- Original auxiliary owner vector begin and capacity stable at four slots, original end pointer advances exactly one element; source owner pointer ordering `[first,second,third,fourth]` with no host-generated data.
- All original Ceres owner 80-byte objects, source input four parameter pointers, original 28-byte observation, native cost/loss, original source camera, provider-owned children, matcher pair statuses and pair buffer unchanged.
- Original *result array* still `[first,second,third,0]` because the caller `0x134858` instruction has **not** executed.

## Merge and security gate

Run validation only through **public** `Persie0/Playground` GitHub Actions with read-only exact-SHA private checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Check original APK and ELF SHA256, all original earlier 454–465 native receipts, and the new checkpoint466 source-native receipt. Delete the original APK and ELF before uploading **source-only** diagnostics. The original native 466 path passed through public Playground, including all predecessor receipts; its verified evidence is documented below.

This work does **not** establish fourth parameter result-array completion, residual block registration, Ceres nonlinear optimizer behavior, exposure equalization, natural Android capture or device panorama pixel parity. Imported `malloc` remains the declared host VM allocator, not Android Bionic. No PhotosphereRust code change is justified by this bookkeeping checkpoint.

## Original source-native verification — 15 November 2026

The first [public Playground run #43770136224](https://github.com/Persie0/Playground/actions/runs/43770136224) passed original APK/ELF SHA256 integrity, Python compilation, and the full *checkpoint466 original ARM64 native probe* including the new four-node tree, red-uncle recolor, source vector append and original caller return checks. Its public **workflow validation** subsequently failed because the newly introduced Python result variable `q` shadowed the existing `q` for the checkpoint461 predecessor; the last assertion expected checkpoint461 but saw checkpoint466. This was not a source-original native failure and did not justify modifying the original solver or Ceres code.

The corrected [public Playground run #43770926241](https://github.com/Persie0/Playground/actions/runs/43770926241) **PASSED** every stage, including original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, original ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, original source-native 454–465 predecessor receipts, new 466 fourth Ceres native tree insertion, and original matcher pair/camera invariants. It read private source pinned to SHA `5f05d59fb0b10780da601e6447b87acd29aabd5e` **read-only** under public `Persie0/Playground` Actions with the prescribed token fallback. Original APK and ELF were deleted successfully before uploading source-only diagnostics.

The new fourth parameter registration executed **81 original ARM64 instruction entry points** from `0x133ddc` to caller return stop `0x134858`. Exactly **25 source ARM64 PC entries** were in original `0x110170` red-black balancing. On this fixture, the new 48-byte fourth node was source-allocated as the red left child of the previous third red node, the original helper recolored **both previous red children black**, and the first black root remained unchanged. The native PImpl's leftmost pointer advanced to the fourth node, its root remained the original first node, and the map count advanced from **3 to 4**. No tree rotation was required for this source key order.

The new fourth map-node fixture address was `0x7829dfb0`, with SHA256 `61dee1df04dd1b249ed177bf71016c4cd168619b7b17f8b7ac752f1080305ba6`. The source-native auxiliary vector reused its existing **32-byte four-owner capacity**: it appended fourth original 80-byte owner as its fourth entry, increased only the vector end pointer by 8 bytes, and performed **no owner-vector reallocation**, imported vector memmove, or imported vector free. Four used pointer slots SHA256: `bbd7d48804a89d127b66f80a496bc10773d1880bf4df6980669a9b1489d64b6c`. These are fixture-specific addresses and content digests, not stable Android ABI constants.

All four original 80-byte Ceres owners, source original four parameter-pointer words, source first 28-byte observation, native cost/loss, original provider-owned camera and all prior matcher/graph state passed unchanged checks. The strict stop is **before** source caller `0x134858` stores the fourth owner into its temporary result array, which still contains only its first three owner pointers. Subsequent source caller completion, first actual residual block registration, numerical optimization, exposure harmonization and panorama output are not claimed. The original imported `malloc` is still a declared host VM allocator, not Bionic. No PhotosphereRust port was performed.
