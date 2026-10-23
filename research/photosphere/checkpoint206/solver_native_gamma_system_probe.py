#!/usr/bin/env python3
"""Run the pinned native GammaAdjuster equation assembly and isolate anchors.

Inputs enter after thumbnail sampling/logarithms; the native equation loop,
connectivity bits and isolated-camera writes execute unchanged. Only logging
calls are stubbed. No original binary is included in the output fixture.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parents[3]
ELF_PATH = ROOT / 'research/native/liblightcycle.so'
ELF_SHA = '878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
START, END = 0x3416ac, 0x3418d8
STACK, DATA = 0x71000000, 0x72000000
COUNTS, LOGS, MATRIX, RHS, MASK = (DATA + x for x in (0, 0x10000, 0x20000, 0x30000, 0x40000))
LOG_CALLS = {0x3b69a4, 0x3b6e30, 0x3b6dfc, 0x3b6b58}


def bits(value):
    return struct.pack('>d', value).hex()


def run_case(name, n, pairs):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    with ELF_PATH.open('rb') as f:
        elf = ELFFile(f)
        segments = [s for s in elf.iter_segments() if s['p_type'] == 'PT_LOAD']
        lo = min(s['p_vaddr'] for s in segments) & ~0xfff
        hi = (max(s['p_vaddr'] + s['p_memsz'] for s in segments) + 0xfff) & ~0xfff
        uc.mem_map(lo, hi - lo)
        for segment in segments:
            uc.mem_write(segment['p_vaddr'], segment.data())
    uc.mem_map(STACK, 0x10000)
    uc.mem_map(DATA, 0x50000)
    counts = [0] * (n * n)
    logs = [0.0] * (n * n)
    for i, j, count, li, lj in pairs:
        counts[j * n + i] = counts[i * n + j] = count
        logs[j * n + i], logs[i * n + j] = li, lj
    uc.mem_write(COUNTS, struct.pack('<' + 'i' * len(counts), *counts))
    uc.mem_write(LOGS, struct.pack('<' + 'd' * len(logs), *logs))
    sp = STACK + 0xf000
    uc.reg_write(UC_ARM64_REG_SP, sp)
    for register, value in ((UC_ARM64_REG_X20, n), (UC_ARM64_REG_X21, COUNTS),
                            (UC_ARM64_REG_X22, 5), (UC_ARM64_REG_X24, LOGS),
                            (UC_ARM64_REG_X25, MASK), (UC_ARM64_REG_X28, n)):
        uc.reg_write(register, value)
    uc.mem_write(sp + 8, struct.pack('<d', 1.0))
    for offset, value in ((0x140, MASK), (0x148, n), (0x158, MATRIX),
                          (0x160, n), (0x168, n), (0x170, RHS), (0x178, n)):
        uc.mem_write(sp + offset, struct.pack('<Q', value))
    calls, bad = [], []

    def hook(emu, address, size, user):
        if address in LOG_CALLS:
            calls.append(hex(address))
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))
        elif address == 0x12148c:  # temporary string used only by logging
            emu.mem_write(emu.reg_read(UC_ARM64_REG_X8), bytes(24))
            calls.append(hex(address))
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))

    def invalid(emu, access, address, size, value, user):
        bad.append({'address': hex(address), 'pc': hex(emu.reg_read(UC_ARM64_REG_PC))})
        return False

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.hook_add(UC_HOOK_MEM_INVALID, invalid)
    uc.emu_start(START, END, count=1_000_000)
    assert uc.reg_read(UC_ARM64_REG_PC) == END
    assert not bad
    matrix = struct.unpack('<' + 'd' * (n * n), uc.mem_read(MATRIX, n * n * 8))
    rhs = struct.unpack('<' + 'd' * n, uc.mem_read(RHS, n * 8))
    expected = [0.0] * (n * n)
    expected_rhs = [0.0] * n
    # Independent ordered traversal, following the instruction rounding order.
    for i in range(n):
        for j in range(n):
            count = counts[j * n + i]
            if i == j or count <= 5:
                continue
            own, other = logs[j * n + i], logs[i * n + j]
            coupling = 2.0 * count
            expected[i * n + i] += count + coupling * (own * own)
            expected[j * n + i] = (other * own) * -coupling
            expected_rhs[i] += count
    for i in range(n):
        if expected_rhs[i] == 0.0:
            expected[i * n + i] = expected_rhs[i] = 1.0
    assert [bits(v) for v in matrix] == [bits(v) for v in expected], name
    assert [bits(v) for v in rhs] == [bits(v) for v in expected_rhs], name
    return {'name': name, 'n': n,
            'pairs': [[i, j, count, bits(li), bits(lj)] for i, j, count, li, lj in pairs],
            'matrix_nonzero': [[k % n, k // n, bits(v)] for k, v in enumerate(matrix) if bits(v) != '0000000000000000'],
            'rhs_bits': [bits(v) for v in rhs],
            'end_pc': hex(uc.reg_read(UC_ARM64_REG_PC)), 'logging_calls_stubbed': len(calls)}


def main():
    assert hashlib.sha256(ELF_PATH.read_bytes()).hexdigest() == ELF_SHA
    l = lambda value: math.log(value / 255.0)
    specs = [
        ('one_isolate', 1, []),
        ('all_isolates', 3, []),
        ('one_pair', 2, [[0, 1, 6, l(80), l(130)]]),
        ('white_pair_signed_zero', 2, [[0, 1, 6, l(255), l(255)]]),
        ('pair_and_isolate', 3, [[0, 1, 12, l(65), l(179)]]),
        ('connected_chain', 4, [[0, 1, 17, l(37), l(91)], [1, 2, 9, l(74), l(210)], [2, 3, 32, l(195), l(110)]]),
        ('complete_graph', 4, [[0, 1, 7, l(21), l(80)], [0, 2, 8, l(67), l(137)],
                               [0, 3, 9, l(109), l(251)], [1, 2, 10, l(43), l(192)],
                               [1, 3, 11, l(148), l(223)], [2, 3, 12, l(178), l(92)]]),
        ('separate_components', 4, [[0, 1, 7, l(19), l(128)], [2, 3, 14, l(209), l(100)]]),
        ('count_at_threshold', 2, [[0, 1, 5, l(80), l(130)]]),
        ('cross_bitset_word', 65, [[63, 64, 6, l(118), l(203)]]),
    ]
    # Deterministic gamma-normal-equation corpora with varied
    # graph density, luminance scale, pair weight and camera count. Keep these
    # pairwise inputs explicit in the emitted fixture for full reproduction.
    rng = random.Random(206205)
    for n in (2, 3, 4, 5, 7, 10):
        for flavor in ('chain', 'sparse', 'dense', 'skew', 'low_signal'):
            pairs = []
            for i in range(n - 1):
                if flavor != 'sparse' or i == 0 or rng.random() < 0.55:
                    a, b = (2, 255) if flavor == 'skew' else (5, 245)
                    if flavor == 'low_signal':
                        a, b = (3, 20)
                    pairs.append((i, i + 1, rng.randint(6, 800),
                                  l(rng.randint(a, b)), l(rng.randint(a, b))))
            if flavor in ('dense', 'skew', 'low_signal'):
                p = 0.8 if flavor == 'dense' else 0.45
                for i in range(n):
                    for j in range(i + 2, n):
                        if rng.random() < p:
                            a, b = (2, 255) if flavor == 'skew' else (5, 245)
                            if flavor == 'low_signal':
                                a, b = (3, 20)
                            pairs.append((i, j, rng.randint(6, 800),
                                          l(rng.randint(a, b)), l(rng.randint(a, b))))
            specs.append((f'random_{flavor}_n{n}', n, pairs))
    output = {'elf_sha256': ELF_SHA, 'entry': hex(START), 'end': hex(END),
              'scope': 'native normal equations and isolate anchors after logged pair inputs; solver excluded',
              'cases': [run_case(*case) for case in specs]}
    path = Path(__file__).with_name('solver-native-gamma-system.json')
    path.write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps({'cases': len(output['cases']), 'verified': True, 'output': str(path)}))


if __name__ == '__main__':
    main()
