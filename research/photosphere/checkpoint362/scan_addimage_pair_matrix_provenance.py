#!/usr/bin/env python3
"""Checkpoint362: original ARM64 AddImage matrix source/callsite investigation.

This is STATIC evidence only. Do not equate the robust RANSAC output matrix
with the two camera poses at SP+0x1a0 and SP+0x170 without an original
instruction-level def-use proof. Find possible stack writers, direct calls,
and original producer ABI. Outputs a compact, searchable source-only report.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOW_START=0x11DB70
WINDOW_END=0x11DE4C
PINS={
    0x11DB88:("bl","#0x120600"),
    0x11DB8C:("tbz","w0, #0, #0x11dbb8"),
    0x11DE20:("add","x0, sp, #0xf0"),
    0x11DE24:("add","x3, sp, #0x1a0"),
    0x11DE28:("add","x4, sp, #0x170"),
    0x11DE34:("bl","#0x316e24"),
    0x11DE44:("str","w8, [sp, #0x130]"),
    0x11DE48:("bl","#0x3171cc"),
}
STACK_MATRIX_WINDOWS=[(0x170,0x170+36),(0x1A0,0x1A0+36)]
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("elf",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    with args.elf.open("rb") as fd:
        elf=ELFFile(fd)
        assert elf["e_machine"]=="EM_AARCH64"
    dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    ins=list(dis.disasm(raw[WINDOW_START:WINDOW_END],WINDOW_START))
    assert len(ins)*4==WINDOW_END-WINDOW_START
    exact={i.address:i for i in ins}
    for pc,want in PINS.items():
        got=exact[pc]
        assert (got.mnemonic,got.op_str)==want,(hex(pc),got.mnemonic,got.op_str,want)
    calls=[]
    stack_mentions=[]
    for i in ins:
        if i.mnemonic in ("bl","blr","br"):
            calls.append({"pc":hex(i.address),"op":i.mnemonic,
                "operand":i.op_str,"word":raw[i.address:i.address+4].hex()})
        if "sp" in i.op_str.lower():
            # Record ALL SP-relative references. Do not assume an ldr/str
            # outside a matrix region is irrelevant to aliasing.
            stack_mentions.append({"pc":hex(i.address),"op":i.mnemonic,
                "operand":i.op_str,"word":raw[i.address:i.address+4].hex()})
    # Explicitly capture the complete producer-adjacent sequence. This
    # allows a later experiment to track the register and stack SSA state
    # across real matcher return, pair construction and owner append.
    producer=[{"pc":hex(i.address),"op":i.mnemonic,
        "operand":i.op_str,"word":raw[i.address:i.address+4].hex()}
        for i in ins if i.address>=0x11DD60]
    report={
        "checkpoint":362,
        "original_elf_sha256":SHA,
        "original_window":[hex(WINDOW_START),hex(WINDOW_END)],
        "original_instruction_count":len(ins),
        "source_opcode_pins":len(PINS),
        "direct_and_indirect_calls":calls,
        "all_sp_relative_references":stack_mentions,
        "producer_adjacent_instructions":producer,
        "matrix_abi_stack_windows":[{"begin":hex(a),"end":hex(b)}
            for a,b in STACK_MATRIX_WINDOWS],
        "real_matcher_native_path_previously_verified":True,
        "real_pair_creator_native_path_previously_verified":True,
        "same_vm_natural_matcher_to_pair_creator_executed":False,
        "pair_matrices_proven_to_be_robust_refit_output":False,
        "purpose":"Enumerate source instructions for subsequent dynamic SSA/provenance tracing; no inference from only sharing matrix shape.",
    }
    if args.output:
        args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT362_SOURCE_PAIR_MATRIX_PROVENANCE_SCAN_PASS",
        len(ins),len(PINS),len(calls),len(stack_mentions))
    return report
if __name__=="__main__":
    main()
