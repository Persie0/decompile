#!/usr/bin/env python3
"""Source-only investigation of original nonempty residual vector paths.

The 36-byte row vector begins at pair+0x68 (X29), the 28-byte row vector
at pair+0x50 (X19). Checkpoint351 executed only the empty-vector path;
nonempty branches are NOT emulated here and Ceres is NOT invoked.
"""
import argparse
import hashlib
import json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
BEGIN=0x128D84
END=0x129B10
PIN={
    0x128D84:("ldr","x8, [x21, #0x70]"),
    0x128D88:("ldr","x9, [x29]"),
    0x128D8C:("subs","x8, x8, x9"),
    0x128D90:("b.ne","#0x129a64"),
    0x128D98:("ldr","x28, [x19]"),
    0x128D9C:("ldr","x8, [x21, #0x58]!"),
    0x128DA0:("cmp","x8, x28"),
    0x128DA4:("b.eq","#0x128ed4"),
}
TARGETS={"nested36_nonempty":0x129A64,"nested28_nonempty":0x128DA8}
def main():
    a=argparse.ArgumentParser()
    a.add_argument("elf",type=Path)
    a.add_argument("--output",type=Path)
    x=a.parse_args()
    raw=x.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    with x.elf.open("rb") as f:
        assert ELFFile(f)["e_machine"]=="EM_AARCH64"
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    ins=list(cs.disasm(raw[BEGIN:END],BEGIN))
    assert len(ins)*4==END-BEGIN
    pc={i.address:i for i in ins}
    for at,pin in PIN.items():
        assert (pc[at].mnemonic,pc[at].op_str)==pin,(hex(at),pc[at],pin)
    branches=[];direct_calls=[];row_refs=[];store_ops=[]
    for i in ins:
        record={"pc":hex(i.address),"mnemonic":i.mnemonic,
            "operands":i.op_str,"original_instruction_word":raw[i.address:i.address+4].hex()}
        if i.mnemonic.startswith(("b.","cb","tb")) or i.mnemonic=="b":
            if len(branches)<120:
                branches.append(record)
        if i.mnemonic in ("bl","blr"):
            direct_calls.append(record)
        if any(v in i.op_str for v in ("[x19", "[x29", "[x21", "#0x68", "#0x50", "#0x58", "#0x70")):
            row_refs.append(record)
        if i.mnemonic.startswith(("str","stp","stur")) and len(store_ops)<160:
            store_ops.append(record)
    target_regions={}
    for label,first in TARGETS.items():
        target_regions[label]=[
            {"pc":hex(i.address),"mnemonic":i.mnemonic,
             "operands":i.op_str,
             "original_instruction_word":raw[i.address:i.address+4].hex()}
            for i in ins if first<=i.address<first+0x80
        ]
    report={
        "checkpoint":365,
        "original_elf_sha256":SHA,
        "instruction_window":[hex(BEGIN),hex(END)],
        "instruction_count":len(ins),
        "pins_verified":len(PIN),
        "record_size_bytes":128,
        "nested_28_header_offset":"0x50",
        "nested_36_header_offset":"0x68",
        "original_empty_residual_branch_executed_previously":True,
        "original_nonempty_residual_branches_executed":False,
        "original_model_callback_residual_creators_identified":False,
        "original_ceres_and_device_pixels_verified":False,
        "nonempty_28_branch_pc":"0x128da8",
        "nonempty_36_branch_pc":"0x129a64",
        "nonempty_branch_source_windows":target_regions,
        "direct_and_indirect_calls":direct_calls,
        "branch_instructions":branches,
        "pair_vector_related_loads":row_refs,
        "store_instructions_limited":store_ops,
    }
    if x.output:
        x.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT365_NONEMPTY_RESIDUAL_SOURCE_SCAN_PASS",len(ins),len(PIN),len(direct_calls),len(row_refs))
if __name__=="__main__":
    main()
