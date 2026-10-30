#!/usr/bin/env python3
"""Static original ARM64 constructor/initializer disassembly from pinned GCam ELF."""
import importlib.util, json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
P=ROOT/"research/photosphere/checkpoint218/native_linear_clone_probe.py"
spec=importlib.util.spec_from_file_location("camera_vm",P)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
assert mod.SHA=="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
vm=mod.VM()
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
regions=[
    ("processing_parent_ctor_candidate",0x125930,0x350),
    ("oriented_patch_initializer",0x3a1808,0x2c0),
    ("uninitialized_extractor_assert",0x3a1edc,0x80),
]
out={"elf_sha256":mod.SHA,"regions":[]}
for name,address,size in regions:
    instructions=[{"pc":f"0x{i.address:x}","m":i.mnemonic,"op":i.op_str}
        for i in md.disasm(bytes(vm.uc.mem_read(address,size)),address)]
    out["regions"].append({"name":name,"start":f"0x{address:x}","instructions":instructions})
    print("REGION",name,len(instructions),file=__import__("sys").stderr)
    for i in instructions:
        if i["m"] in ("bl","blr") or i["pc"] in ("0x125ae4","0x3a1808","0x3a1ef0"):
            print(i["pc"],i["m"],i["op"],file=__import__("sys").stderr)
print(json.dumps(out,separators=(",",":")))
