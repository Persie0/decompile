# Checkpoint181 continuation probes

All original native execution is pinned to research/native/liblightcycle.so,4,286,776 bytes, SHA-256878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1. Restore the private fixture as described in checkpoint180 README. Run from the decompile repository root with Capstone5.0.7,pyelftools0.33,Unicorn2.1.4 and NumPy installed. Scripts verify the ELF; no original binaries are duplicated in this checkpoint.

- fov_abi_trace.py:reset float ABI/BSS and owner-singleton boundaries. s8 is callee-saved, not a conventional float argument; no unused-value conclusion follows.
- projection_owner_trace.py:reset versus active FinishCapture projection ownership; remains conditional.
- research/photosphere/checkpoint181/jpeg_camera_identity_probe.py:actual ctor-stored vptr and corrected camera slots/resize/calibration context; JPEG receiver remains untyped.
- chroma_resize_oracle.py:full11fc18 identity/upscale call,51 cases; scalar float model can differ1 byte, original outputs are authoritative. Actual source chroma downsizes through39e91c with a single channel/gamma LUTs; that algorithm is not replaced by this model.
- flow_sampler_boundary.py:expected negative accessor-descriptor boundary. Exit0 records the anticipated stop; it is not a successful numerical optimizer fixture.
- color_section_zero_gate.py:9x2 padded mask-stage zero propagation, explicitly not the forward color builder.
- color_pyramid_residual_kernel.py:146 original scalar base-residual cases, including12 selected to discriminate corrected0x8000 versus rejected0x4000 rounding, plus128 seeded signed cases. Starts inside325e50; whole3297ec builder and higher-level residuals are unexecuted.

See manifest.json, research/photosphere/checkpoint181/probe-verification.json and *-root-verified.txt for exact source hashes, commands and outputs. Initial working paths are retained in verification JSON; published tools use tools/photosphere/checkpoint181. Reports preserve corrected draft attributions and avoid promoting a mask/upsample/inner-loop test to full color-pipeline proof.
