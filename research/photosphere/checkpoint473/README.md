# Photosphere checkpoint473 — original ARM64 first residual-vector 8-byte allocation

## Verified predecessor

[Checkpoint472](../checkpoint472/README.md), [public Playground run #43886954919](https://github.com/Persie0/Playground/actions/runs/43886954919), **passed** the complete original GCam 8.8.225 source-native Ceres chain through the original caller after the first residual-owner constructor. The actual caller took its **residual-vector no-capacity path** and stopped before its source-original **`0x134994 BL #0x3f19f4`**, requesting **8 bytes** in `X0`. The first residual was constructed and contained a copied four-parameter pointer array, but **not yet appended** to the Ceres Problem residual vector.

Original APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Opt-in source native checkpoint473 (candidate)

Run with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES473=1`. The flag implies and validates every earlier original source-native predecessor through checkpoint472. Other opt-in modes remain unchanged.

`live_first_residual_vector_allocation.py` resumes the **exact same native VM** at original `0x134994 BL #0x3f19f4`; it pins the source ELF opcode and validates `X0=8` at the true ARM64 callsite, then observes the declared **host-substituted** native malloc import and source return at `0x134998`. It records the aligned allocation pointer and its 8-byte payload. It continues only original ARM64 caller instructions in the bounded `0x134998..0x134d00` window, stopping before a new BL/BLR/RET/BR or before a direct unconditional branch to a target outside the verified window. Unexpected PCs and source changes fail closed.

The probe snapshots the 192-byte Ceres Problem PImpl, four original 48-byte red-black tree nodes, four original 80-byte parameter owners, original source four-entry parameter-vector header and storage, both original four-parameter pointer arrays, source 32-byte residual owner containing original cost/Huber-loss/parameter-array pointer plus original `W4=0` metadata, 28-byte observation, and original point/cost/loss inputs. Only the residual-vector portion of the source auxiliary owner header at offsets `+0x18..+0x2f` is eligible for mutation by source-native vector growth; actual byte offsets and original before/after begin/end/capacity pointers are captured and asserted without Python repairs. The other state must remain byte-for-byte unchanged.

**Append detection is conditional on the actual native result**, not on the fact that malloc ran. The probe reports `original_residual_source_first_owner_append_observed=true` *only if* original native writes make the residual-vector begin equal the new allocation, end equal begin plus 8, capacity at least end, and the newly allocated memory actually contains the first constructed residual-owner pointer. An empty or not-yet-committed vector is reported as unregistered rather than simulated.

## Validation and limits

Validate only through **public `Persie0/Playground` GitHub Actions**; checkout exact private decompile source SHA read-only via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK/ELF hashes, predecessors 454–472, native 473 trace and owner-vector postconditions, original matcher/camera/point invariants, binary cleanup on success or failure and source-only diagnostic upload.

Original imported `malloc` remains a VM **host substitute**, not Android Bionic parity. This checkpoint alone does not establish all source Ceres residuals registered, residual cost/Jacobian evaluation, nonlinear optimization, exposure harmonization or panorama pixel parity. Do not change PhotosphereRust based only on unobserved internal Ceres effects.
