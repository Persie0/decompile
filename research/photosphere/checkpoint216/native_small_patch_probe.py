#!/usr/bin/env python3
"""Explore the native worker domain below the checked host's 4x4 minimum.

Successful bounded emulation is not evidence that every original buffer access
is in its declared image view. These exploratory outputs are not app fixtures.
"""
from pathlib import Path
import json
from native_source_worker_probe import case, src, SHA

if __name__ == '__main__':
    results = []
    for name, roi in [
        ('two_columns', [14, 2, 25, 13]),
        ('three_columns', [0, 2, 2, 13]),
        ('two_rows', [2, 14, 13, 25]),
        ('three_rows', [2, 0, 13, 2]),
    ]:
        try:
            c = case(name, (16, 16), sources=[src(roi, size=(12, 12))])
            results.append(dict(name=name, roi=roi, completed=True, rgb_hash=c['rgb_hash'], callbacks=len(c['sources'][0]['callbacks']), samples=len(c['sources'][0]['samples'])))
        except Exception as e:
            results.append(dict(name=name, roi=roi, completed=False, error=str(e)[-3000:]))
    data = dict(elf_sha256=SHA, levels=4, contrast_levels=2, scope='Exploratory native source worker below host 4x4 patch domain. No allocation-boundary proof, pixel-equivalence port or live selector claim.', results=results)
    Path(__file__).with_name('native-small-patch-domain.json').write_text(json.dumps(data, indent=2)+'\n')
    print(json.dumps(data))
