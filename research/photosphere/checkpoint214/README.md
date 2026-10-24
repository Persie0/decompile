# Reproducing checkpoint 214

Use the pinned original library already retained in research/native and Python packages unicorn==2.1.4, capstone==5.0.9 and pyelftools==0.33. The width caller probe reuses checkpoint213/runtime.py and its checkpoint209/188 storage-only loader. Run native_width_probe.py and native_width_callers.py from this directory; both assert the original hash.

nominal_layout_probe.py is a separate NumPy host-policy experiment, not native execution. It reproduces a wide-FOV/start-pitch case where the nominal planner does not guarantee the entire 3.5-degree edge margin. Existing target IDs are deliberately preserved; actual-footprint repair suggestions address observed gaps instead of silently regenerating a different layout for saved sessions.

Product tests are in app source 04836bb71f02a901f193cab53323c661a40e5f8b, merged by PR20 at a8293331434263fc12ce80cb34a62ea6bfc28b54. Run cargo test --locked --all-targets with the pinned toolchain. Public Playground run 40048442582 retains both release JNI architectures, JVM/lint/APK/instrumentation and 29 Android tests; private logs/screenshots merge through app PR21. source-pin.json and android-validation.json retain exact provenance.

The two-degree repair detector excludes large regions and components without a stable spherical center; it is not a continuous coverage proof. The flattened user JPEG is represented only by measurements/hash, not republished photo bytes. Original source frames and a physical-device comparison remain needed to isolate the dark exposure boundary.
