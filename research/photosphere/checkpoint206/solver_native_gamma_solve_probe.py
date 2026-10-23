#!/usr/bin/env python3
"""Run native decomposition/evaluation for exact measured gamma systems."""
import hashlib
import json
import struct
from pathlib import Path
import solver_native_gamma_initialization_probe as native

HERE = Path(__file__).resolve().parent


def value(bits):
    return struct.unpack('>d', bytes.fromhex(bits))[0]


def main():
    assert hashlib.sha256(native.ELF_PATH.read_bytes()).hexdigest() == native.SHA
    fixture = json.loads((HERE/'solver-native-gamma-system.json').read_text())
    rows = []
    for case in fixture['cases']:
        n = case['n']
        matrix = [0.0] * (n*n)
        for row, column, bits in case['matrix_nonzero']:
            matrix[column*n+row] = value(bits)
        rhs = [value(bits) for bits in case['rhs_bits']]
        rows.append({'name': case['name'], **native.run(n, matrix, rhs)})
    result = {'elf_sha256': native.SHA, 'start': '0x3418d8', 'end': '0x34196c',
              'scope': 'original decomposition and solve before exponent clamp; allocator and standard memory primitives only are stubbed',
              'cases': rows}
    (HERE/'solver-native-gamma-solve.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'cases': len(rows), 'completed': True}))


if __name__ == '__main__':
    main()
