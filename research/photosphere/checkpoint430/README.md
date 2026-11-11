# Photo Sphere checkpoint430 — original four-image pair status at global-solver eligibility boundary

## Verified source evidence

[Public `Persie0/Playground` run #43051591742](https://github.com/Persie0/Playground/actions/runs/43051591742) passed a single grouped audit against the **unchanged original native execution receipt** produced by [checkpoint426 #43046378909](https://github.com/Persie0/Playground/actions/runs/43046378909). The original Google Camera 8.8.225 ARM64 ELF is pinned to SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` in the prior run. The new audit did **not** download or replay an executable: it independently decoded actual source-owned 128-byte pair records and 28-byte point observations from the prior numerical JSON.

The script `audit_original_fourth_finalizer_pair_inputs.py` verifies original native record ownership and byte-level consistency without synthesizing pair statuses or modifying captured words:

- Exact 128-byte pair-record length and original u32 status at `+0x40`.
- Signed little-endian image endpoint indices at `+0x44`.
- Original native point-vector header at `+0x50` and its `28 × count` length, capacity and address alignment.
- Exact original recorded 28-byte point rows, including two signed endpoints at each row's `+0x10`.
- The source-original reciprocal graph completion for accepted pairs `0↔3` and `2↔3`, and rejected estimator W0=0 for `1↔3`.

## Actual source-produced pair statuses

| Original fourth-image pair | Original native 28-byte observations | Original pair.status u32 at +0x40 | Original global-focal solver status predicate |
| --- | ---: | ---: | --- |
| `0↔3` | **11** | **0** | **Eligible** |
| `2↔3` | **19** | **0** | **Eligible** |
| `1↔3` | No accepted graph edge | No accepted pair record in this result | Excluded from this accepted-pair receipt |

Original solver status predicate was previously recovered through pinned original ARM64 `0x31701c–0x317034` and 34 source-executed synthetic status tests in [checkpoint348 #42332045230](https://github.com/Persie0/Playground/actions/runs/42332045230):

```python
eligible = status <= 10 and ((0x6a1 >> status) & 1) != 0
```

This original predicate accepts the finite statuses `{0, 5, 7, 9, 10}`, excluding `6`. Both **source-produced** accepted fourth-image pairs have status **0**, and therefore pass the predicate. The statuses are not guessed from RANSAC W0: they are independently read from the original **128-byte pair structs**, checked against the original source observer's recorded status words.

**Important distinction:** Earlier checkpoint345–347 synthetic AddImage constructor fixtures started at status 5, with status 6 sometimes written during the source graph pass; the original fourth-image successful matcher records examined *here* instead contain status 0 at native high-level return. Do not reinterpret the earlier synthetic status5 result as the universal state of genuine accepted source matcher output.

## Exact boundary and limitations

This checkpoint verifies source-owned **matcher output records** and the status filter that the independently verified original `BundleAdjusterGlobalFocalLength` uses. It does **not** prove that these same captured buffers were supplied to the original finalizer at `0x11e87c` or that `0x3172a4` graph preparation and `0x122fcc → 0x1287c0` global solver execute on them. In particular, the source numeric receipt was captured at high-level match return and graph adjacency checkpoints, not by executing the original session final/flush with the complete live image/camera/provider objects.

The original native `1↔3` RANSAC was rejected after 5000 trials; `0↔3` and `2↔3` were accepted with 550 trials each and their source native graph adjacency links verified. The imported original `rand()` draw sequence is **test-controlled**, not reproduced Android Bionic global RNG. Ceres, final rosette writeback, and device pixels remain unresolved.

### Reproduction

All source validation in public `Persie0/Playground` using its `photosphere-430-fourth-finalizer-pair-eligibility.yml` workflow; private `Persie0/decompile` checkout pinned to `88df50c2a4412a98cd81f084e912a17e078029f9` read-only with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Original native APK/ELF were downloaded and discarded in the previous 426 run; the current 430 job consumes only the previous public source-only numerical artifact and uploads derived record hashes/statuses without original ELF/JPEG data.

Next checkpoint: determine which original `0x120600` high-level instructions establish accepted pair status0, or execute a bounded original `0x11e87c` finalizer setup on the actual four-image estimator state. Do not fabricate camera callbacks, overwrite source-native status, or claim Ceres solution parity before original execution.
