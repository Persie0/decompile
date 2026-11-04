# Checkpoint 306 — LineAligner randomized candidate selection and RNG ordering

## Pinned source and concrete progress

Original Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint305 located an extra native `rand()` call at `0x31394c`.
The original ELF's unwind FDEs and direct calls show its exact
`LineAlignerImpl` lineage:

```text
LineAlignerImpl 0x303cf8
  → BL 0x304254 to 0x306d64
  → BL 0x306e98 to 0x3068d0
  → BL 0x306968 to 0x31367c
  → BL 0x31394c to imported libc rand() PLT 0x3fbf30
```

By contrast, robust line alignment's 550-trial RANSAC is:

```text
LineAlignerImpl 0x303cf8
  → BL 0x304f48 to 0x303900
  → BL 0x303954 to 0x306fcc
  → BL 0x3074e4 to 0x30f860
  → BL 0x30fd60 and 0x30fd6c to rand() PLT 0x3fbf30
```

The source call `0x304254` is earlier in the *same original method*
than `0x304f48`, but this is **not proof of actual capture order**.

## Conditional gates and actual operation

The earlier `LineAlignerImpl` path checks an eligibility bit at
`0x3041f0`, branches away if the instance flag at
`0x304204/0x30420c` is zero, and can skip on null arguments
at `0x306d7c/0x306d84` and `0x3068e8`.
The randomized-coordinate function `0x31367c` has its own
null/empty-data exits. The candidate-selection site only uses
`rand()` if the 8-byte candidate array has **at least two** entries
(`0x313914/0x313918`).

The original seven ARM64 instructions at `0x313950..0x313968`
immediately after the imported `rand()`:

1. Compute the **signed** quotient/remainder `rand() % count`
   using `sdiv/msub`; imported Bionic `rand` normally returns
   nonnegative `0..2^31-1`.
2. Multiply the selected index by **8 bytes** (`sbfiz`).
3. Load the chosen packed 64-bit coordinate record to `x29`,
   also saving it at `sp+0xe8`.
4. Copy the current **last active** 64-bit record into the
   chosen entry (swap-with-last without preserving the old order).

The original conditional tail at `0x3140b0..0x3140c0` can
decrease the active count by one before jumping back to the
selection loop. The intervening large coordinate-validation
routine contains additional termination criteria: this is not
a proof that every candidate is selected, nor how many `rand()`
draws happen during a real Photo Sphere capture.

## Exact native instruction execution and safe port boundary

`verify_original_line_rng.py` checks the ELF SHA, original
`.eh_frame` owners, full direct call chains, imported rand
callsites and exact opcode pins.

`native_original_line_candidate_pick.py` executes the **actual
unmodified original seven pick/replace instructions**, followed
by the **actual original five-instruction count guard/branch**,
on controlled 8-byte candidate records. The 12 test cases
cover non-power-of-two candidate counts, selecting first/middle/
last, and `rand=2^31-1`. It compares the selected 64-bit
coordinate word, memory after replacement, exact executed
machine PCs and reduced active count.

The paired PhotosphereCleanroom port isolates only this verified
`swap_remove` step with injected draw words, tests each actual
ARM64 result and does **not** switch the live RANSAC RNG or
enable a speculative randomized line-processing feature.

## Optional device observation

`device-line-rng-order.frida.js` observes the original
LineAligner path entries, candidate `rand` results, original
RANSAC draw sites and Ceres seed entry, with a 600-event limit,
without changing RNG state or collecting images/location.
It has only undergone `node --check`, **not** a real
device session. The hook overhead can affect timing. Other
process-wide libc RNG consumers remain outside this probe.

All workflow verification runs **only** in public
`Persie0/Playground`. Private research/app checkout uses
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
Never use private-repository GitHub Actions.

Full pixel, device capture order, camera calibration/correction,
Ceres reseeding, seam-selection and Bionic process-wide RNG
parity remain unproven.
