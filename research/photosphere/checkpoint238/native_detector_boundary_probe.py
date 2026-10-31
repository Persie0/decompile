#!/usr/bin/env python3
"""Original feature extractor continuation after its full native image pyramid.

Stops before the first expensive native keypoint/detector vcall. Original
0x3a2560 -> 0x3a2e18 -> 0x311740 executes with byte-backed input;
the original 0x125998 feature parent constructor also executes.
"""
import json,struct,math,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
 UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_S0,
 UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
 UC_ARM64_REG_X3,UC_ARM64_REG_X8,UC_ARM64_REG_X9
)
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint211'))
from native_worker_probe import VM
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"

def bits(v):return struct.unpack("<I",struct.pack("<f",v))[0]
def value(v):return struct.unpack("<f",struct.pack("<I",v))[0]
def execute(name,w,h):
    vm=VM()
    math_calls=[]
    def sincosf(v):
        b=v.uc.reg_read(UC_ARM64_REG_S0)
        angle=value(b)
        sb,cb=bits(math.sin(angle)),bits(math.cos(angle))
        v.uc.mem_write(v.uc.reg_read(UC_ARM64_REG_X0),struct.pack("<I",sb))
        v.uc.mem_write(v.uc.reg_read(UC_ARM64_REG_X1),struct.pack("<I",cb))
        math_calls.append([b,sb,cb]);v.ret()
    vm.overrides[0x3fbbc0]=sincosf
    parent=vm.alloc(0x240)
    vm.call(0x125998,parent)
    assert vm.u64(parent+0x78)
    extractor=parent+0x10
    assert vm.uc.mem_read(extractor+0xd9,1)[0]==1
    src_stride=w+5
    pixels=[(37*x+59*y+13)&255 for y in range(h) for x in range(w)]
    buf=vm.alloc(src_stride*h);source=bytearray([0xee]*(src_stride*h))
    for y in range(h):source[y*src_stride:y*src_stride+w]=bytes(pixels[y*w:(y+1)*w])
    vm.uc.mem_write(buf,bytes(source))
    desc=vm.alloc(0x50)
    vm.uc.mem_write(desc,vm.ns["desc"](buf,w,h,src_stride,1))
    vm.uc.mem_write(desc+0x10,struct.pack("<I",1))
    vm.uc.mem_write(desc+0x18,struct.pack("<I",8))
    image=vm.alloc(0x20);vm.uc.mem_write(image+8,struct.pack("<Q",desc))
    stage={"name":name,"source_dimensions":[w,h],
           "extractor":extractor,"detector_pointer":vm.u64(parent+0x78)}
    stages=[]
    def observe(uc,pc,_size,_):
        if pc in (0x3a2560,0x3a25bc,0x3a25c0,0x3a266c,
                  0x3a2684,0x3a2688,0x3a26c8,0x3a26cc,0x3a26dc,0x3a26e0):
            stages.append(hex(pc))
        if pc==0x3a25bc:
            stage["requested_pyramid_slots"]=uc.reg_read(UC_ARM64_REG_X1)&0xffffffff
        if pc==0x3a266c:
            sp=uc.reg_read(UC_ARM64_REG_SP)
            base,end,cap=struct.unpack("<3Q",bytes(vm.uc.mem_read(sp+0x30,24)))
            stage["original_pyramid_slot_count"]=(end-base)//8
            stage["native_pyramid_dimensions"]=[]
            for idx in range((end-base)//8):
                obj=vm.u64(base+idx*8)
                dp=vm.u64(obj+8)
                shape=struct.unpack("<II",bytes(vm.uc.mem_read(dp+8,8)))
                stage["native_pyramid_dimensions"].append(list(shape))
        if pc==0x3a2688:
            stage["detector_default_value"]=uc.reg_read(UC_ARM64_REG_X0)&0xffffffff
        if pc==0x3a26e0:
            stage["stop"]="0x3a26e0"
            stage["detector_object_at_call"]=uc.reg_read(UC_ARM64_REG_X0)
            stage["first_image_holder_at_call"]=uc.reg_read(UC_ARM64_REG_X1)
            stage["detector_vptr_at_call"]=vm.u64(uc.reg_read(UC_ARM64_REG_X0))
            # Original previous instruction 0x3a26dc loads image[slot_index].
            # Bound execution here: no native keypoint calculations asserted.
            uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
    vm.uc.hook_add(UC_HOOK_CODE,observe)
    try:
        vm.call(0x3a2560,extractor,image,3,parent+0x170)
    except Exception as e:
        print("FAIL",name,str(e),"last",vm.state["tail_log"][-70:],
              "bad",vm.state["bad"][-5:],"stages",stages,stage,file=sys.stderr)
        raise
    stage["visited"]=stages
    stage["math_shim_calls"]=len(math_calls)
    if name=="ramp_64x48":
        decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
        stage["native_detector_continuation_disassembly"]=[
            hex(ins.address)+" "+ins.mnemonic+" "+ins.op_str
            for ins in decoder.disasm(
                bytes(vm.uc.mem_read(0x3a26d8,0x240)),0x3a26d8)
        ]
    assert stage.get("stop")=="0x3a26e0",stage
    assert stage["requested_pyramid_slots"]==6
    assert stage["original_pyramid_slot_count"]==6
    assert stage["native_pyramid_dimensions"][0]==[w,h]
    assert stage["detector_object_at_call"]==vm.u64(parent+0x78)
    return stage

if __name__=="__main__":
    cases=[execute("ramp_64x48",64,48),execute("ramp_96x72",96,72)]
    print("NATIVE_DETECTOR_CONTINUATION_DISASM")
    # Original disassembly is printed in a separate public probe run later,
    # after full linkage/ABI and owner-state checks pass.
    print("CHECKPOINT238_DETECTOR_JSON_BEGIN")
    print(json.dumps(dict(elf_sha256=SHA,entry="0x3a2560",stop_before="0x3a26e0",
                          scope="Native constructor, extractor, full pyramid and detector vcall setup; host storage/math shims, no keypoint byte comparisons",cases=cases),separators=(",",":")))
    print("CHECKPOINT238_DETECTOR_JSON_END")
    print("PASS native extractor full pyramid to detector call",len(cases))
