# Checkpoint217 author review

Reviewed the numerical changes, source-worker/driver ownership, bounds and the complete product diff. Work was sequential; no independent reviewer or subagent was used.

The length-two reducer branch copies its first/second sample, as the actual byte and signed native branches do. Other lengths retain the prior five-tap operation order. Owner recurrence and collapse validation now admit two-sample planes; three-pixel RGB construction reaches the existing chroma converter without an upscale. Two-pixel warped RGB is discarded before conversion exactly at the native worker boundary. Single-sample owner/reducer axes and odd origins remain rejected.

The explicit 32-slot host cap runs before allocation so persistent two-sample axes do not remove the resource bound. Former invalid-input checks were retargeted to genuinely unsupported one-sample axes and over-budget depth; they were not deleted. Original overflow errors remain ordered before the host depth limit.

The driver uses the existing tested plan, borrows ordinary mask crops and only copies masks when overlap columns must be cleared. Copy allocation is checked, source buffers are immutable, and canvas/occupancy consumption prevents partial results escaping on error. The five-million-pixel checks can reject overlap-expanded strips and larger native regions; the docs explicitly limit the new composed oracle to unsplit cases. This is not a production large-canvas integration claim.

Six whole narrow workers, ten byte/signed reducer cases and eleven actual full-driver cases pass their new numeric assertions. The driver corpus has 36 worker dispatches and 360 captured plane snapshots; app composition checks compare the 120 snapshots after twelve source submissions, plus 60 narrow-worker snapshots. All 13,056 new final RGB bytes match. The full grouped suite passes 362 checks / 17 targets; a final library recheck after formatting passes 326 without recounting them as new distinct tests. Android is pinned to the same frozen product files and is recorded after completion. No important defect was found within the declared bounded domain; camera/seam/memory/device gaps remain.
