#!/usr/bin/env python3
"""Actual thin RGB worker and native two-sample reducer paths."""
from pathlib import Path
import json, struct, sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'research/photosphere/checkpoint216'))
from native_source_worker_probe import case, src, VM, SHA, REGS
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

def reducer(w, h, byte):
    vm = VM()
    bpp = 1 if byte else 2
    stride = w+3
    values = [((x*7907+y*11003+17)%65536-32768) if not byte else ((x*37+y*59+13)&255) for y in range(h) for x in range(w)]
    raw = bytearray([0xe3]*(stride*h*bpp))
    for y in range(h):
        for x in range(w):
            raw[(y*stride+x)*bpp:(y*stride+x+1)*bpp] = struct.pack('<B' if byte else '<h', values[y*w+x])
    inp = vm.byte_plane(w, h, raw, stride*bpp)
    descriptor = vm.u64(inp['wrap']+8)
    vm.uc.mem_write(descriptor+24, struct.pack('<I', 8 if byte else 0x80000010))
    vm.uc.mem_write(descriptor+32, struct.pack('<Q', bpp))
    dw, dh = w//2+1, h//2+1
    dst_stride = dw+4
    output = vm.byte_plane(dw, dh, bytes([0xa7])*(dst_stride*dh*2), dst_stride*2)
    vm.uc.mem_write(vm.u64(output['wrap']+8)+24, struct.pack('<I', 0x80000010))
    vm.uc.mem_write(vm.u64(output['wrap']+8)+32, struct.pack('<Q', 2))
    entry = 0x3a3d48 if byte else 0x3a4740
    vm.call(entry, inp['wrap'], output['wrap'])
    out = bytes(vm.uc.mem_read(output['data'], dst_stride*dh*2))
    assert bytes(vm.uc.mem_read(inp['data'], len(raw))) == raw
    assert all(out[y*dst_stride*2+dw*2:(y+1)*dst_stride*2] == bytes([0xa7])*8 for y in range(dh))
    return dict(size=[w,h], byte_input=byte, source=values, source_stride=stride, output_size=[dw,dh], output_stride=dst_stride, output=list(struct.unpack('<'+'h'*(dst_stride*dh), out)), source_unchanged=True, output_padding_unchanged=True)

if __name__ == '__main__':
    cases = [case(name, (16,16), sources=[src(roi, size=(12,12))]) for name,roi in [
        ('two_columns',[14,2,25,13]), ('two_rows',[2,14,13,25]),
        ('three_columns',[0,2,2,13]), ('three_rows',[2,0,13,2]),
        ('three_square',[0,0,2,2]), ('phased_three_square',[2,2,4,4]),
    ]]
    reducers = [reducer(w,h,byte) for byte in (True,False) for w,h in [(2,2),(2,3),(3,2),(2,17),(17,2)]]
    vm=VM();md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    ranges=[(0x3211a8,0x24),(0x3a47d4,0x94),(0x3a4a98,0x90),(0x3a3ddc,0x90),(0x3a40b0,0xe8)]
    instructions=[dict(address=f'0x{i.address:x}',mnemonic=i.mnemonic,operands=i.op_str) for address,n in ranges for i in md.disasm(vm.uc.mem_read(address,n),address)]
    data=dict(elf_sha256=SHA,scope='Original serial source worker with controlled point callback. Two-pixel RGB patches warp then skip at 0x3211b8/0x3211c4; three-pixel RGB patches build chroma and higher planes with native two-sample copy axes.',cases=cases,reducers=reducers,instructions=instructions)
    Path(__file__).with_name('native-narrow-worker-fixtures.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(dict(cases=len(cases),reducers=len(reducers),plane_snapshots=sum(len(ch) for c in cases for s in c['sources'] for ch in s['canvas']),hashes=[c['rgb_hash'] for c in cases])))
