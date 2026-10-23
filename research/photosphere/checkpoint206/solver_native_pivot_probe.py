#!/usr/bin/env python3
"""Exercise original solver with a matrix requiring a row pivot.

The case is an algebra diagnostic, not a stock GammaAdjuster matrix. It starts
at the original solve caller, stubbing only allocation/free/memory routines as
in solver_native_gamma_initialization_probe.py.
"""
import hashlib
import json
from pathlib import Path
import solver_native_gamma_initialization_probe as native


def main():
    assert hashlib.sha256(native.ELF_PATH.read_bytes()).hexdigest() == native.SHA
    # Column-major storage for [[0, 1], [1, 1]] and rhs [1, 2]. A no-pivot
    # elimination encounters a zero first diagonal; partial row pivoting gives
    # the exact answer [1, 1].
    result = native.run(2, [0.0, 1.0, 1.0, 1.0], [1.0, 2.0])
    assert list(result['solution']) == [1.0, 1.0]
    out = {
        'elf_sha256': native.SHA,
        'caller_start': '0x3418d8',
        'caller_end': '0x34196c',
        'scope': 'synthetic algebra-only row-pivot diagnostic; not a native GammaAdjuster input',
        'matrix_row_major': [[0.0, 1.0], [1.0, 1.0]],
        'rhs': [1.0, 2.0],
        **result,
    }
    path = Path(__file__).with_name('solver-native-pivot-diagnostic.json')
    path.write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({'solution': result['solution'], 'verified': True}))


if __name__ == '__main__':
    main()
