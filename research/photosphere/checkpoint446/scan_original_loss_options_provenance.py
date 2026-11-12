#!/usr/bin/env python3
"""Checkpoint446: original GCam ARM64 loss-options producer/consumer disassembly.

Static evidence only. Never equate the separately test-injected W0 selector
from checkpoint445 with a naturally executed source options frame.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
    "source_original_finalizer_options_init":(0x11ed48,0x11ed9c),
    "source_original_adjuster_prologue":(0x1287c0,0x128880),
    "source_original_line_loss_call":(0x128bdc,0x128c08),
    "source_original_point_loss_call":(0x128e1c,0x128e50),
}
RODATA={"source_original_match_loss_selector_word":0x619f0,
        "source_original_iter_sensor_words":0x61b50}
def main():
    a=argparse.ArgumentParser()
    a.add_argument("elf",type=Path)
    a.add_argument("--output",type=Path)
    args=a.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    with args.elf.open("rb") as f:
        assert ELFFile(f)["e_machine"]=="EM_AARCH64"
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    result={"checkpoint":446,"original_elf_sha256":SHA,
            "source_original_options_prologue_executed":False,
            "source_original_full_solver_executed":False}
    for k,(start,end) in WINDOWS.items():
        ins=list(cs.disasm(raw[start:end],start))
        assert len(ins)==(end-start)//4,("invalid original source decode",k)
        result[k]=[{"pc":hex(i.address),"mnemonic":i.mnemonic,
                    "operands":i.op_str,
                    "original_opcode_le_hex":raw[i.address:i.address+4].hex()}
                   for i in ins]
    result["original_rodata"]={
        k:{"pc":hex(v),"u32_words":list(struct.unpack("<4I",raw[v:v+16])),
           "bytes16_hex":raw[v:v+16].hex()}
        for k,v in RODATA.items()
    }
    assert result["original_rodata"]["source_original_match_loss_selector_word"]["u32_words"][0]==1
    point={int(x["pc"],16):x for x in result["source_original_point_loss_call"]}
    assert (point[0x128e40]["mnemonic"],point[0x128e40]["operands"])==(
        "bl","#0x129e80")
    print("CHECKPOINT446_ORIGINAL_OPTIONS_SCAN",json.dumps({
        "rodata_match_selector":result["original_rodata"][
            "source_original_match_loss_selector_word"],
        "source_finalizer_options_init":result["source_original_finalizer_options_init"],
        "source_adjuster_prologue":result["source_original_adjuster_prologue"],
        "source_first_line_loss":result["source_original_line_loss_call"],
        "source_first_point_loss":result["source_original_point_loss_call"],
    },separators=(",",":")))
    if args.output:
        args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
    main()
