#!/usr/bin/env python3
"""Original serial camera-point callback -> warp -> source worker -> RGB.

Only point coordinates are controlled. The actual FastMapper, sampler,
extension, conversion, builders, masks, occupancy, accumulation, normalization,
collapse and RGB export execute from the pinned ELF. Storage services and two
nonfatal logging paths are inherited from checkpoint211; no pthread/futex stub
is installed. The worker's explicit thread count is one.
"""
from pathlib import Path
import json
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'research/photosphere/checkpoint211'))
from native_worker_probe import VM, REGS, read_rect, masks, owner_snapshot, tables, snapshot, SHA, fnv
from native_patch_probe import rgb_plane
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *


def bits(value):
    return struct.unpack('<I', struct.pack('<f', value))[0]


def case(name, canvas_size=(25, 19), origin=(0, 0), sources=None, crop=None):
    levels, contrast = 4, 2
    vm = VM()
    canvases = vm.init_canvas(*canvas_size, levels, contrast, origin)
    vm.uc.mem_write(vm.parent+0x200, struct.pack('<i', 1))
    base = tables(vm, levels, 511)
    vm.overrides[0x323560] = lambda v: v.uc.reg_write(UC_ARM64_REG_PC, 0x323548)
    context = vm.alloc(0x20)
    vtable = vm.alloc(0x30)
    stub = vm.ns['RET']+0x280
    vm.uc.mem_write(context, struct.pack('<Q', vtable))
    vm.uc.mem_write(vtable+0x10, struct.pack('<Q', stub))
    current = {}

    def point(v):
        r = [v.uc.reg_read(reg) for reg in REGS]
        x, y = struct.unpack('<ff', v.uc.mem_read(r[2], 8))
        dx, dy = x-current['roi'][0], y-current['roi'][1]
        valid = current['mode'] != 'invalid' and (current['mode'] != 'mixed' or dx < current['width']//2 or dy < 3)
        px = bits(.35+dx*.31+dy*.07+dx*dy*.009)
        py = bits(.2+dy*.24+dx*.05+dx*dx*.006)
        current['callbacks'].append([int(x), int(y), valid, px, py])
        v.uc.mem_write(r[3], struct.pack('<II', px, py))
        v.ret(int(valid))

    vm.overrides[stub] = point

    def observe(uc, pc, size, user):
        if pc == 0x33ea50:
            r = [uc.reg_read(reg) for reg in REGS]
            assert r[1] == 10 and r[6] == 1
            p = vm.plane(r[7])
            assert not any(vm.active(p, 3))
            current.update(clipped=read_rect(vm, r[3]), warp_view=p)
        elif pc == 0x116f7c:
            p = current['warp_view']
            offset = uc.reg_read(UC_ARM64_REG_X1)-p['data']
            y, row_offset = divmod(offset, p['stride'])
            assert row_offset % 3 == 0 and 0 <= y < p['height'] and row_offset < p['width']*3
            current['samples'].append([row_offset//3, y, uc.reg_read(UC_ARM64_REG_S0), uc.reg_read(UC_ARM64_REG_S1)])
        elif pc == 0x3234ec:
            current['mapped_rgb'] = list(vm.active(current['warp_view'], 3))
        elif pc == 0x321208 and 'warp_view' in current:
            current['extended_rgb'] = list(vm.active(current['warp_view'], 3))
        elif pc == 0x32a6a4:
            obj = uc.reg_read(UC_ARM64_REG_X0)
            count = (vm.u64(obj+0x18)-vm.u64(obj+0x10))//8
            current['built_sources'].append(owner_snapshot(vm, obj, count))

    vm.uc.hook_add(UC_HOOK_CODE, observe)
    captures = []
    for index, source in enumerate(sources or [src([0, 0, 16, 12])]):
        roi = source['roi']
        w, h = roi[2]-roi[0]+1, roi[3]-roi[1]+1
        sw, sh = source['size']
        pixels = [(37*x+59*y+41*c+13+index*17)%255+1 for y in range(sh) for x in range(sw) for c in range(3)]
        values = [int((x+index)%3 != 0) if source['mask'] == 'stripes' else int((x < w//2) == (index == 0)) for y in range(h) for x in range(w)]
        image, image_raw = rgb_plane(vm, sw, sh, pixels, padding=5)
        mask, mask_raw = masks(vm, w, h, values, padding=3)
        rp = vm.alloc(16)
        vm.uc.mem_write(rp, struct.pack('<iiii', *roi))
        current.clear()
        current.update(roi=roi, width=w, mode=source['mode'], clipped=None, mapped_rgb=None, extended_rgb=None, callbacks=[], samples=[], built_sources=[])
        vm.call(0x32114c, vm.parent, index, image['wrap'], context, rp, mask['wrap'])
        assert bytes(vm.uc.mem_read(image['data'], len(image_raw))) == image_raw
        assert bytes(vm.uc.mem_read(mask['data'], len(mask_raw))) == mask_raw
        captures.append(dict(roi=roi, source_size=[sw, sh], source_padding=5, mask_padding=3, source_pixels=pixels, mask=values, **{k: v for k, v in current.items() if k not in ('roi', 'width', 'warp_view')}, occupancy=snapshot(vm, base, levels), canvas=[owner_snapshot(vm, vm.parent+0x50+c*0x88, levels-(c != 0)) for c in range(3)]))
    vm.call(0x322208, vm.parent)
    for c, ps in enumerate(canvases):
        vm.call(0x32278c, ps[-1]['wrap'])
        vm.call(0x32b348, vm.parent+0x50+c*0x88, 1)
    crop = crop or [origin[0], origin[1], origin[0]+canvas_size[0]-1, origin[1]+canvas_size[1]-1]
    vm.uc.mem_write(vm.parent+0x3c, struct.pack('<iiii', *crop))
    target = vm.alloc(0x40)
    vm.call(0x329064, vm.parent, target)
    rgb = vm.active(vm.plane(target), 3)
    return dict(name=name, canvas_size=canvas_size, canvas_origin=origin, levels=levels, contrast_levels=contrast, crop=crop, sources=captures, rgb=list(rgb), rgb_hash=fnv(rgb))


def src(roi, mode='full', mask='stripes', size=(17, 13)):
    return dict(roi=roi, mode=mode, mask=mask, size=size)


if __name__ == '__main__':
    cases = [
        case('serial_join'),
        case('clipped_mixed', sources=[src([-4, -2, 18, 16], 'mixed', size=(11, 9))]),
        case('phased_source', (33, 25), sources=[src([2, 6, 18, 18], size=(11, 9))]),
        case('two_sources', sources=[src([0, 0, 16, 12], mask='halves'), src([6, 2, 22, 16], 'mixed', 'halves', (11, 9))]),
        case('negative_canvas', (33, 25), (-8, -8), [src([-6, -6, 10, 6])]),
        case('phased_canvas_crop', (33, 25), (2, -6), [src([4, -4, 20, 8])], [4, -3, 27, 12]),
        case('invalid_mapping', sources=[src([0, 0, 16, 12], 'invalid')]),
        case('disjoint_source', sources=[src([30, 2, 46, 14])]),
        case('touch_column', (17, 13), sources=[src([16, 0, 32, 12])]),
    ]
    data = dict(elf_sha256=SHA, entry='0x32114c', threads=1, scope='Controlled point callback; original serial FastMapper and complete color worker. Storage services and two nonfatal logging paths only. No actual source lens calibration or production selector claim.', cases=cases)
    Path(__file__).with_name('native-source-worker-fixtures.json').write_text(json.dumps(data, indent=2)+'\n')
    print(json.dumps(dict(cases=len(cases), sources=sum(len(c['sources']) for c in cases), samples=sum(len(s['samples']) for c in cases for s in c['sources']), hashes=[c['rgb_hash'] for c in cases])))
