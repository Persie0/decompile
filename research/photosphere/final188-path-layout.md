# Final checkpoint188 path-layout correction

The new reports were first saved under top-level `photosphere/` because the workspace-to-repository mapping dropped the leading `research/`. That did preserve all bytes, but the canonical Markdown checkpoints correctly linked to the repository's existing `research/photosphere/` layout. The mismatch was caught before completion.

Commit8a088cf2893db70212856a3cbe9bbe1fbc5d06a6 moves all101 newly created checkpoint/audit files to `research/photosphere/` and removes the accidental top-level folder. Destination subtrees and audit files were read back:101 Git blob hashes match their independently byte-verified original blobs, zero mismatches. Six canonical docs remain under `docs/photosphere/`. Original immutable104-file byte verification atfc3f9ea1 and the8 app-doc checks at47ff8006 remain valid historical evidence.

A separate link-only correction points the reducer fixture at its immutable PhotosphereCleanroom source830a8efc, replacing an invalid workspace-relativeengine186 link. New checkpoint relative-link resolution was checked; the remaining references target existing older canonical docs/checkpoint183 reports. This correction changes no numeric data, probe logic, app code or release asset. The original/incorrect layouts remain only in earlier Git history, preserving the record.

The canonical final audit is now `research/photosphere/final188-readback.md` with the path mapping in the accompanying JSON. Verified0.8.0 and its release/evidence pins remain unchanged. Both private PRs remain open and unmerged.
