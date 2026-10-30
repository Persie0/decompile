#!/usr/bin/env python3
"""Execute the pinned ORIGINAL oriented-patch processor parent constructor 0x125998.

The function is recovered from original AArch64 disassembly: x0=this,
its extractor subobject is at this+0x10, and it calls native 0x3a1808
with integer args (8,6). No constructors are stubbed. Capture native
record sizes, initialized flag, and detector ownership.
"""
import importlib.util,struct,json,math
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_S0,UC_ARM64_REG_X0,UC_ARM64_REG_X1
from elftools.elf.elffile import ELFFile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
P=ROOT/"research/photosphere/checkpoint218/native_linear_clone_probe.py"
spec=importlib.util.spec_from_file_location("camera_vm",P)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
assert mod.SHA=="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
vm=mod.VM()
uc=vm.uc
def plt_name(pc):
    with vm.ns["ELF_PATH"].open("rb") as h:
        elf=ELFFile(h)
        sec=elf.get_section_by_name(".plt")
        rel=elf.get_section_by_name(".rela.plt")
        assert sec is not None and rel is not None
        slot=pc-(sec["sh_addr"]+0x20)
        assert slot>=0 and slot%16==0
        entry=rel.get_relocation(slot//16)
        return elf.get_section(rel["sh_link"]).get_symbol(entry["r_info_sym"]).name
imported={"0x3fbbc0":plt_name(0x3fbbc0)}
print("PINNED_CTOR_IMPORTED_SYMBOLS",imported,file=__import__("sys").stderr)
imported_calls=[]
def native_sincos(v):
    name=imported["0x3fbbc0"]
    assert name in ("sincosf","sinf","cosf"),name
    arg_bits=v.uc.reg_read(UC_ARM64_REG_S0)
    val=mod.value(arg_bits)
    if name=="sincosf":
        p_sin=v.uc.reg_read(UC_ARM64_REG_X0)
        p_cos=v.uc.reg_read(UC_ARM64_REG_X1)
        sin_bits,cos_bits=mod.bits(math.sin(val)),mod.bits(math.cos(val))
        v.uc.mem_write(p_sin,struct.pack("<I",sin_bits))
        v.uc.mem_write(p_cos,struct.pack("<I",cos_bits))
        imported_calls.append([name,arg_bits,sin_bits,cos_bits])
    else:
        result=mod.bits(getattr(math,name[:-1])(val))
        v.uc.reg_write(UC_ARM64_REG_S0,result)
        imported_calls.append([name,arg_bits,result])
    v.ret()
vm.overrides[0x3fbbc0]=native_sincos
parent=vm.alloc(0x240)
extractor=parent+0x10
pc_trace=[]
keysites={0x125998,0x125ae4,0x3a1808,0x3a1ef0,0x125afc}
def hook(uc,pc,size,_):
    if pc in keysites:
        pc_trace.append(hex(pc))
uc.hook_add(UC_HOOK_CODE,hook)
vm.call(0x125998,parent)
def u32(p):return struct.unpack("<I",uc.mem_read(p,4))[0]
def u64(p):return struct.unpack("<Q",uc.mem_read(p,8))[0]
def vec(p):
    a,b,c=struct.unpack("<3Q",uc.mem_read(p,24))
    return {"begin":a,"end":b,"cap":c,"span":b-a}
def sample_table_records():
    base=u64(extractor+0x20)
    end=u64(extractor+0x28)
    assert end-base==16*0x18
    patterns=[]
    for i in range(16):
        begin,finish,cap=struct.unpack("<3Q",uc.mem_read(base+i*0x18,0x18))
        assert begin and finish>begin and (finish-begin)%8==0
        coords=[list(struct.unpack("<ii",uc.mem_read(begin+j*8,8)))
            for j in range((finish-begin)//8)]
        patterns.append({"count":len(coords),"capacity":(cap-begin)//8,
            "offsets":coords})
    return patterns

def orientation_vector_records():
    base=u64(extractor+0x50)
    end=u64(extractor+0x58)
    assert end-base==16*8
    return [list(struct.unpack("<ii",uc.mem_read(base+i*8,8))) for i in range(16)]

out={
    "elf_sha256":mod.SHA,
    "entry":"0x125998",
    "calls":pc_trace,
    "native_imported_math":imported,
    "math_calls":imported_calls,
    "parent_root_vptr":u64(parent),
    "extractor_vptr":u64(extractor),
    "extractor_fields":{
        "scale_radius":u32(extractor+8),
        "patch_grid_size":u32(extractor+12),
        "mode":u32(extractor+0x14),
        "initialized_byte":uc.mem_read(extractor+0xd9,1)[0],
        "normalization_byte":uc.mem_read(extractor+0xd8,1)[0],
        "scale_power_of_two":u32(extractor+0xa8),
    },
    "detector_pointer":u64(parent+0x78),
    "orientation_patterns":vec(extractor+0x20),
    "orientation_vectors":vec(extractor+0x50),
    "orientation_vector_values":orientation_vector_records(),
    "sampling_patterns":sample_table_records(),
    "scope":"Original compiled native processor parent constructor and OrientedPatchExtractor table initializer, not original decoded images or feature extractor."
}
assert "0x3a1808" in pc_trace
assert out["extractor_fields"]["initialized_byte"]==1
assert out["detector_pointer"]!=0
assert len(out["sampling_patterns"])==16
assert all(p["count"]==64 for p in out["sampling_patterns"])
print(json.dumps(out,separators=(",",":")))
