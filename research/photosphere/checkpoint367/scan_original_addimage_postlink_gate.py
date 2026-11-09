#!/usr/bin/env python3
"""Checkpoint367: decode original AddImage postlink decision region.

Authoritative source code bytes only. Does not infer branch intent from
coincidental register use and does not alter Android runtime state.
"""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START=0x11DCCC
END=0x11DE20
PINS={
    0x11DD64:("cbnz","x8, #0x11e014"),
    0x11DD68:("ldp","x8, x19, [x20, #0xf8]"),
    0x11DD70:("b.eq","#0x11dd90"),
    0x11DD80:("bl","#0x317038"),
    0x11DD84:("tbz","w0, #0, #0x11dd90"),
    0x11DD8C:("cbz","w8, #0x11e014"),
    0x11DD90:("mov","w8, #0x6666"),
    0x11DDFC:("add","x8, sp, #0x1a0"),
    0x11DE00:("blr","x9"),
    0x11DE18:("blr","x9"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    with args.elf.open("rb") as f: assert ELFFile(f)["e_machine"]=="EM_AARCH64"
    ins=list(Cs(CS_ARCH_ARM64,CS_MODE_ARM).disasm(raw[START:END],START))
    assert len(ins)*4==END-START
    by_pc={i.address:i for i in ins}
    for addr,(op,operand) in PINS.items():
        i=by_pc[addr]
        assert (i.mnemonic,i.op_str)==(op,operand),(hex(addr),i.mnemonic,i.op_str)
    instructions=[
        {"pc":hex(i.address),"mnemonic":i.mnemonic,"operands":i.op_str,
         "original_word":raw[i.address:i.address+4].hex()}
        for i in ins
    ]
    decisions=[d for d in instructions if d["mnemonic"].startswith(("b.","cb","tb"))
               or d["mnemonic"] in ("b","bl","blr","br")]
    source_x8=[d for d in instructions if
               any(x in d["operands"] for x in ("x8","w8","[x20, #0xf8]"))]
    report={
        "checkpoint":367,
        "original_elf_sha256":SHA,
        "window":[hex(START),hex(END)],
        "source_instructions_disassembled":len(instructions),
        "source_opcode_pins":len(PINS),
        "original_full_postlink_source_instructions":instructions,
        "original_branch_and_call_instructions":decisions,
        "potential_x8_producer_consumer_instructions":source_x8,
        "conditional_skip_to_0x11e014_at_0x11dd64":True,
        "original_source_real_camera_pose_getter_0x344978_verified_in_checkpoint366":True,
        "natural_original_matcher_to_pair_constructor_still_unverified":True,
        "source_disassembly_not_branch_execution":True,
    }
    if args.output:args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT367_POSTLINK_BRANCH_SOURCE_PASS",len(ins),len(PINS),
          len(decisions),len(source_x8))
if __name__=="__main__":main()
