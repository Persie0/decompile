#!/usr/bin/env python3
"""Direct descriptor-ABI differential for the native one-channel resize path."""
from __future__ import annotations

import hashlib, json, math, random, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_PROT_ALL
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parents[3]
ELF_PATH = ROOT / "research/native/liblightcycle.so"
EXPECTED = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY, RETURN, STACK = 0x11FB6C, 0x70000000, 0x71000000
SW, SD, SPTR = 0x72000000, 0x72001000, 0x72100000
DW, DD, DPTR = 0x73000000, 0x73001000, 0x73100000
HEAP = 0x75000000

def table_evidence(uc):
    forward_address = int.from_bytes(uc.mem_read(0x4148f8, 8), 'little')
    inverse_address = int.from_bytes(uc.mem_read(0x4148f0, 8), 'little')
    forward_bytes = bytes(uc.mem_read(forward_address, 256 * 4))
    inverse_bytes = bytes(uc.mem_read(inverse_address, 1025))
    forward = struct.unpack('<256I', forward_bytes)
    generated_forward = [math.floor(8186 * (x / 255) ** 1.6 + .5) for x in range(256)]
    generated_inverse = bytes(math.floor(255 * (max(x - 1, 0) / 1024) ** .625 + .5) for x in range(1025))
    assert list(forward) == generated_forward and inverse_bytes == generated_inverse
    return {
        'forward_entries': 256, 'inverse_entries': 1025,
        'forward_sha256': hashlib.sha256(forward_bytes).hexdigest(),
        'inverse_sha256': hashlib.sha256(inverse_bytes).hexdigest(),
        'formula_mismatches': 0,
    }

def put_desc(uc, desc_addr, data_addr, w, h, stride):
    b = bytearray(0x30)
    b[0:8] = data_addr.to_bytes(8, 'little')
    b[8:12] = w.to_bytes(4, 'little')
    b[12:16] = h.to_bytes(4, 'little')
    b[20:24] = stride.to_bytes(4, 'little')
    b[32:40] = (1).to_bytes(8, 'little')
    uc.mem_write(desc_addr, bytes(b))

def transfer_tables():
    # Native globals at 0x4148f0/0x4148f8 point to these tables after RELATIVE relocation.
    with ELF_PATH.open('rb') as f:
        e = ELFFile(f)
        for s in e.iter_sections():
            if s['sh_type'] == 'SHT_RELA':
                for rel in s.iter_relocations():
                    if rel['r_info_type'] == 1027:
                        yield rel['r_offset'], rel['r_addend']

def create_vm():
    raw = ELF_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED
    with ELF_PATH.open('rb') as f:
        elf = ELFFile(f)
        loads = list(seg for seg in elf.iter_segments() if seg['p_type'] == 'PT_LOAD')
        lo = min(s['p_vaddr'] for s in loads) & ~0xfff
        hi = (max(s['p_vaddr'] + s['p_memsz'] for s in loads) + 0xfff) & ~0xfff
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    uc.mem_map(lo, hi-lo, UC_PROT_ALL)
    with ELF_PATH.open('rb') as f:
        elf = ELFFile(f)
        for seg in (s for s in elf.iter_segments() if s['p_type'] == 'PT_LOAD'):
            uc.mem_write(seg['p_vaddr'], seg.data())
    for addr in (RETURN, STACK, SW, SPTR, DW, DPTR, HEAP):
        uc.mem_map(addr, 0x10000, UC_PROT_ALL)
    for at, addend in transfer_tables():
        uc.mem_write(at, int(addend).to_bytes(8,'little'))
    return uc

def resize_case(w,h,dw,dh,src_stride=None,dst_stride=None,pattern='random',seed=1):
    uc=create_vm()
    assert 1 <= dw <= w and 1 <= dh <= h
    src_stride=src_stride or w+5
    dst_stride=dst_stride or dw+7
    rng=random.Random(seed)
    src=bytearray([0xD3]*(src_stride*h))
    logical=[]
    for y in range(h):
        row=[]
        for x in range(w):
            if pattern=='constant': v=seed&255
            elif pattern=='extremes': v=([0,255,1,254,127,128][(x*3+y*5+seed)%6])
            elif pattern=='impulse': v=255 if y*w+x == seed else 0
            else: v=rng.randrange(256)
            row.append(v); src[y*src_stride+x]=v
        logical.append(row)
    uc.mem_write(SPTR,bytes(src))
    uc.mem_write(DPTR,bytes([0xA7]*(dst_stride*dh)))
    put_desc(uc,SD,SPTR,w,h,src_stride); put_desc(uc,DD,DPTR,dw,dh,dst_stride)
    uc.mem_write(SW+8,SD.to_bytes(8,'little')); uc.mem_write(DW+8,DD.to_bytes(8,'little'))
    hits={ENTRY:0,0x11FBCC:0,0x39E91C:0,0x39E5C8:0,0x39E718:0}; events=[]; alloc_next=HEAP
    def hook(emu, address, size, _):
        nonlocal alloc_next
        if address in hits: hits[address]+=1
        if address==0x3F1A90:
            n=emu.reg_read(UC_ARM64_REG_X0); addr=(alloc_next+15)&~15; alloc_next=addr+max(0x100,n)
            emu.reg_write(UC_ARM64_REG_X0,addr); emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30)); events.append(('alloc',n)); return
        if address==0x3F1AA0:
            events.append(('free',emu.reg_read(UC_ARM64_REG_X0))); emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30)); return
        if address==0x3FBBA0:
            dst=emu.reg_read(UC_ARM64_REG_X0); val=emu.reg_read(UC_ARM64_REG_X1)&255; n=emu.reg_read(UC_ARM64_REG_X2)
            if n: emu.mem_write(dst,bytes([val])*n)
            emu.reg_write(UC_ARM64_REG_X0,dst); emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30)); events.append(('memset',n)); return
    uc.hook_add(UC_HOOK_CODE,hook)
    uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RETURN)
    uc.reg_write(UC_ARM64_REG_X0,SW); uc.reg_write(UC_ARM64_REG_X1,DW)
    uc.emu_start(ENTRY,RETURN,count=30_000_000)
    assert uc.reg_read(UC_ARM64_REG_PC) == RETURN, 'native dispatcher did not return'
    out=bytes(uc.mem_read(DPTR,dst_stride*dh))
    # Independent byte-domain equation for the native Q30 scanline reducer.
    # Make the channel count one; native Q30 carry/rounding semantics are reproduced below.
    forward=[math.floor(8186*(i/255)**1.6+.5) for i in range(256)]
    inverse=[math.floor(255*(((max(i-1,0))/1024)**0.625)+.5) for i in range(1025)]
    ONE=1<<30; HALF=1<<29
    area_coeff=(dw*dh*ONE)//(w*h); hc=ONE//dw; vc=ONE//dh
    row=[0]*dw; carryrow=[0]*dw; remain=h; dy=0; dst=[[0]*dw for _ in range(dh)]
    for y in range(h):
        ex=remain-dh; finishing=ex<=0; cy=-(vc*ex) if finishing else 0; remain=h+ex if finishing else ex
        pending=0; carry=0; pos=0
        for x in range(dw):
            pending += w-dw
            while pending>0:
                carry+=forward[logical[y][pos]];pos+=1;pending-=dw
            val=forward[logical[y][pos]]; spill=(val*(-(hc*pending))+HALF)>>30
            integ=carry+val-spill; row[x]+=integ;carry=spill
            if finishing: carryrow[x]=(cy*integ+HALF)>>30
            pos+=1
        if finishing:
            for x in range(dw):
                lin=((row[x]-carryrow[x])*area_coeff+HALF)>>30
                idx=min(1024,max(1,((max(0,lin)+5)>>3)+1))
                dst[dy][x]=inverse[idx]
            dy+=1;row,carryrow=carryrow,row
    active=[list(out[y*dst_stride:y*dst_stride+dw]) for y in range(dh)]
    return {'w':w,'h':h,'dw':dw,'dh':dh,'source_stride':src_stride,'destination_stride':dst_stride,'pattern':pattern,'seed':seed,'source':logical,'return':hex(uc.reg_read(UC_ARM64_REG_PC)),
      'native':active,'reference':dst,'exact':active==dst,'padding_ok':all(b==0xA7 for y in range(dh) for b in out[y*dst_stride+dw:(y+1)*dst_stride]),
      'source_unchanged':bytes(uc.mem_read(SPTR,len(src)))==bytes(src),
      'hits':{hex(k):v for k,v in hits.items()},'allocations':sum(e[0]=='alloc' for e in events),'frees':sum(e[0]=='free' for e in events),'memsets':sum(e[0]=='memset' for e in events)}

def main():
    cases=[]
    for w,h in [(1,1),(1,7),(7,1),(2,2),(2,3),(3,2),(3,3),(4,4),(5,6),(6,5),(7,8),(8,7),(9,10),(10,9),(15,16),(16,15),(17,18),(18,17),(31,32),(32,31),(33,34),(34,33)]:
        dw,dh=w//2+1,h//2+1
        for pattern in ('random','constant','extremes'):
            cases.append(resize_case(w,h,dw,dh,src_stride=w+3,dst_stride=dw+5,pattern=pattern,seed=w*100+h))
    for w,h,dw,dh in [(1,9,1,2),(9,1,2,1),(2,2,1,1),(5,6,5,2),(5,6,2,6),(17,13,7,5),(31,23,13,11),(37,29,1,1),(64,48,19,17),(13,17,13,17),(7,9,1,9),(7,9,7,1)]:
        for pattern in ('random','constant','extremes'):
            cases.append(resize_case(w,h,dw,dh,pattern=pattern,seed=37+w))
    for w,h in [(3,3),(6,5),(9,10)]:
        for pos in [0,w-1,w*(h//2)+w//2,w*(h-1),w*h-1]:
            cases.append(resize_case(w,h,w//2+1,h//2+1,pattern='impulse',seed=pos))
    identity = [resize_case(2,2,2,2,pattern='constant',seed=v) for v in range(256)]
    cases += identity
    result = {'elf_sha256':EXPECTED,'native_entry':hex(ENTRY),'table_evidence':table_evidence(create_vm()),'calls':len(cases),'exact':sum(c['exact'] for c in cases),'output_bytes':sum(c['dw']*c['dh'] for c in cases),'all_padding_ok':all(c['padding_ok'] for c in cases),'all_sources_unchanged':all(c['source_unchanged'] for c in cases),'all_entry_hits':all(c['hits']['0x11fb6c']==1 and c['hits']['0x11fbcc']==1 and c['hits']['0x39e91c']==1 and c['hits']['0x39e5c8']==1 and c['hits']['0x39e718']==c['h'] for c in cases),'all_scaffolding_counts':all(c['allocations']==c['frees']==c['memsets']==1 for c in cases),'cases':cases}
    assert result['exact']==result['calls'] and result['all_padding_ok'] and result['all_sources_unchanged'] and result['all_entry_hits'] and result['all_scaffolding_counts']
    fixture_cases = [c for c in cases if c['pattern'] in ('random','impulse') and (c['w'],c['h'],c['dw'],c['dh']) in [(1,7,1,4),(7,1,4,1),(3,3,2,2),(4,4,3,3),(5,6,3,4),(6,5,4,3),(9,10,5,6),(5,6,5,2),(5,6,2,6),(17,13,7,5),(13,17,13,17),(7,9,1,9),(7,9,7,1)]]
    fixture = {'elf_sha256':EXPECTED,'native_entry':hex(ENTRY),'provenance':'Complete original descriptor-level one-channel dispatcher; numeric data only. Source and destination strides are independent.','identity_transfer':[c['native'][0][0] for c in identity],'cases':[{k:c[k] for k in ('w','h','dw','dh','source_stride','destination_stride','source','native')} for c in fixture_cases]}
    Path(__file__).with_name('native-chroma-fixtures.json').write_text(json.dumps(fixture,indent=2)+'\n')
    return result

if __name__=='__main__':
    result=main(); out=Path(__file__).with_suffix('.json'); out.write_text(json.dumps(result,indent=2)+'\n')
    summary = {k:v for k,v in result.items() if k!='cases'}
    summary['raw_numeric_report_sha256'] = hashlib.sha256(out.read_bytes()).hexdigest()
    summary['cases'] = [{**{k:v for k,v in c.items() if k not in ('source','native','reference')}, 'source_sha256':hashlib.sha256(bytes(v for row in c['source'] for v in row)).hexdigest(), 'native_sha256':hashlib.sha256(bytes(v for row in c['native'] for v in row)).hexdigest()} for c in result['cases']]
    out.with_name('native-chroma-summary.json').write_text(json.dumps(summary,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))
