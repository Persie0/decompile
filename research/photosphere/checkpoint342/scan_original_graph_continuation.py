#!/usr/bin/env python3
"""Checkpoint342: checksum-pinned *static* original graph transfer/loop source scan.

Only disassembly. Does NOT execute parent, claim grouping or native parity.
"""
import argparse, hashlib, json
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
RANGES={
 "parent_enter":(0x3172a4,0x3173c8),
 "candidate_to_pair_transfer":(0x317574,0x3177c4),
 "cohort_and_mark_continuation":(0x3177c4,0x317b28),
}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint342-static.json"))
    args=p.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    report={"checkpoint":342,"original_sha256":SHA,"static_only":True,
            "source_original_complete_graph_executed":False,"ranges":{}}
    for name,(a,b) in RANGES.items():
        lines=[]
        for ins in cs.disasm(raw[a:b],a):
            lines.append({"pc":hex(ins.address),"mnemonic":ins.mnemonic,
                          "operands":ins.op_str,"opcode":ins.bytes.hex()})
        assert len(lines)==(b-a)//4,(name,len(lines))
        report["ranges"][name]=lines
        print("CHECKPOINT342_RANGE",name,hex(a),hex(b),len(lines))
        for row in lines:
            # The entire source region, including original branch cleanup and loops.
            print("CHECKPOINT342_ASM",name,row["pc"],row["mnemonic"],row["operands"])
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT342_DISASM_PASS",sum(map(len,report["ranges"].values())))

if __name__=="__main__":
    main()
