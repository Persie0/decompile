# Checkpoint218 plan

Close the no-correction LinearCamera clone reconstruction contract left by checkpoint217's initializer-handoff-only experiment. Retain the original constructor, initializer, resize and pixel methods; supply only the imported tanf and storage services. Record full camera words and projected/unprojected pixels across fresh, cloned, resized and deliberately modified intrinsic states.

Port the confirmed stored-FOV reconstruction into an explicit private state type; keep ordinary Rust value copying distinct. Fix existing width-only identity resize behavior if the native oracle confirms it. Do not select a new live camera/session model without the corresponding caller provenance. Group tests and Android validation at the end, save all findings/corrections and update all three research indexes, then publish and merge under the existing authorization.

The workspace was restored from pinned app main 024a74f8 and research main 3fff1d8. Hydration checks caught truncated files before editing; after recovery all 145 product blobs match main. Work is sequential. Actions use public Playground and the specified private-repository token fallback only.
