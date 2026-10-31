#!/usr/bin/env python3
"""Trace ORIGINAL native detector tile/threshold retries and intermediate scored vectors.

Original detector vtable+0x20 instructions execute; first result is captured at
0x3a26e8 before the synthetic feature-record converter would run.
"""
import json,struct,math,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
 UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_S0,
 UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
 UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,UC_ARM64_REG_X8,UC_ARM64_REG_X9,UC_ARM64_REG_X19,UC_ARM64_REG_X22,UC_ARM64_REG_X23,UC_ARM64_REG_X26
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
    def source_pixel(x,y):
        if "checker8" in name:
            return 255 if ((x//8+y//8)&1) else 0
        if "checker4" in name:
            return 255 if ((x//4+y//4)&1) else 0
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
    # Bypass actual keypoint extraction only; native scheduler and getter
    # (+0x18) and threshold setter (+0x10) remain original code.
    detector_vptr=vm.u64(stage["detector_pointer"])
    detector_method=vm.u64(detector_vptr+0x20)
    stage["original_native_detector_entry"]=hex(detector_method)
    stages=[]
    stage["detector_internal_entries"]=[]
    def record_method(uc,pc,_sz,_):
        if pc==detector_method:
            stage["detector_internal_entries"].append({
                "pc":hex(pc),"x0":hex(uc.reg_read(UC_ARM64_REG_X0)),
                "x1":hex(uc.reg_read(UC_ARM64_REG_X1)),
                "x2":hex(uc.reg_read(UC_ARM64_REG_X2)),
                "sp":hex(uc.reg_read(UC_ARM64_REG_SP)),
                "lr":hex(uc.reg_read(__import__('unicorn.arm64_const',fromlist=['UC_ARM64_REG_X30']).UC_ARM64_REG_X30))
            })
        if pc==0x3a26e8:
            sp=uc.reg_read(UC_ARM64_REG_SP)
            result=bytes(vm.uc.mem_read(sp+0x10,24))
            begin,end,cap=struct.unpack("<3Q",result)
            stage["detector_return"]={
                "result_begin":hex(begin),"result_end":hex(end),
                "result_capacity":hex(cap),
                "result_raw_hex":result.hex(),
                "vector_bytes":end-begin if begin and end>=begin else None
            }
            if begin and end>begin and end-begin<8192:
                stage["detector_return"]["raw_prefix"]=bytes(vm.uc.mem_read(begin,min(end-begin,192))).hex()
            if begin and 0 < end-begin <= 16384 and (end-begin)%12==0:
                size=(end-begin)//12
                stage["detector_return"]["keypoint_count"]=size
                stage["detector_return"]["first_records"]=[
                    {
                        "raw_hex":bytes(vm.uc.mem_read(begin+i*12,12)).hex(),
                        "as_u32":list(struct.unpack("<3I",bytes(vm.uc.mem_read(begin+i*12,12)))),
                        "as_f32":[value(v) for v in struct.unpack("<3I",bytes(vm.uc.mem_read(begin+i*12,12)))]
                    } for i in range(min(size,400))
                ]
            stage["stop"]="0x3a26e8"
            uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
    vm.uc.hook_add(UC_HOOK_CODE,record_method)
    stage["region_trials"]=[]
    stage["tile_crops"]=[]
    stage["score_helper_outputs"]=[]
    stage["threshold_histogram"]={}
    stage["intermediate_samples"]=[]
    def unsigned32(uc,reg):return uc.reg_read(reg)&0xffffffff
    def read_results(uc,ptr,keep=15):
        try:
            start,end,capacity=struct.unpack("<3Q",bytes(vm.uc.mem_read(ptr,24)))
            if not start or not end or end<start or (end-start)%12 or end-start>2000000:
                return {"count":0,"bad_vector":[hex(start),hex(end),hex(capacity)]}
            n=(end-start)//12
            result={"count":n}
            if n and keep:
                result["first"]=[list(struct.unpack("<Iff",bytes(vm.uc.mem_read(start+12*i,12))))
                                 for i in range(min(n,keep))]
            return result
        except Exception as e:return {"error":str(e)}
    stage["detector_configuration"]={}
    def observe_regions(uc,pc,_sz,_):
        if pc==0x39f0d8:
            detector=uc.reg_read(UC_ARM64_REG_X0)
            stage["detector_configuration"]={
                "point_limit":struct.unpack("<i",bytes(vm.uc.mem_read(detector+0x0c,4)))[0],
                "score_gate":struct.unpack("<i",bytes(vm.uc.mem_read(detector+0x10,4)))[0],
                "radius":struct.unpack("<i",bytes(vm.uc.mem_read(detector+0x14,4)))[0],
                "flags":list(bytes(vm.uc.mem_read(detector+0x18,2)))
            }
        if pc==0x39f308:
            stage["tile_crops"].append({
                "index":len(stage["tile_crops"]),
                "x":unsigned32(uc,UC_ARM64_REG_X2),
                "y":unsigned32(uc,UC_ARM64_REG_X3),
                "width":unsigned32(uc,UC_ARM64_REG_X4),
                "height":unsigned32(uc,UC_ARM64_REG_X5)
            })
        if pc==0x39e9dc:
            output=uc.reg_read(UC_ARM64_REG_X3)
            stage["region_trials"].append({"region_index":len(stage["region_trials"]),
                "input_threshold":unsigned32(uc,UC_ARM64_REG_X2),
                "output_ptr":hex(output),"thresholds":[]})
        if pc==0x39eb9c:
            region=stage["region_trials"][-1]
            threshold=unsigned32(uc,UC_ARM64_REG_X1)
            t={"attempt":unsigned32(uc,UC_ARM64_REG_X23),
                "threshold":threshold,
                "pre":read_results(uc,uc.reg_read(UC_ARM64_REG_X19),0)}
            region["thresholds"].append(t)
            key=str(threshold);stage["threshold_histogram"][key]=stage["threshold_histogram"].get(key,0)+1
        if pc==0x39eba0:
            stage["region_trials"][-1]["thresholds"][-1]["post_fast"]=read_results(
                uc,uc.reg_read(UC_ARM64_REG_X19),8)
        if pc==0x39ec24:
            record_addr=uc.reg_read(UC_ARM64_REG_X26)
            px,py=struct.unpack("<2f",bytes(vm.uc.mem_read(record_addr+4,8)))
            aux_ptr=uc.reg_read(UC_ARM64_REG_SP)+0x1c
            aux=struct.unpack("<i",bytes(vm.uc.mem_read(aux_ptr,4)))[0]
            stage["score_helper_outputs"].append({
                "tile":len(stage["region_trials"])-1,
                "local_xy":[px,py],
                "score":unsigned32(uc,UC_ARM64_REG_X0),
                "aux":aux,
                "kept":aux<=2
            })
        if pc==0x39ecd4:
            stage["region_trials"][-1]["after_score"]=read_results(
                uc,uc.reg_read(UC_ARM64_REG_X19),16)
            stage["region_trials"][-1]["config_radius"]=struct.unpack(
                "<i",bytes(vm.uc.mem_read(uc.reg_read(UC_ARM64_REG_X22)+0x14,4)))[0]
        if pc==0x39ed24:
            stage["region_trials"][-1]["end"]=read_results(
                uc,uc.reg_read(UC_ARM64_REG_X19),30)
        if pc==0x39f4d8:
            stage["before_optional_radius"]=read_results(
                uc,uc.reg_read(UC_ARM64_REG_X19),4096)
        if pc==0x3a5324:
            stage["radius_call"]={
                "radius":unsigned32(uc,UC_ARM64_REG_X0),
                "width":unsigned32(uc,UC_ARM64_REG_X1),
                "height":unsigned32(uc,UC_ARM64_REG_X2),
                "before":read_results(uc,uc.reg_read(UC_ARM64_REG_X3),4096)}
        if pc==0x39f4f4:
            stage["after_optional_radius"]=read_results(
                uc,uc.reg_read(UC_ARM64_REG_X19),4096)
    vm.uc.hook_add(UC_HOOK_CODE,observe_regions)
    decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    stage["detector_method_disassembly"]=[
        hex(ins.address)+" "+ins.mnemonic+" "+ins.op_str for ins in decoder.disasm(
            bytes(vm.uc.mem_read(detector_method,0x180)),detector_method
        )
    ][:220]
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
        if pc==0x3a2708:
            stage["conversion_calls"].append(len(stage["conversion_calls"]))
        # 0x3a26e8 capture hook above terminates after ORIGINAL detector return.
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
    assert stage.get("stop")=="0x3a26e8",stage
    assert len(stage["detector_calls"])==1,stage
    assert stage["detector_calls"][0]["threshold_limit"]==3000
    assert stage["detector_internal_entries"],stage
    assert stage["requested_pyramid_slots"]==6
    assert stage["original_pyramid_slot_count"]==6
    assert stage["native_pyramid_dimensions"][0]==[w,h]
    return stage

if __name__=="__main__":
    cases=[execute(*args) for args in [
        ("squares_96x72",96,72),
        ("noise_96x72",96,72),
        ("noise_103x79",103,79),
    ]]
    print("CHECKPOINT241_NATIVE_REGIONS_BEGIN")
    print(json.dumps(dict(elf_sha256=SHA,entry="0x3a2560",stop_after="0x3a26e8",
                          scope="Original GCam native detector vtable+0x20 executed on synthetic grayscale source, original first pyramid; source image allocator/imported PLT routines host shimmed. Descriptor/ray converter not entered.",cases=cases),separators=(",",":")))
    print("CHECKPOINT241_NATIVE_REGIONS_END")
    print("PASS native region/FAST thresholds traced on",len(cases),"pixel-backed sources")
