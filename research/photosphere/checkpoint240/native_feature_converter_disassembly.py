#!/usr/bin/env python3
"""Decode pinned original ARM64 feature-converter branches and image selection.

Static disassembly only: no claims of native detector, patch or device output.
Load same ELF through checkpoint211 VM and print focused annotated instructions.
"""
import json,sys
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"research/photosphere/checkpoint211"))
from native_worker_probe import VM,SHA

def main():
    vm=VM()
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    functions=[("converter",0x3a2020,0x540),("descriptor_sampler",0x3a1f18,0x108),
               ("native_detector_method",0x39f0d8,0x1e0),
               ("gradient_helper",0x39ed48,0x294)]
    out={}
    for name,entry,length in functions:
        dis=list(cs.disasm(bytes(vm.uc.mem_read(entry,length)),entry))
        out[name]=[{"pc":hex(ins.address),"ins":ins.mnemonic+" "+ins.op_str} for ins in dis]
    print("CHECKPOINT240_NATIVE_DISASM_BEGIN")
    print(json.dumps({"sha256":SHA,"functions":out},separators=(",",":")))
    print("CHECKPOINT240_NATIVE_DISASM_END")
    for name,items in out.items():
        print("FUNCTION",name,"instructions",len(items))
        for item in items:
            if name=="converter" or "bl " in item["ins"] or "blr " in item["ins"]:
                print(item["pc"],item["ins"])
if __name__=="__main__":main()
