# Checkpoint 222 — two-pair native rotation model

The bounded binary32 3×3 SVD prototype is now linked into the registration candidate path in [PhotosphereCleanroom](https://github.com/Persie0/PhotosphereCleanroom/tree/parity/native-two-pair-svd-model). This fixes the earlier basis-model mismatch: scoring consumes the original-order `V * Uᵀ` matrix before quaternion conversion.

[Detailed evidence and remaining limits](../../research/photosphere/checkpoint222/native-two-pair-svd-integration.md). Native sampling, full estimator execution, camera correction, seam provenance and original-device parity remain unverified. Validation is performed only in the public Playground repository.
