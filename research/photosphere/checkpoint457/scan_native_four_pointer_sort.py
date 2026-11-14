#!/usr/bin/env python3
"""Checkpoint457: source-original GCam Ceres four-pointer sort disassembly.

Strict SHA/ELF gated; decodes instruction windows and outgoing control transfers
without claiming source execution, complete CFG, or sorting equivalence.
"""
import argparse
import hashlib
import json
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

ELF_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS = {
    "sort_dispatch":(0x3cedb0,0x3cee80),
    "four_element_sort":(0x3cf080,0x3cf310),
    "sort_surrounding":(0x3cee80,0x3cf080),
    "sort_tail":(0x3cf310,0x3cf510),
    "original_ceres_caller":(0x1347a0,0x134848),
}
PINS = {
    0x1347b4:("bl","#0x3cedb0"),
    0x3cedec:("asr","x8, x9, #3"),
    0x3cedf0:("cmp","x8, #5"),
    0x3cedf4:("b.ls","#0x3cf080"),
    0x1347b8:("cbz","x26, #0x1347e4"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ELF_SHA, "source ELF SHA mismatch"
    with args.elf.open("rb") as stream:
        elf=ELFFile(stream)
        assert elf["e_machine"]=="EM_AARCH64"
        loads=[s for s in elf.iter_segments() if s["p_type"]=="PT_LOAD"]
        for lo,hi in WINDOWS.values():
            assert any(s["p_offset"]<=lo and hi<=s["p_offset"]+s["p_filesz"]
                       and s["p_vaddr"]==s["p_offset"] for s in loads),hex(lo)
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    opcodes={}
    windows={}
    for name,(lo,hi) in WINDOWS.items():
        instructions=list(cs.disasm(raw[lo:hi],lo))
        assert len(instructions)==(hi-lo)//4,("decode discontinuity",name)
        windows[name]=[{"pc":hex(i.address),"mnemonic":i.mnemonic,
                        "operands":i.op_str,"hex":raw[i.address:i.address+4].hex()}
                       for i in instructions]
        opcodes.update({i.address:(i.mnemonic,i.op_str) for i in instructions})
    for pc,pin in PINS.items():
        assert opcodes[pc]==pin,(hex(pc),pin,opcodes[pc])
    transfers=[row for key in ("sort_dispatch","four_element_sort","sort_surrounding","sort_tail")
               for row in windows[key] if row["mnemonic"] in (
                   "b","bl","br","blr","cbz","cbnz","tbz","tbnz","ret")
               or row["mnemonic"].startswith("b.")]
    jump_table = list(raw[0x917f4:0x917f4 + 6])
    jump_targets = [hex(0x3cf098 + byte * 4) for byte in jump_table]
    assert jump_targets == ["0x3cf2f0","0x3cf2f0","0x3cf098","0x3cf0b8","0x3cf0e0","0x3cf130"], ("source sort jump-table byte map",jump_targets)
    result={"checkpoint":457,"elf_sha256":ELF_SHA,"source_opcode_pins_verified":True,
            "sort_dispatch_original_rodata_jump_table_bytes":jump_table,
            "sort_dispatch_original_rodata_jump_targets":jump_targets,
            "source_four_element_sort_executed":False,
            "source_function_bounds_not_assumed":True,
            "windows":windows,"transfers":transfers}
    if args.output:
        args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print("CHECKPOINT457_SOURCE_FOUR_SORT_SCAN="+json.dumps({
        "source_pins_verified":True,
        "sort_jump_targets":jump_targets,
        "sort_dispatch":windows["sort_dispatch"],
        "four_sort_window":windows["four_element_sort"],
        "sort_transfers":transfers,
        "execution_claim":False},separators=(",",":")))
if __name__=="__main__":
    main()
