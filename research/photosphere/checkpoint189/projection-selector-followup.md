# Active projection-selector boundary

The [follow-up probe](projection-selector-followup.py) verifies FinishCapture's first selector getter receiver is loaded from global `0x4170d0`, also addressed through relocation-backed GOT slot `0x412030`. It then dispatches virtual `+0x98`, followed by virtual `+0x70` on the returned object. The upstream producer/type of that global receiver remains unresolved.

An offset coincidence does not close the receiver join. The known SessionImpl address point `0x3fdb10` has a valid `+0x70` getter at `0x11be20`, but reading relocation `+0x98` there lands on non-executable data `0x4118b8`; it is not evidence of a SessionImpl method at that slot. Adjacent vtable/RTTI data must not be extended into invented methods.

A bounded direct-page cross-reference scan found JNI-side uses, while the GOT indirection still needs producer tracing. That scan does not establish that no producer exists. The [compact result](projection-selector-followup.json) records the pinned ELF digest, selected getter instructions and rejected candidate. It preserves the unresolved active-selector limit in the earlier output-camera report rather than declaring ordinary Photo Sphere's output subtype from a factory jump table alone.

No application code or production camera-FOV change follows from this negative result.
