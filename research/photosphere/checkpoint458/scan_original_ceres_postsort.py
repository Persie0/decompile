#!/usr/bin/env python3
"""Checkpoint458: checksum-gated source ARM64 Ceres post-sort caller inventory.

Decode original duplicate pointer comparison/cleanup and next 4-pointer
parameter-owner preparation. This is original static evidence, not execution.
"""
import argparse
import hashlib
import json
from pathlib import Path

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile

ELF_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
    "first_postsort_caller":(0x1347b4,0x134878),
    "first_parameter_owner":(0x133bd0,0x133c94),
}
PINS={
    0x1347b4:("bl","#0x3cedb0"),
    0x1347b8:("cbz","x26, #0x1347e4"),
    0x1347cc:("ldp","x10, x11, [x9, #-8]"),
    0x1347dc:("b.ne","#0x1347c4"),
    0x1347e0:("cbnz","x8, #0x134cb8"),
    0x1347ec:("bl","#0x3f1a98"),
    0x1347f0:("b","#0x134804"),
    0x134804:("stp","xzr, xzr, [sp, #0x48]"),
    0x134818:("bl","#0x3f19f4"),
    0x134830:("bl","#0x3fbba0"),
    0x134854:("bl","#0x133bd0"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ELF_SHA,"source original ELF hash differs"
    with args.elf.open("rb") as stream:
        elf=ELFFile(stream)
        assert elf["e_machine"]=="EM_AARCH64"
        segments=[x for x in elf.iter_segments() if x["p_type"]=="PT_LOAD"]
        for a,b in WINDOWS.values():
            assert any(x["p_offset"]<=a and b<=x["p_offset"]+x["p_filesz"]
                       and x["p_vaddr"]==x["p_offset"] for x in segments),hex(a)
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    windows={}
    opcodes={}
    for name,(a,b) in WINDOWS.items():
        instructions=list(cs.disasm(raw[a:b],a))
        assert len(instructions)==(b-a)//4,("decoding gap",name)
        windows[name]=[{"pc":hex(i.address),"mnemonic":i.mnemonic,
                       "operands":i.op_str,"opcode_le_hex":raw[i.address:i.address+4].hex()}
                       for i in instructions]
        opcodes.update({i.address:(i.mnemonic,i.op_str) for i in instructions})
    for pc,expected in PINS.items():
        assert opcodes[pc]==expected,(hex(pc),expected,opcodes[pc])
    transfers=[x for x in windows["first_postsort_caller"]
               if x["mnemonic"] in ("bl","br","blr","b","cbz","cbnz","ret","tbz","tbnz")
               or x["mnemonic"].startswith("b.")]
    result={
        "checkpoint":458,
        "original_elf_sha256":ELF_SHA,
        "original_source_postsort_opcode_pins_verified":True,
        "original_source_postsort_executed":False,
        "original_source_first_parameter_lookup_executed":False,
        "original_binary_imported_allocator_free_semantics_unverified":True,
        "windows":windows,
        "transfers":transfers,
    }
    if args.output:
        args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n",
                               encoding="utf-8")
    print("CHECKPOINT458_SOURCE_POSTSORT="+json.dumps({
        "checkpoint":458,"source_pins_verified":True,
        "caller":windows["first_postsort_caller"],
        "first_parameter_lookup_target":"0x133bd0",
        "postsort_executed":False,
    },separators=(",",":")))
if __name__=="__main__":
    main()
