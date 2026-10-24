# Integration review

The independent read-only reviewer found no additional defect after continuous callback restoration was added. Camera.open is called on Activity/lifecycle/surface main-thread paths, so Camera1 uses the main Looper in this app. Reservation/busy sequencing and actual-shutter checks are retained. The regression covers callback delivery after two JPEGs and reopen; it does not directly prove stale-callback rejection or native image-based tracking.

The root review identified and corrected the initial one-shot callback replacement problem before freezing source d5851225e80ca5838e37887f1bf40d1c10900edc. Standard preview callbacks allocate delivered frame byte arrays; no performance improvement claim is made pending device measurement.
