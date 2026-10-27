# Google Camera Photo Sphere checkpoint 221 — point-row reducer

[The static contract](../../research/photosphere/checkpoint221/native-point-row-reducer.md) traces ARM64 reducer `0x1215b4`: ordered spatial buckets, SSD min-heaps with explicit tie mechanics, bucket exhaustion, the single-bucket path and the final heap. Its 20-byte matcher record and SSD differ from the 28-byte optimizer record and residual scalar. The source camera callback yields `cx, cy` for the traced LinearCamera implementation, while actual runtime camera state remains unknown.

The APK and ELF hashes and raw addresses are recorded in the contract. No original reducer execution fixture or device validation is claimed. The linked app source is a branch snapshot, with no merge status asserted.
