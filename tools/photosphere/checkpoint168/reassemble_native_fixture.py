#!/usr/bin/env python3
"""Reassemble the privately stored audited fixture with per-part/full hashes."""
import base64, hashlib, json, pathlib, sys

manifest_path = pathlib.Path(sys.argv[1])
destination = pathlib.Path(sys.argv[2])
manifest = json.loads(manifest_path.read_text())
payload = bytearray()
for part in manifest["parts"]:
    path = manifest_path.parent / pathlib.Path(part["path"]).name
    data = base64.b64decode(path.read_text(), validate=False)
    assert len(data) == part["size"], path
    assert hashlib.sha256(data).hexdigest() == part["sha256"], path
    payload.extend(data)
assert len(payload) == manifest["size"]
assert hashlib.sha256(payload).hexdigest() == manifest["sha256"]
destination.parent.mkdir(parents=True, exist_ok=True)
destination.write_bytes(payload)
print(f"Verified {len(payload)} bytes; sha256={manifest['sha256']}")
