#!/usr/bin/env python3
"""Inspect FDE and ARM64 graph-scoring and preparation subfunctions.
Static original executable provenance only, no numerical or group execution.
"""
import argparse,hashlib,json,bisect
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={"triplet_score":0x318084,"graph_preparation":0x317b28,"pair_graph":0x3172a4,"alignment_finalizer":0x11e87c}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint335-graph-functions.json"))
    a=p.parse_args()
    raw=a.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    with a.elf.open("rb") as f:
        elf=ELFFile(f)
        fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"])) for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
    starts=[i[0] for i in fdes]
    def owner(pc):
        i=bisect.bisect_right(starts,pc)-1
        return fdes[i] if i>=0 and pc<fdes[i][1] else None
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    results={}
    for name,pc in TARGETS.items():
        span=owner(pc)
        assert span and span[0]==pc,(name,span)
        begin,end=span
        assert end-begin<=0x1800,(name,span)
        ins=list(cs.disasm(raw[begin:end],begin))
        assert len(ins)*4==end-begin,(name,len(ins),span)
        results[name]={"fde":[hex(begin),hex(end)],"instructions":len(ins)}
        print("CHECKPOINT335_FUNC",name,hex(begin),hex(end),len(ins))
        if name in ("triplet_score","graph_preparation"):
            rows=[]
            for i in ins:
                print("CHECKPOINT335_INST",name,hex(i.address),i.mnemonic,i.op_str)
                rows.append({"pc":hex(i.address),"op":i.mnemonic+" "+i.op_str})
            results[name]["asm"]=rows
        else:
            anchors=[(i.address,i.mnemonic+" "+i.op_str) for i in ins if i.mnemonic in ("bl","blr")]
            results[name]["call_anchors"]=[[hex(x),y] for x,y in anchors]
            for x,y in anchors:print("CHECKPOINT335_CALL",name,hex(x),y)
    a.output.write_text(json.dumps({"checkpoint":335,"elf_sha256":SHA,"static_only":True,"functions":results},indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT335_SOURCE_FUNCTION_SCAN_PASS",len(results))
if __name__=="__main__":main()
