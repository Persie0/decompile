#!/usr/bin/env python3
"""Execute original 3-level GCam detector AND descriptor/direction converter.

Runs the original 0x3a2560 scheduler, original detector vtable+0x20,
and unmodified original 0x3a2020 converter. Captures pre-resize native
64-byte feature records and all 64 descriptor bytes per converted feature.
Synthetic grayscale input + host emulated allocator and sincosf only.
"""
import json,struct,math,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
 UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_S0,
 UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
 UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,UC_ARM64_REG_X8,UC_ARM64_REG_X9,UC_ARM64_REG_X30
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
    # The checkpoint188 host allocator only mapped 2 MiB for its small
    # source-pyramid probes. Original FAST tile extraction generates many
    # more temporary image allocations at 128x96 and above; extend the
    # mock arena without intercepting any additional original instructions.
    if w*h >= 128*96:
        vm.uc.mem_map(vm.ns["ARENA"]+0x200000,0x1000000)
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
    def source_pixel(x,y):
        if "squares" in name:
            return 255 if (8<=x<w-8 and 8<=y<h-8) or (20<=x<w-20 and 20<=y<h-20) else 0
        if "noise" in name:
            n=(x*0x9e3779b1 ^ y*0x85ebca6b ^ (x*y+1)*0xc2b2ae35)&0xffffffff
            n^=n>>16;n=(n*0x7feb352d)&0xffffffff;n^=n>>15
            return n&255
        return (37*x+59*y+13)&255
    pixels=[source_pixel(x,y) for y in range(h) for x in range(w)]
    buf=vm.alloc(src_stride*h);source=bytearray([0xee]*(src_stride*h))
    for y in range(h):source[y*src_stride:y*src_stride+w]=bytes(pixels[y*w:(y+1)*w])
    vm.uc.mem_write(buf,bytes(source))
    desc=vm.alloc(0x50)
    vm.uc.mem_write(desc,vm.ns["desc"](buf,w,h,src_stride,1))
    vm.uc.mem_write(desc+0x10,struct.pack("<I",1))
    vm.uc.mem_write(desc+0x18,struct.pack("<I",8))
    image=vm.alloc(0x20);vm.uc.mem_write(image+8,struct.pack("<Q",desc))
    stage={"name":name,"source_dimensions":[w,h],
           "extractor":extractor,"detector_pointer":vm.u64(parent+0x78),
           "detector_calls":[],"conversion_calls":[]}
    # Run BOTH original detector and original descriptor/ray converter.
    # No output replacement/stubbing of 0x39f0d8 or 0x3a2020.
    stage["native_outputs"]=[]
    stage["converter_outputs"]=[]
    stage["converter_target"]=None
    stages=[]
    def observe(uc,pc,_size,_):
        if pc in (0x3a2560,0x3a25bc,0x3a25c0,0x3a266c,
                  0x3a2684,0x3a2688,0x3a26c8,0x3a26cc,0x3a26dc,0x3a26e0,
                  0x3a2708,0x3a2754,0x3a2784):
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
            holder=uc.reg_read(UC_ARM64_REG_X1)
            descriptor=vm.u64(holder+8)
            width,height=struct.unpack("<II",bytes(vm.uc.mem_read(descriptor+8,8)))
            stage["detector_calls"].append({
                "level_index":len(stage["detector_calls"]),
                "image_holder":holder,
                "dimensions":[width,height],
                "detector_pointer":uc.reg_read(UC_ARM64_REG_X0),
                "threshold_limit":stage.get("current_detector_limit")
            })
        if pc==0x3a26c8:
            stage["current_detector_limit"]=uc.reg_read(UC_ARM64_REG_X1)&0xffffffff
        if pc==0x3a26e8:
            # Return from genuine native detector, before descriptor conversion.
            sp=uc.reg_read(UC_ARM64_REG_SP)
            begin,end,cap=struct.unpack("<3Q",bytes(vm.uc.mem_read(sp+0x10,24)))
            assert (begin==end==cap==0) or (begin!=0 and end>=begin and cap>=end and (end-begin)%12==0)
            count=(end-begin)//12
            assert count<=50000,(name,count)
            records=[]
            for i in range(count):
                score,x,y=struct.unpack("<Iff",bytes(vm.uc.mem_read(begin+12*i,12)))
                assert x.is_integer() and y.is_integer() and 0<=x<w and 0<=y<h,(name,score,x,y)
                records.append([score,int(x),int(y)])
            stage["native_outputs"].append({
                "level_index":len(stage["native_outputs"]),
                "score_xy":records,
                "keypoint_count":count,
            })
        if pc==0x3a2708:
            stage["conversion_calls"].append(len(stage["conversion_calls"]))
            stage["converter_target"]=uc.reg_read(UC_ARM64_REG_X4)
        if pc==0x3a270c:
            ptr=stage["converter_target"]
            assert ptr is not None
            begin,end,cap=struct.unpack("<3Q",bytes(uc.mem_read(ptr,24)))
            assert (begin==end==cap==0) or (
                begin and begin<=end<=cap and (end-begin)%64==0)
            n=(end-begin)//64
            assert n<=50000,(name,n)
            features=[]
            for i in range(n):
                raw=bytes(uc.mem_read(begin+64*i,64))
                db,de,dc=struct.unpack("<3Q",raw[40:64])
                assert db and de-db==64 and dc>=de,(name,i,hex(db),hex(de))
                xf,yf=struct.unpack("<2f",raw[8:16])
                direction=struct.unpack("<2f",raw[16:24])
                descriptor=list(bytes(uc.mem_read(db,64)))
                features.append({
                    "xy":[xf,yf],
                    "direction":list(direction),
                    "direction_bits":list(struct.unpack("<2I",raw[16:24])),
                    "descriptor":descriptor,
                    "header_words":list(struct.unpack("<2I",raw[:8]))
                })
            stage["converter_outputs"].append({
                "level_index":len(stage["converter_outputs"]),
                "feature_count":n,"features":features
            })
        if pc==0x3a2784:
            stage["stop"]="0x3a2784"
            uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
    vm.uc.hook_add(UC_HOOK_CODE,observe)
    try:
        # VM.call has a 10,000,000-instruction safety limit; original
        # 256x192 native FAST can legitimately exceed it. Resume unchanged
        # ARM64 state in bounded chunks rather than treating a budget stop
        # as an original detector failure.
        uc=vm.uc
        uc.reg_write(UC_ARM64_REG_SP,vm.ns["STACK"]+0xf000)
        uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
        args=(extractor,image,3,parent+0x170)
        regs=(UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
              UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5)
        for reg,arg in zip(regs,args):
            uc.reg_write(reg,arg)
        for chunk in range(12):
            pc=0x3a2560 if chunk==0 else uc.reg_read(UC_ARM64_REG_PC)
            uc.emu_start(pc,vm.ns["RET"],count=10_000_000)
            if uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"]:
                stage["native_instruction_chunks"]=chunk+1
                break
        else:
            raise RuntimeError("original native detection exceeded 120M instruction budget")
        assert not vm.state["bad"],vm.state["bad"]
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
    assert stage.get("stop")=="0x3a2784",stage
    assert len(stage["detector_calls"])==3,stage
    assert [v["threshold_limit"] for v in stage["detector_calls"]]==[3000,751,188],stage
    assert [v["dimensions"] for v in stage["detector_calls"]]==stage["native_pyramid_dimensions"][:3]
    assert len(stage["native_outputs"])==3,stage
    assert len(stage["conversion_calls"])==3,stage
    assert len(stage["converter_outputs"])==3,stage
    assert stage["requested_pyramid_slots"]==6
    assert stage["original_pyramid_slot_count"]==6
    assert stage["native_pyramid_dimensions"][0]==[w,h]
    assert all(v["detector_pointer"]==vm.u64(parent+0x78) for v in stage["detector_calls"])
    return stage

if __name__=="__main__":
    # Start with bounded native detector oracles; the large 256x192
    # stress case is optional because full ARM64 execution is expensive.
    dimensions=[("noise_96x72",96,72),("noise_128x96",128,96)]
    if "--medium" in sys.argv or "--large" in sys.argv:
        dimensions.append(("noise_192x144",192,144))
    if "--large" in sys.argv:
        dimensions.append(("noise_256x192",256,192))
    cases=[]
    for args in dimensions:
        case=execute(*args)
        cases.append(case)
        # Retain completed native vectors in logs if a later stress case
        # fails, rather than losing all original evidence on exception.
        print("CHECKPOINT243_CASE_BEGIN",flush=True)
        print(json.dumps({"name":case["name"],"source_dimensions":case["source_dimensions"],
          "pyramid_dimensions":case["native_pyramid_dimensions"],
          "level_outputs":case["native_outputs"],
          "converter_outputs":case["converter_outputs"]},separators=(",",":")),flush=True)
        print("CHECKPOINT243_CASE_END",flush=True)
    print("CHECKPOINT244_NATIVE_COUNTS",[(c["name"],
          [l["keypoint_count"] for l in c["native_outputs"]],
          [l["feature_count"] for l in c["converter_outputs"]]) for c in cases])
    print("CHECKPOINT244_NATIVE_CONVERTER_BEGIN")
    print(json.dumps(dict(elf_sha256=SHA,entry="0x3a2560",stop_before="0x3a2784",
                          scope="Original FAST detector AND original native descriptor/direction/ray converter all three levels; grayscale synthetic input and VM host stubs only.",cases=cases),separators=(",",":")))
    print("CHECKPOINT244_NATIVE_CONVERTER_END")
    print("PASS original native 3-level feature converter",len(cases))
