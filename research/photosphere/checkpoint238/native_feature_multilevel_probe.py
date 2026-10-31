#!/usr/bin/env python3
"""Execute original GCam ARM64 0x3a2e18 feature pyramid on byte-backed images.

The source bytes are synthetic and the VM emulates allocation/import plumbing.
ALL original 0x3a2e18 image-holder creation and repeated 0x311740 filtering
instructions execute from pinned liblightcycle.so; final level pixels are read.
This does not run a complete AddImage/feature detector or prove device parity.
"""
import hashlib
import json
import struct
import sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_PC,UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint211'))
from native_worker_probe import VM

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WEIGHTS=(1,4,6,4,1)

def host_level(src,w,h):
    """Same f32-independent host operation as Rust, with native <=2-axis bypass."""
    ow,oh=w//2+1,h//2+1
    if w<2 or h<2:
        # For length-one followups, native may use a special path; this
        # predicts no bytes until the original fixture verifies that branch.
        pass
    rows=[]
    for y in range(h):
        for x in range(ow):
            if w<=2:rows.append(src[y*w+min(x,w-1)])
            else:
                total=sum(weight*src[y*w+max(0,min(w-1,2*x+i-2))]
                          for i,weight in enumerate(WEIGHTS))
                rows.append((total+8)>>4)
    out=[]
    for y in range(oh):
        for x in range(ow):
            if h<=2:out.append(rows[min(y,h-1)*ow+x])
            else:
                total=sum(weight*rows[max(0,min(h-1,2*y+i-2))*ow+x]
                          for i,weight in enumerate(WEIGHTS))
                out.append((total+8)>>4)
    return out,ow,oh

def case(name,w,h,n,pattern):
    assert 2<=w<=41 and 2<=h<=31 and 2<=n<=7
    vm=VM()
    stride=w+5
    source=[(37*x+59*y+13)&255 if pattern=="ramp"
            else (255 if (x+y)%2 else 0) if pattern=="checker"
            else (19*x ^ 101*y ^ 0x5a)&255
            for y in range(h) for x in range(w)]
    plane=vm.alloc(stride*h)
    padded=bytearray([0xee]*(stride*h))
    for y in range(h):padded[y*stride:y*stride+w]=bytes(source[y*w:(y+1)*w])
    vm.uc.mem_write(plane,bytes(padded))
    desc=vm.alloc(0x50)
    vm.uc.mem_write(desc,vm.ns["desc"](plane,w,h,stride,1))
    vm.uc.mem_write(desc+0x10,struct.pack("<I",1))
    vm.uc.mem_write(desc+0x18,struct.pack("<I",8))
    image=vm.alloc(0x20)
    vm.uc.mem_write(image+8,struct.pack("<Q",desc))
    # Native input x2 is the pyramid owner, NOT a raw vector.
    # Its std::vector of image-pointer slots resides at +0x08,+0x10,+0x18.
    # Preallocate all requested slots so no allocator-growth ambiguity.
    slots=vm.alloc(n*8)
    vm.uc.mem_write(slots,bytes(n*8))
    owner=vm.alloc(0x40)
    vm.uc.mem_write(owner+8,struct.pack("<3Q",slots,slots+n*8,slots+n*8))
    reached=[]
    def log(uc,pc,size,user):
        if pc in (0x3a2e18,0x325770,0x311740,0x31178c,0x311800,0x311924,0x3a2efc,0x3a2f18):
            reached.append(hex(pc))
    vm.uc.hook_add(UC_HOOK_CODE,log)
    try:
        vm.call(0x3a2e18,image,n,owner)
    except Exception as exc:
        print("FAILED",name,"reason",str(exc),"tail",vm.state["tail_log"][-70:],
              "bad",vm.state["bad"][-4:],"milestones",reached[-50:],
              file=sys.stderr)
        raise
    begin,end,cap=struct.unpack("<3Q",bytes(vm.uc.mem_read(owner+8,24)))
    assert (begin,end,cap)==(slots,slots+n*8,slots+n*8),(name,begin,end,cap)
    levels=[]
    prev=source;pw=w;ph=h
    for index in range(n):
        ptr=vm.u64(slots+8*index)
        assert ptr,(name,index,"null native image holder")
        dp=vm.u64(ptr+8)
        assert dp,(name,index,"null image desc")
        data,lw,lh,ch,lstride,code=struct.unpack("<QIIIiI",bytes(vm.uc.mem_read(dp,28)))
        assert ch==1 and code==8,(name,index,ch,code)
        assert data and lstride>=lw,(name,index,hex(data),lstride,lw)
        pixels=[v for y in range(lh) for v in vm.uc.mem_read(data+y*lstride,lw)]
        prediction=source if index==0 else host_level(prev,pw,ph)[0]
        if index:
            predicted_w,predicted_h=pw//2+1,ph//2+1
            assert (lw,lh)==(predicted_w,predicted_h),(name,index,lw,lh,predicted_w,predicted_h)
        mismatches=sum(a!=b for a,b in zip(pixels,prediction))
        assert len(pixels)==len(prediction),(name,index,"bad length",len(pixels),len(prediction))
        levels.append(dict(index=index,dimensions=[lw,lh],stride=lstride,
                           pixels=pixels,host_prediction=prediction,
                           mismatches=mismatches,
                           hash=hashlib.sha256(bytes(pixels)).hexdigest()))
        prev,pw,ph=pixels,lw,lh
    assert levels[0]["pixels"]==source
    return dict(name=name,source_dimensions=[w,h],source_stride=stride,
                requested_slots=n,levels=levels,milestones=reached,
                native_filter_calls=reached.count("0x311740"),
                host_allocator_stubs="VM checkpoint211 0xf0b28 only; original filtering executes")

if __name__=="__main__":
    cases=[case(*args) for args in [
        ("ramp_17x13_six",17,13,6,"ramp"),
        ("checker_32x24_six",32,24,6,"checker"),
        ("xor_41x31_six",41,31,6,"xor"),
        ("checker_8x6_four",8,6,4,"checker"),
    ]]
    data=dict(elf_sha256=SHA,entry="0x3a2e18",
              scope="Original complete 6-slot image pyramid owner and original multiple 0x311740 downsample filter calls on controlled byte-backed 8-bit images; original image allocator and imports host-shimmed. No full feature extraction or native device parity.",
              cases=cases)
    print("CHECKPOINT238_JSON_BEGIN")
    print(json.dumps(data,separators=(",",":")))
    print("CHECKPOINT238_JSON_END")
    print("PASS original native multi-level pyramid cases",len(cases))
