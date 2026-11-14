#!/usr/bin/env python3
"""Original GCam ARM64 Ceres pointer-sort function inventory for next frontier.

Static source-opcode evidence only. No direct function boundary or
underlying Android Bionic behavior is assumed from a bounded scan.
"""
import argparse
import hashlib
import json
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

ELF_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS = {
    "caller_scratch_and_sort": (0x134780, 0x134860),
    "sort_target_prefix": (0x3cedb0, 0x3cefb0),
    "parameter_owner_prefix": (0x133bd0, 0x133d00),
}
PINS = {
    0x13478c: ("bl", "#0x3f19f4"),
    0x1347a0: ("bl", "#0x3fbb60"),
    0x1347b4: ("bl", "#0x3cedb0"),
    0x134854: ("bl", "#0x133bd0"),
}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("elf",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ELF_SHA
    with args.elf.open("rb") as stream:
        elf=ELFFile(stream)
        assert elf["e_machine"]=="EM_AARCH64"
        loads=[x for x in elf.iter_segments() if x["p_type"]=="PT_LOAD"]
        for a,b in WINDOWS.values():
            assert any(s["p_offset"]<=a and b<=s["p_offset"]+s["p_filesz"]
                       and s["p_vaddr"]==s["p_offset"] for s in loads),hex(a)
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    windows={}; opcodes={}
    for name,(a,b) in WINDOWS.items():
        rows=list(cs.disasm(raw[a:b],a))
        assert len(rows)==(b-a)//4,("decode gap",name)
        windows[name]=[{"pc":hex(i.address),"mnemonic":i.mnemonic,
                        "operands":i.op_str,"opcode_le_hex":raw[i.address:i.address+4].hex()}
                       for i in rows]
        opcodes.update({i.address:(i.mnemonic,i.op_str) for i in rows})
    for pc,want in PINS.items():
        assert opcodes[pc]==want,(hex(pc),opcodes[pc])
    transfers=[row for row in windows["sort_target_prefix"]
               if row["mnemonic"] in ("bl","blr","br","b","cbz","cbnz",
                                        "tbz","tbnz","ret")
               or row["mnemonic"].startswith("b.")]
    result={
        "checkpoint":456,
        "original_elf_sha256":ELF_SHA,
        "original_sort_callsite_pc":"0x1347b4",
        "original_sort_callee_pc":"0x3cedb0",
        "first_parameter_lookup_callsite_pc":"0x134854",
        "first_parameter_lookup_target_pc":"0x133bd0",
        "source_opcode_pins_verified":True,
        "source_native_sort_executed":False,
        "source_native_ceres_parameter_lookup_executed":False,
        "bounded_scan_not_complete_function_reachability":True,
        "windows":windows,
        "sort_prefix_transfers":transfers,
    }
    print("CHECKPOINT456_ORIGINAL_SORT_PREFIX="+json.dumps({
        "checkpoint":456,"sort_prefix":windows["sort_target_prefix"][:48],
        "sort_transfers":transfers,
        "sort_executed":False,
    },separators=(",",":")))
    if args.output:
        args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
