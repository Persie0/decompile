#!/usr/bin/env python3
"""Bounded Unicorn entry probe for native source pyramid builder 0x3297ec.

Only allocator and image-constructor plumbing is intercepted; the builder's
copy, predictor, reducers, residual writes, and wrapper constructors execute
from the hash-pinned ELF.
"""
from __future__ import annotations
import hashlib, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_PROT_ALL, UC_HOOK_MEM_INVALID
from unicorn.arm64_const import *

ROOT=Path(__file__).resolve().parents[3]
ELF_PATH=ROOT/'research/native/liblightcycle.so'
SHA='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
BUILDER=0x3297ec
ALLOC=0x3f19f4
IMAGE=0xf0b28
DTOR=0x3f1a98
MEMSET=0x3fbba0
MEMMOVE=0x3fbb60
RET=0x70000000; STACK=0x71000000
SRC_WRAP=0x72000000; SRC_DESC=0x72001000; SRC_DATA=0x72100000
OWNER=0x73000000
ARENA=0x78000000; ARENA_SIZE=0x200000

def desc(data,w,h,stride,bpp=1):
    b=bytearray(0x30); b[0:8]=data.to_bytes(8,'little'); b[8:12]=w.to_bytes(4,'little'); b[12:16]=h.to_bytes(4,'little'); b[20:24]=stride.to_bytes(4,'little',signed=True); b[32:40]=bpp.to_bytes(8,'little'); return bytes(b)

def run(w=9,h=7,levels=3,mode=0):
    assert hashlib.sha256(ELF_PATH.read_bytes()).hexdigest()==SHA
    uc=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    with ELF_PATH.open('rb') as f: elf=ELFFile(f); segs=[s for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
    lo=min(s['p_vaddr'] for s in segs)&~0xfff; hi=(max(s['p_vaddr']+s['p_memsz'] for s in segs)+0xfff)&~0xfff
    uc.mem_map(lo,hi-lo,UC_PROT_ALL)
    with ELF_PATH.open('rb') as f:
        elf=ELFFile(f)
        for s in (s for s in elf.iter_segments() if s['p_type']=='PT_LOAD'): uc.mem_write(s['p_vaddr'],s.data())
    for a,n in ((RET,0x1000),(STACK,0x10000),(SRC_WRAP,0x1000),(SRC_DESC,0x1000),(SRC_DATA,0x10000),(OWNER,0x10000),(ARENA,ARENA_SIZE),(0x74000000,0x1000),(0x74001000,0x1000),(0x74100000,0x10000),(0x75000000,0x1000),(0x75001000,0x1000),(0x75100000,0x10000),(0x75200000,0x1000),(0x75201000,0x1000),(0x75300000,0x10000),(0x75400000,0x1000),(0x75401000,0x1000),(0x75500000,0x10000),(0x76000000,0x1000)):
        uc.mem_map(a,n,UC_PROT_ALL)
    # Source plane with a unique nonconstant byte ramp and padded rows.
    src_stride=w+5; src=bytearray([0xee]*(src_stride*h)); pixels=[]
    for y in range(h):
        row=[]
        for x in range(w):
            v=(x*37+y*59+13)&255; row.append(v); src[y*src_stride+x]=v
        pixels.append(row)
    uc.mem_write(SRC_DATA,bytes(src)); uc.mem_write(SRC_DESC,desc(SRC_DATA,w,h,src_stride)); uc.mem_write(SRC_WRAP+8,SRC_DESC.to_bytes(8,'little'))
    # Set bounded capacities for the owner's vector-like fields. Use separate
    # backing buffers and empty begin/end ranges; native helpers can grow in-place.
    fields={0x10:(8,levels),0x28:(8,levels),0x40:(8,levels),0x58:(8,levels),0x70:(24,levels)}
    for j,(off,(stride,count)) in enumerate(fields.items()):
        base=ARENA+0x1000+j*0x10000; end=base
        cap=base+stride*max(count,4)
        uc.mem_write(OWNER+off,struct.pack('<QQQ',base,end,cap))
    # Other builder state: empty owned pointer and options [0]/[4] both zero.
    uc.mem_write(OWNER,bytes(8)); uc.mem_write(OWNER+8,bytes(8));
    opts=ARENA+0x100; uc.mem_write(opts,bytes(8))
    # Image descriptors/backing planes are carved from a separate region.
    image_cursor=ARENA+0x180000
    call_log=[]; pc_log=[]; insn_log=[]; tail_log=[]; bad=[]; milestones=[]; joins=[]
    def view_desc(emu, wrap):
        try:
            dp=int.from_bytes(emu.mem_read(wrap+8,8),'little'); data=int.from_bytes(emu.mem_read(dp,8),'little')
            ww=int.from_bytes(emu.mem_read(dp+8,4),'little'); hh=int.from_bytes(emu.mem_read(dp+12,4),'little'); st=int.from_bytes(emu.mem_read(dp+20,4),'little',signed=True)
            return {'wrap':hex(wrap),'descriptor':hex(dp),'data':hex(data),'w':ww,'h':hh,'stride':st}
        except Exception as e:return {'wrap':hex(wrap),'error':type(e).__name__}
    def hook(emu,addr,size,user):
        nonlocal image_cursor
        if len(insn_log)<200: insn_log.append(hex(addr))
        tail_log.append(hex(addr)); del tail_log[:-120]
        if addr in (BUILDER,0x329d24,0x3a3a8c,0x3a3d48,0x3a3b48,0x3a4740,0x325e50,0x3269ac):
            pc_log.append(hex(addr))
        lr=emu.reg_read(UC_ARM64_REG_X30)
        if (addr==0x325c40 and lr in (0x329b0c,0x326a6c,0x325f10)) or (addr==0x3269ac and lr==0x3299fc):
            joins.append({'at':hex(addr),'lr':hex(lr),'x0':hex(emu.reg_read(UC_ARM64_REG_X0)),'x1':view_desc(emu,emu.reg_read(UC_ARM64_REG_X1)),'x2':view_desc(emu,emu.reg_read(UC_ARM64_REG_X2)),'x3':hex(emu.reg_read(UC_ARM64_REG_X3)),'x4':hex(emu.reg_read(UC_ARM64_REG_X4)),'x5':hex(emu.reg_read(UC_ARM64_REG_X5))})
        if addr==0x3299fc:
            joins.append({'at':hex(addr),'lr':hex(lr),'return_view':view_desc(emu,emu.reg_read(UC_ARM64_REG_SP)+8)})
        if addr in (0x329b20,0x329b34,0x329bfc,0x329c0c):
            # Snapshot the current temporary destination wrapper passed in x1.
            wrap=emu.reg_read(UC_ARM64_REG_SP)+8 if addr!=0x329c0c else int.from_bytes(emu.mem_read(OWNER+8,8),'little')
            dp=int.from_bytes(emu.mem_read(wrap+8,8),'little') if wrap else 0
            if dp:
                data=int.from_bytes(emu.mem_read(dp,8),'little'); ww=int.from_bytes(emu.mem_read(dp+8,4),'little'); hh=int.from_bytes(emu.mem_read(dp+12,4),'little'); st=int.from_bytes(emu.mem_read(dp+20,4),'little',signed=True)
                n=max(0,min(st*hh,65536)); raw=bytes(emu.mem_read(data,n)) if n else b''
                bn=int.from_bytes(emu.mem_read(OWNER+8,8),'little'); bd=int.from_bytes(emu.mem_read(bn+8,8),'little'); bdata=int.from_bytes(emu.mem_read(bd,8),'little'); bw=int.from_bytes(emu.mem_read(bd+8,4),'little'); bh=int.from_bytes(emu.mem_read(bd+12,4),'little'); bs=int.from_bytes(emu.mem_read(bd+20,4),'little',signed=True)
                braw=bytes(emu.mem_read(bdata,max(0,min(bs*bh,65536)))) if bs>=0 else b''
                milestones.append({'at':hex(addr),'wrapper':hex(wrap),'descriptor':hex(dp),'data':hex(data),'w':ww,'h':hh,'stride':st,'bytes':raw.hex(),'base_plane_snapshot':{'w':bw,'h':bh,'stride':bs,'bytes':braw.hex()}})
        if addr==DTOR:
            emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30)); return
        if addr==MEMSET:
            p=emu.reg_read(UC_ARM64_REG_X0); value=emu.reg_read(UC_ARM64_REG_X1)&0xff; n=emu.reg_read(UC_ARM64_REG_X2)
            if n: emu.mem_write(p,bytes([value])*n)
            emu.reg_write(UC_ARM64_REG_X0,p); emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30)); call_log.append({'kind':'vector_memset','bytes':n,'value':value}); return
        if addr==MEMMOVE:
            dst=emu.reg_read(UC_ARM64_REG_X0); srcp=emu.reg_read(UC_ARM64_REG_X1); n=emu.reg_read(UC_ARM64_REG_X2)
            if n: emu.mem_write(dst,bytes(emu.mem_read(srcp,n)))
            emu.reg_write(UC_ARM64_REG_X0,dst); emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30)); call_log.append({'kind':'vector_memmove','bytes':n}); return
        if addr==ALLOC:
            n=emu.reg_read(UC_ARM64_REG_X0); p=image_cursor; image_cursor+=max((n+15)&~15,16)
            emu.reg_write(UC_ARM64_REG_X0,p); emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30)); call_log.append({'kind':'allocator','bytes':n,'ptr':hex(p)}); return
        if addr==IMAGE:
            iw,ih,ch,bits,target=[emu.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4)]
            bpp=1 if bits==8 else 2 if bits==0x80000010 else 0
            assert bpp, hex(bits)
            stride=iw*bpp; data=image_cursor; image_cursor+=max(stride*ih,1)+0x40
            dp=image_cursor; image_cursor+=0x40
            uc.mem_write(dp,desc(data,iw,ih,stride,bpp)); uc.mem_write(target,dp.to_bytes(8,'little'))
            uc.mem_write(data,bytes([0xA7])*(stride*ih))
            call_log.append({'kind':'image_constructor_alloc_only','w':iw,'h':ih,'channels':ch,'bits':bits,'stride':stride,'desc':hex(dp),'data':hex(data),'target':hex(target)})
            emu.reg_write(UC_ARM64_REG_X0,1); emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30)); return
    uc.hook_add(UC_HOOK_CODE,hook)
    def invalid(emu,access,address,size,value,user):
        bad.append({'access':access,'address':hex(address),'size':size,'pc':hex(emu.reg_read(UC_ARM64_REG_PC)),'lr':hex(emu.reg_read(UC_ARM64_REG_X30))})
        return False
    uc.hook_add(UC_HOOK_MEM_INVALID,invalid)
    uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET)
    uc.reg_write(UC_ARM64_REG_X0,OWNER); uc.reg_write(UC_ARM64_REG_X1,SRC_WRAP); uc.reg_write(UC_ARM64_REG_X2,0); uc.reg_write(UC_ARM64_REG_X3,levels); uc.reg_write(UC_ARM64_REG_X4,opts)
    error=None
    regs={}
    try: uc.emu_start(BUILDER,RET,count=20_000_000)
    except Exception as e:
        error=f'{type(e).__name__}: {e}'
        regs={name:hex(uc.reg_read(reg)) for name,reg in (('pc',UC_ARM64_REG_PC),('x0',UC_ARM64_REG_X0),('x1',UC_ARM64_REG_X1),('x2',UC_ARM64_REG_X2),('x3',UC_ARM64_REG_X3),('x4',UC_ARM64_REG_X4),('sp',UC_ARM64_REG_SP),('lr',UC_ARM64_REG_X30))}
    direct=None
    if error is None:
        # Independent component join using original ELF entries on equivalent
        # byte and i16 wrappers; compare after predictor and residual calls.
        cw,ch=w,h; ow,oh=w//2+1,h//2+1; cstride=cw+5; ostride=ow*2
        csrc=bytearray([0xee]*(cstride*ch))
        for yy in range(ch):
            for xx in range(cw): csrc[yy*cstride+xx]=(xx*37+yy*59+13)&255
        uc.mem_write(0x74100000,bytes(csrc)); uc.mem_write(0x74001000,desc(0x74100000,cw,ch,cstride)); uc.mem_write(0x74000008,(0x74001000).to_bytes(8,'little'))
        uc.mem_write(0x75100000,bytes([0xa7])*(ostride*oh)); uc.mem_write(0x75001000,desc(0x75100000,ow,oh,ostride,2)); uc.mem_write(0x75000008,(0x75001000).to_bytes(8,'little'))
        uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET); uc.reg_write(UC_ARM64_REG_X0,0x76000000); uc.reg_write(UC_ARM64_REG_X1,0x75000000); uc.reg_write(UC_ARM64_REG_X2,0); uc.reg_write(UC_ARM64_REG_X3,0); uc.reg_write(UC_ARM64_REG_X4,ow); uc.reg_write(UC_ARM64_REG_X5,oh)
        try:
            uc.emu_start(0x325c40,RET,count=5_000_000)
            uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET); uc.reg_write(UC_ARM64_REG_X0,0x74000000); uc.reg_write(UC_ARM64_REG_X1,0x76000000)
            uc.emu_start(0x3a3a8c,RET,count=5_000_000)
            pred=bytes(uc.mem_read(0x75100000,ostride*oh))
            uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET); uc.reg_write(UC_ARM64_REG_X0,16); uc.reg_write(UC_ARM64_REG_X1,0x76000000); uc.reg_write(UC_ARM64_REG_X2,0x74000000)
            uc.emu_start(0x325e50,RET,count=10_000_000)
            direct={'predictor_i16_bytes':pred.hex(),'base_residual_bytes':bytes(uc.mem_read(0x74100000,cstride*ch)).hex(),'level1_after_residual_bytes':bytes(uc.mem_read(0x75100000,ostride*oh)).hex(),'levels':[]}
            prev_wrap=0x75000000; prev_w=ow; prev_h=oh
            wrappers=[(0x75200000,0x75201000,0x75300000),(0x75400000,0x75401000,0x75500000)]
            for lev in range(2,levels):
                nw,nh=prev_w//2+1,prev_h//2+1; wrap,dp,data=wrappers[lev-2]; st=nw*2
                uc.mem_write(data,bytes([0xa7])*(st*nh)); uc.mem_write(dp,desc(data,nw,nh,st,2)); uc.mem_write(wrap+8,dp.to_bytes(8,'little'))
                uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET); uc.reg_write(UC_ARM64_REG_X0,0x76000000); uc.reg_write(UC_ARM64_REG_X1,wrap); uc.reg_write(UC_ARM64_REG_X2,0); uc.reg_write(UC_ARM64_REG_X3,0); uc.reg_write(UC_ARM64_REG_X4,nw); uc.reg_write(UC_ARM64_REG_X5,nh); uc.emu_start(0x325c40,RET,count=5_000_000)
                uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET); uc.reg_write(UC_ARM64_REG_X0,prev_wrap); uc.reg_write(UC_ARM64_REG_X1,0x76000000); uc.emu_start(0x3a3b48,RET,count=10_000_000)
                pred_next=bytes(uc.mem_read(data,st*nh))
                prev_dp=int.from_bytes(uc.mem_read(prev_wrap+8,8),'little'); prev_data=int.from_bytes(uc.mem_read(prev_dp,8),'little'); prev_stride=int.from_bytes(uc.mem_read(prev_dp+20,4),'little',signed=True)
                uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET); uc.reg_write(UC_ARM64_REG_X0,16); uc.reg_write(UC_ARM64_REG_X1,0x76000000); uc.reg_write(UC_ARM64_REG_X2,prev_wrap); uc.emu_start(0x3269ac,RET,count=10_000_000)
                direct['levels'].append({'level':lev,'size':[nw,nh],'predictor_bytes':pred_next.hex(),'previous_after_residual_bytes':bytes(uc.mem_read(prev_data,prev_stride*prev_h)).hex()})
                # Read active output plane using the descriptor installed above.
                direct['levels'][-1]['final_bytes']=bytes(uc.mem_read(data,st*nh)).hex()
                prev_wrap=wrap; prev_w=nw; prev_h=nh
        except Exception as e: direct={'error':f'{type(e).__name__}: {e}','pc':hex(uc.reg_read(UC_ARM64_REG_PC)),'sp':hex(uc.reg_read(UC_ARM64_REG_SP)),'x0':hex(uc.reg_read(UC_ARM64_REG_X0)),'x1':hex(uc.reg_read(UC_ARM64_REG_X1)),'x2':hex(uc.reg_read(UC_ARM64_REG_X2)),'lr':hex(uc.reg_read(UC_ARM64_REG_X30)),'trace_tail':tail_log[-30:]}
    def u64(addr): return int.from_bytes(uc.mem_read(addr,8),'little')
    def plane(pd):
        if not pd: return None
        try:
            data=u64(pd); ww=int.from_bytes(uc.mem_read(pd+8,4),'little'); hh=int.from_bytes(uc.mem_read(pd+12,4),'little'); st=int.from_bytes(uc.mem_read(pd+20,4),'little',signed=True)
            return {'desc':hex(pd),'data':hex(data),'w':ww,'h':hh,'stride':st,'bytes':bytes(uc.mem_read(data,max(st,0)*hh)).hex() if hh and st>=0 and st*hh<100000 else None}
        except Exception: return {'bad_desc':hex(pd)}
    vectors={}
    for off,st in ((0x10,8),(0x28,8),(0x40,8),(0x58,8),(0x70,24)):
        begin,end,cap=struct.unpack('<QQQ',uc.mem_read(OWNER+off,24)); items=[]
        for pos in range(begin,end,st):
            raw=bytes(uc.mem_read(pos,st)); item={'raw':raw.hex()}
            ptr=int.from_bytes(raw[:8],'little')
            if ptr and st==8:
                item['ptr']=hex(ptr); item['slot_plus8']=hex(u64(ptr+8)); item['plane_from_slot']=plane(u64(ptr+8))
            items.append(item)
        vectors[hex(off)]={'begin':hex(begin),'end':hex(end),'capacity':hex(cap),'item_stride':st,'items':items}
    base_obj=u64(OWNER+8); base_desc=u64(base_obj+8) if base_obj else 0
    return {'source':[w,h],'levels':levels,'mode':mode,'error':error,'registers_on_error':regs,'bad_memory':bad,'native_addresses_hit':list(dict.fromkeys(pc_log)),'milestones':milestones,'joins':joins,'component_direct':direct,'scaffolding_calls':call_log,'image_cursor':hex(image_cursor),'owner_snapshot':bytes(uc.mem_read(OWNER,0x90)).hex(),'vectors':vectors,'base_node':hex(base_obj),'base_descriptor':plane(base_desc)}

if __name__=='__main__': print(json.dumps(run(),indent=2))
