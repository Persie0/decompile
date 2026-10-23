#!/usr/bin/env python3
"""Check original GammaAdjuster matrix/RHS construction before pair assembly."""
from __future__ import annotations
import hashlib
import json
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parents[3]
ELF_PATH = ROOT / 'research/native/liblightcycle.so'
SHA = '878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
STACK, DATA, ARENA = 0x71000000, 0x72000000, 0x73000000
START, END = 0x3415f8, 0x341624


def run(n, matrix_values=None, rhs_values=None):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    with ELF_PATH.open('rb') as f:
        elf = ELFFile(f)
        segments = [s for s in elf.iter_segments() if s['p_type'] == 'PT_LOAD']
        lo = min(s['p_vaddr'] for s in segments) & ~0xfff
        hi = (max(s['p_vaddr'] + s['p_memsz'] for s in segments) + 0xfff) & ~0xfff
        uc.mem_map(lo, hi-lo)
        for s in segments:
            uc.mem_write(s['p_vaddr'], s.data())
    uc.mem_map(STACK, 0x10000)
    uc.mem_map(DATA, 0x20000)
    uc.mem_map(ARENA, 0x100000)
    uc.mem_write(ARENA, b'\xa5' * 0x100000)
    sp = STACK + 0xf000
    uc.reg_write(UC_ARM64_REG_SP, sp)
    uc.reg_write(UC_ARM64_REG_X26, n)
    start, end = START, END
    if matrix_values is not None:
        assert len(matrix_values) == n*n and len(rhs_values) == n
        matrix, rhs = DATA, DATA + 0x10000
        uc.mem_write(matrix, struct.pack('<'+'d'*(n*n), *matrix_values))
        uc.mem_write(rhs, struct.pack('<'+'d'*n, *rhs_values))
        uc.mem_write(sp + 0x158, struct.pack('<QQQ', matrix, n, n))
        uc.mem_write(sp + 0x170, struct.pack('<QQ', rhs, n))
        start, end = 0x3418d8, 0x34196c
    cursor, calls, bad = 0, [], []

    def hook(emu, address, size, user):
        nonlocal cursor
        if address == 0x3fbc00:
            length = emu.reg_read(UC_ARM64_REG_X0)
            assert length < 0x80000 and cursor + length < 0x100000
            result = ARENA + cursor
            cursor += (length + 31) & ~15
            calls.append({'call': 'malloc', 'bytes': length})
            emu.reg_write(UC_ARM64_REG_X0, result)
        elif address == 0x3fbbf0:
            calls.append({'call': 'free'})
        elif address == 0x3fbba0:
            destination = emu.reg_read(UC_ARM64_REG_X0)
            value = emu.reg_read(UC_ARM64_REG_X1) & 255
            length = emu.reg_read(UC_ARM64_REG_X2)
            emu.mem_write(destination, bytes([value]) * length)
            calls.append({'call': 'memset', 'bytes': length, 'value': value})
        elif address in (0x3fbb60, 0x3fbca0):
            destination = emu.reg_read(UC_ARM64_REG_X0)
            source = emu.reg_read(UC_ARM64_REG_X1)
            length = emu.reg_read(UC_ARM64_REG_X2)
            emu.mem_write(destination, bytes(emu.mem_read(source, length)))
            calls.append({'call': 'memcpy' if address == 0x3fbb60 else 'memmove', 'bytes': length})
        else:
            return
        emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))

    def invalid(emu, access, address, size, value, user):
        bad.append({'address': hex(address), 'pc': hex(emu.reg_read(UC_ARM64_REG_PC))})
        return False

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.hook_add(UC_HOOK_MEM_INVALID, invalid)
    uc.emu_start(start, end, count=5_000_000)
    assert uc.reg_read(UC_ARM64_REG_PC) == end and not bad
    if matrix_values is not None:
        data, length = struct.unpack('<QQ', uc.mem_read(sp + 0x130, 16))
        assert length == n
        values = struct.unpack('<'+'d'*n, uc.mem_read(data, n*8))
        return {'n': n, 'solution_bits': [struct.pack('>d', v).hex() for v in values],
                'solution': values, 'end_pc': hex(end), 'runtime_calls': calls}
    matrix, rows, columns = struct.unpack('<QQQ', uc.mem_read(sp + 0x158, 24))
    rhs, length = struct.unpack('<QQ', uc.mem_read(sp + 0x170, 16))
    assert rows == columns == length == n
    assert bytes(uc.mem_read(matrix, n*n*8)) == bytes(n*n*8)
    assert bytes(uc.mem_read(rhs, n*8)) == bytes(n*8)
    return {'n': n, 'matrix_samples': n*n, 'rhs_samples': n,
            'all_bits_zero': True, 'end_pc': hex(END), 'runtime_calls': calls}


if __name__ == '__main__':
    assert hashlib.sha256(ELF_PATH.read_bytes()).hexdigest() == SHA
    result = {'elf_sha256': SHA, 'start': hex(START), 'end': hex(END),
              'allocator_prefill': '0xa5', 'cases': [run(n) for n in (1, 3, 65)]}
    path = Path(__file__).with_name('native-gamma-initialization.json')
    path.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'cases': len(result['cases']), 'all_bits_zero': True}))
