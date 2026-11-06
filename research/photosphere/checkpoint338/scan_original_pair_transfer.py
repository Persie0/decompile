#!/usr/bin/env python3
"""Checkpoint338: resolve original estimator→FOV pair transfer helper.

Static source disassembly of original Google Camera 8.8.225 ARM64
finalization and camera update transfer callsites, 0x124098 and the
adjacent helper methods 0x124880 and 0x12512c. Resolve FDEs and
original instruction bytes. No execution or copy parity claimed.
"""
import argparse,bisect,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={
    "original_fov_finalize":(0x11e87c,[(0x11ebd4,0x11ec24)]),
    "original_camera_update":(0x11ec84,[(0x11ee40,0x11ee94)]),
    "source_to_fov_transfer":(0x124098,[]),
    "source_transfer_followup":(0x124880,[]),
    "source_transfer_aux":(0x12512c,[]),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint338-transfer-source-map.json"))
    a=p.parse_args()
    b=a.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    with a.elf.open("rb") as f:
        e=ELFFile(f)
        frames=sorted((int(r["initial_location"]),int(r["initial_location"])+int(r["address_range"])) for r in e.get_dwarf_info().EH_CFI_entries() if isinstance(r,FDE))
    starts=[s for s,e in frames]
    def owner(pc):
        i=bisect.bisect_right(starts,pc)-1
        return frames[i] if i>=0 and pc<frames[i][1] else None
    dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x11ec00:("ldr","x21, [x19, #0x270]"),
        0x11ec04:("add","x0, x21, #0x48"),
        0x11ec10:("ldp","x1, x2, [x19, #0xf8]"),
        0x11ec14:("bl","#0x124098"),
        0x11ee4c:("ldr","x22, [x19, #0x270]"),
        0x11ee54:("add","x0, x22, #0x48"),
        0x11ee60:("ldp","x1, x2, [x19, #0xf8]"),
        0x11ee64:("bl","#0x124098"),
    }
    for pc,exp in pins.items():
        i=list(dis.disasm(b[pc:pc+4],pc))
        assert len(i)==1 and (i[0].mnemonic,i[0].op_str)==exp,(hex(pc),exp,i)
    report={"checkpoint":338,"elf_sha256":SHA,"opcode_pins":len(pins),
            "original_source_disassembly_only":True,
            "original_transfer_call_executed":False,
            "functions":[]}
    for name,(pc,windows) in TARGETS.items():
        span=owner(pc)
        assert span and span[1]-span[0]<0x18000,(name,span)
        if not windows:
            windows=[span]
        ins=list(dis.disasm(b[span[0]:span[1]],span[0]))
        assert len(ins)*4==span[1]-span[0]
        selected=[i for i in ins if any(begin<=i.address<end for begin,end in windows)]
        calls=[(hex(i.address),i.op_str) for i in ins if i.mnemonic in ("bl","blr")]
        report["functions"].append({
            "name":name,"requested_pc":hex(pc),
            "original_fde":[hex(x) for x in span],
            "instruction_count":len(ins),
            "calls":calls,
            "selected_source_instructions":[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str,"opcode_word":b[i.address:i.address+4].hex()} for i in selected],
        })
        print("CHECKPOINT338_FDE",name,*map(hex,span),len(ins),"selected",len(selected))
        for i in selected:
            print("CHECKPOINT338_INST",name,hex(i.address),i.mnemonic,i.op_str)
    a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT338_ORIGINAL_TRANSFER_MAP_PASS",len(report["functions"]),len(pins))
if __name__=="__main__":main()
