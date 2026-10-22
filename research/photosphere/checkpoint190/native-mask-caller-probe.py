#!/usr/bin/env python3
"""Execute the complete source-pyramid mask caller on bounded synthetic owners."""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_INVALID, UC_PROT_ALL
from unicorn.arm64_const import *

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('chroma_vm', HERE / 'native_chroma_resize_probe.py')
vm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vm)
OWNER = 0x76000000
ARENA = 0x78000000

def run(w=9, h=7, levels=3, threshold=1, pattern='island', origin=(0, 0)):
    uc = vm.create_vm()
    uc.mem_map(OWNER, 0x10000, UC_PROT_ALL)
    uc.mem_map(ARENA, 0x200000, UC_PROT_ALL)
    cursor = ARENA
    def alloc(size):
        nonlocal cursor
        result = cursor
        cursor += max(16, (size + 15) & ~15)
        assert cursor < ARENA + 0x200000
        return result
    def image(width, height, bpp, raw):
        wrap, descriptor = alloc(16), alloc(48)
        stride = width * bpp + 6
        data = alloc(stride * height)
        packed = bytearray([0xa7] * (stride * height))
        for y in range(height):
            packed[y * stride:y * stride + width * bpp] = raw[y * width * bpp:(y + 1) * width * bpp]
        uc.mem_write(data, bytes(packed))
        vm.put_desc(uc, descriptor, data, width, height, stride)
        uc.mem_write(wrap + 8, struct.pack('<Q', descriptor))
        return {'wrap':wrap, 'data':data, 'stride':stride, 'w':width, 'h':height, 'bpp':bpp, 'before':bytes(packed)}
    coefficient_images, mask_images = [], []
    extrema = [-32768, -32767, -19, -10, -9, -8, -1, 0, 1, 8, 9, 10, 19, 32766, 32767]
    sizes = []
    for level in range(levels):
        sizes.append((w, h))
        values = [((x * 37 + y * 59 + 13) & 255) if level == 0 else extrema[(x + y * w) % len(extrema)] for y in range(h) for x in range(w)]
        raw = bytes(values) if level == 0 else struct.pack('<' + 'h' * len(values), *values)
        coefficient_images.append(image(w, h, 1 if level == 0 else 2, raw))
        mask = []
        for y in range(h):
            for x in range(w):
                if pattern == 'island': value = int(0 < x < w - 1 and 0 < y < h - 1)
                elif pattern == 'checker': value = (x + y) % 2
                elif pattern == 'all': value = 1
                elif pattern == 'none': value = 0
                elif pattern == 'edge': value = int(x == 0 or y == 0)
                else: raise ValueError(pattern)
                mask.append(value)
        mask_images.append(image(w, h, 1, bytes(mask)))
        w, h = w // 2 + 1, h // 2 + 1
    def vector(at, raw, entry_size):
        data = alloc(len(raw))
        uc.mem_write(data, raw)
        uc.mem_write(at, struct.pack('<QQQ', data, data + len(raw), data + len(raw)))
        return data
    uc.mem_write(OWNER + 8, struct.pack('<Q', coefficient_images[0]['wrap']))
    vector(OWNER + 0x10, struct.pack('<' + 'Q' * levels, 0, *(i['wrap'] for i in coefficient_images[1:])), 8)
    vector(OWNER + 0x58, b''.join(struct.pack('<ii', *(origin if level else (0, 0))) for level in range(levels)), 8)
    boundaries = []
    for width, height in sizes:
        data = alloc(width * height * 12)
        boundaries.append((data, data, data + width * height * 12))
    boundary_vector = vector(OWNER + 0x70, b''.join(struct.pack('<QQQ', *t) for t in boundaries), 24)
    mask_vector = OWNER + 0x100
    vector(mask_vector, struct.pack('<' + 'Q' * levels, *(i['wrap'] for i in mask_images)), 8)
    hits, errors, scaffold = {}, [], []
    watched = {0x32a6a4, 0x32ad24, 0x32b114, 0x39b77c, 0x3121bc, 0x32ab58}
    def hook(emu, address, size, _):
        if address in watched:
            hits[hex(address)] = hits.get(hex(address), 0) + 1
        if address in (0x3f19f4, 0x3f1a90):
            n = emu.reg_read(UC_ARM64_REG_X0)
            emu.reg_write(UC_ARM64_REG_X0, alloc(n))
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))
            scaffold.append(['allocation', n])
        elif address in (0x3f1a98, 0x3f1aa0):
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))
            scaffold.append(['free'])
        elif address in (0x3fbba0, 0x3fbb60):
            dst, value, n = (emu.reg_read(r) for r in (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2))
            raw = bytes([value & 255]) * n if address == 0x3fbba0 else bytes(emu.mem_read(value, n))
            if n: emu.mem_write(dst, raw)
            emu.reg_write(UC_ARM64_REG_X0, dst)
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))
            scaffold.append(['memset' if address == 0x3fbba0 else 'memmove', n])
    def invalid(emu, access, address, size, value, _):
        errors.append({'access':access, 'address':hex(address), 'size':size, 'pc':hex(emu.reg_read(UC_ARM64_REG_PC))})
        return False
    uc.hook_add(UC_HOOK_CODE, hook)
    uc.hook_add(UC_HOOK_MEM_INVALID, invalid)
    for register, value in [(UC_ARM64_REG_SP,vm.STACK + 0xf000),(UC_ARM64_REG_X30,vm.RETURN),
            (UC_ARM64_REG_X0,OWNER),(UC_ARM64_REG_X1,mask_vector),(UC_ARM64_REG_X2,threshold)]:
        uc.reg_write(register, value)
    error = None
    try:
        uc.emu_start(0x32a6a4, vm.RETURN, count=20_000_000)
        assert uc.reg_read(UC_ARM64_REG_PC) == vm.RETURN, 'caller did not return'
    except Exception as e:
        error = f'{type(e).__name__}: {e}'
    def active(image, raw):
        rows = [raw[y * image['stride']:y * image['stride'] + image['w'] * image['bpp']] for y in range(image['h'])]
        return [list(row) if image['bpp'] == 1 else list(struct.unpack('<' + 'h' * image['w'], row)) for row in rows]
    outputs = []
    for level, (coefficient, mask) in enumerate(zip(coefficient_images, mask_images)):
        result = bytes(uc.mem_read(coefficient['data'], len(coefficient['before'])))
        begin, end, capacity = struct.unpack('<QQQ', uc.mem_read(boundary_vector + 24 * level, 24))
        assert end >= begin and end - begin <= coefficient['w'] * coefficient['h'] * 12
        records = [list(struct.unpack('<iii', uc.mem_read(at, 12))) for at in range(begin, end, 12)]
        outputs.append({'level':level, 'size':[coefficient['w'],coefficient['h']], 'coefficients_before':active(coefficient,coefficient['before']),
            'coefficients_after':active(coefficient,result), 'mask':active(mask,mask['before']), 'boundary_records':records,
            'mask_restored':bytes(uc.mem_read(mask['data'],len(mask['before'])))==mask['before'],
            'padding_unchanged':all(result[y*coefficient['stride']+coefficient['w']*coefficient['bpp']:(y+1)*coefficient['stride']]==coefficient['before'][y*coefficient['stride']+coefficient['w']*coefficient['bpp']:(y+1)*coefficient['stride']] for y in range(coefficient['h']))})
    return {'source_size':list(sizes[0]), 'levels':levels, 'threshold':threshold, 'pattern':pattern, 'origin':list(origin),
        'elf_sha256':vm.EXPECTED, 'error':error, 'return_pc':hex(uc.reg_read(UC_ARM64_REG_PC)), 'invalid_accesses':errors,
        'hits':hits, 'scaffolding':scaffold, 'outputs':outputs}

if __name__ == '__main__':
    result = run()
    HERE.joinpath('native-mask-caller-initial.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'outputs'}, indent=2))
