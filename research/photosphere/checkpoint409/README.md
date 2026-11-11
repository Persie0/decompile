# Photo Sphere checkpoint409 — original fourth image native matcher frontier

## Why a fourth image is necessary

Checkpoints407–408 established a three-image original Google Camera 8.8.225 ARM64 fixture with **three distinct synthetic pixel arrays** at x-offsets 0, 1, 2, real 0↔2 and 1↔2 adjacency updates, and an original bitset-nonzero branch at `0x11dd64` into `0x11e014`. This **does not** establish when original native AddImage clears the bit and reaches the real relative-pair constructor `BL 0x316e24` at `0x11de34`.

## New opt-in fourth original source input

Explicitly set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH409=1`. Earlier scripts/modes are unchanged without these two variables. The original 128×96 deterministic test images use distinct horizontal pixel offsets `[0,1,2,3]`; source SHA256 digests of all **four** are compared for uniqueness.

The **same original emulator** executes source AddImage for the first three frames (original highlevel match, two native 550-trial robust estimators and refits, 0↔2 and 1↔2 C++ reciprocal graph entries, and natural third AddImage return), before allocating a fourth source-owned image descriptor and calling original ARM64 `AddImage` at `0x11d570`.

The fourth observer is explicitly independent of the first three native source receipts; it verifies the pre-fourth original estimator feature-owner vector has exactly three source-created pointers, two source-managed rosette providers each have count three, and native index `w21=3` selects a prior candidate `w25 ∈ [0,2]`. It allows original feature extraction, original `0x120600` highlevel matcher and original `0x1263f0` descriptor matcher to execute untouched. At `0x1206e4` it captures the original 20-byte descriptor-owned match records; at native seven-match branch `0x12070c` (insufficient) or `0x1208a0` (qualified) it records whether the native source would enter robust alignment.

**Deliberate bounded stop:** for the *first qualified fourth candidate*, stop at original `0x1208a0`, **before fourth RANSAC, point-row creation or adjacency writes**. A below-threshold candidate is allowed to return naturally and the next original candidate can be inspected. If a constructor unexpectedly appears, stop at the true original `0x11de34` callsite without executing it. Never patch the native graph, bitset, candidate selection, source feature bytes or ARM64 instructions. A missing original source threshold is a failure, not an invented four-image result.

## Validation

Public Playground runner only, reading private `Persie0/decompile` through `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Check pinned original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, capture source-only fourth descriptor and branch receipt, delete proprietary binary before artifact archival. No private GitHub Actions.

This experiment does not claim a fourth successful graph edge, naturally cleared bitset, constructor execution, Ceres, Android Bionic RNG, exposure/brightness matching, calibration, seam or panorama pixel parity.

**Verified original source:** [Public Playground #42928687895](https://github.com/Persie0/Playground/actions/runs/42928687895) passed exact pinned original APK/ELF checks, replayed the existing three distinct image graph, and executed the original FOURTH image source AddImage at native index 3. At first native matcher candidate index **0**, original `0x1263f0` produced **11 source-owned 20-byte descriptor match records** and the original highlevel matcher took the **≥7 threshold** at `0x1208a0`. The fourth original wrapper returned; prior owner count remained 3 before the fourth frame; original provider counts were [3,3]. The probe stopped **before fourth RANSAC**; no fourth source point record, graph edge, relative-pose constructor, or Ceres ran. All original proprietary binaries were removed before artifact archival. The grouped Rust source differential was **verified** in [public Playground #42929538455](https://github.com/Persie0/Playground/actions/runs/42929538455), passing all **12 Rust all-targets suites**. Neither test used a private repository's GitHub Actions.
