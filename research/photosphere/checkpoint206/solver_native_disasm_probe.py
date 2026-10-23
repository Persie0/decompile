#!/usr/bin/env python3
"""Verify selected Gamma LU call-chain and instruction-pattern facts.

This writes compact facts only; it does not persist original disassembly or
the shared library. The address facts are relative ELF virtual addresses.
"""
import hashlib
import json
from pathlib import Path

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs

HERE = Path(__file__).resolve().parent
ELF = HERE.parents[1] / 'native' / 'liblightcycle.so'
SHA = '878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'


def at(md, data, start, end):
    return list(md.disasm(data[start:end], start))


def main():
    data = ELF.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    ranges = ((0x3418d8, 0x34196c), (0x34309c, 0x3432a0),
              (0x34347c, 0x343598), (0x343598, 0x3438c4),
              (0x3438c4, 0x343b44))
    ins = {i.address: i for start, end in ranges for i in at(md, data, start, end)}
    # Direct call sites around the production GammaAdjuster system solve.
    expected_bl = {
        0x3418e4: 0x341dd4,
        0x341968: 0x342fec,
        0x34314c: 0x3432a0,
        0x343160: 0x34347c,
        0x3431f8: 0x3438c4,
        0x343288: 0x343b44,
        0x343548: 0x343598,
        0x343a08: 0x12f2c4,
        0x34389c: 0x18be90,
    }
    for site, target in expected_bl.items():
        assert ins[site].mnemonic == 'bl' and int(ins[site].op_str.lstrip('#'), 0) == target, hex(site)
    assert ins[0x34309c].mnemonic == 'b' and int(ins[0x34309c].op_str.lstrip('#'), 0) == 0x3430a0
    # Pivot-index reads and scalar swaps in the permutation application helper.
    perm = at(md, data, 0x3432a0, 0x343478)
    perm_mnemonics = [i.mnemonic for i in perm]
    assert 'ldrsw' in perm_mnemonics and perm_mnemonics.count('ldr') >= 2 and perm_mnemonics.count('str') >= 2
    # Factorization performs floating multiply/subtract update, then dispatches
    # to the native rank-one update helper; that helper contains fused FMA.
    lu = at(md, data, 0x343598, 0x3438c4)
    assert any(i.mnemonic == 'fsub' for i in lu)
    update = at(md, data, 0x18be90, 0x18c390)
    assert any(i.mnemonic in ('fmla', 'fmadd') for i in update)
    # The original triangular/permutation solve helpers perform double math and
    # pivot-indexed writes. Exact source-level names aren't present in this ELF.
    forward = at(md, data, 0x3438c4, 0x343b44)
    backward = at(md, data, 0x343b44, 0x343d20)
    assert any(i.mnemonic == 'fsub' for i in forward)
    assert any(i.mnemonic == 'fdiv' for i in at(md, data, 0x3430a0, 0x3432a0))
    assert any(i.mnemonic == 'ldrsw' for i in backward)
    result = {
        'elf_sha256': SHA,
        'address_basis': 'ELF virtual addresses, load bias 0',
        'caller_edges': {hex(k): hex(v) for k, v in expected_bl.items()},
        'proven_patterns': [
            'Gamma caller invokes 0x341dd4 then invokes 0x342fec.',
            '0x342fec tail-dispatches to 0x3430a0; wrapper path reaches 0x34347c.',
            '0x34347c invokes 0x343598, the matrix factorization kernel.',
            'Pivot-indexed row/vector permutation helpers exchange double elements.',
            'Factorization includes double multiply/subtract updates and calls an FMA-capable native update helper.',
            'Solve path includes double division/subtraction and permutation-indexed operations.',
        ],
        'not_proven': [
            'C++ source/library class identity (Eigen is an algorithm-shape inference, not a surviving symbol).',
            'Exact pivot comparison predicate, including whether max-absolute magnitude is selected.',
        ],
    }
    (HERE / 'solver-native-disasm-facts.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'verified_edges': len(expected_bl), 'verified': True}))


if __name__ == '__main__':
    main()
