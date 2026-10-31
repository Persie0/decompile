#!/usr/bin/env python3
"""Disassemble pinned ORIGINAL GCam ARM64 candidate pipeline, no emulated FAST."""
import sys,json
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"research/photosphere/checkpoint211"))
from native_worker_probe import VM,SHA
def main():
 vm=VM();cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 funcs={"detector_wrapper":(0x39f0d8,0x468),
        "fast_threshold_pipeline":(0x39e9dc,0x3cc),
        "fast_selector":(0x3a5cb0,0x4c0),
        "corner_score_helper":(0x39ed48,0x290),
        "radius_nms":(0x3a5324,0x650)}
 out={name:[{"pc":hex(i.address),"op":i.mnemonic+" "+i.op_str}
            for i in cs.disasm(bytes(vm.uc.mem_read(addr,size)),addr)]
      for name,(addr,size) in funcs.items()}
 print("CHECKPOINT241_DISASM_BEGIN")
 print(json.dumps({"sha256":SHA,"instructions":out},separators=(",",":")))
 print("CHECKPOINT241_DISASM_END")
 for name,items in out.items():
  print("FUNCTION",name,"instructions",len(items))
  for item in items:
   if name=="detector_wrapper" or item["op"].startswith(("bl ","blr ")):
    print(item["pc"],item["op"])
if __name__=="__main__":main()
