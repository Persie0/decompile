#!/usr/bin/env python3
"""Checkpoint285: source-backed original session caller and receiver tracing.

Disassembles original GCam 8.8.225 ARM64 function bodies around
candidate +0x70 indirect calls. Captures real upstream assignments
to X0 and X20/X21/X25, including the SessionImpl +0x48 estimator field.
No runtime vptr, BLR target, or session-stage behavior is invented.
"""
import hashlib
import json
import sys
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile

ORIGINAL_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
    "session_finish_or_finalize_candidate_11b950":(0x11b7e0,0x11ba70),
    "session_align_one_image_candidate_11bed0":(0x11be38,0x11bf20),
    "candidate_322280":(0x3221d0,0x3222e0),
    "candidate_323bf8":(0x323ba0,0x323c40),
    "other_candidate_0f1ebc":(0xf1e40,0xf1f30),
}
CALLS=[
    ("session_candidate_one","0x11b950","0x11b954"),
    ("session_candidate_two","0x11bed0","0x11bed4"),
    ("candidate_322280","0x322280","0x322284"),
    ("candidate_323bf8","0x323bf8","0x323bfc"),
    ("other_candidate_0f1ebc","0xf1ebc","0xf1ec0"),
]
def main():
    file=Path(sys.argv[1] if len(sys.argv)>1 else "original.so")
    raw=file.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ORIGINAL_SHA
    dec=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    results={}
    for name,(start,end) in WINDOWS.items():
        insns=[{"pc":hex(ins.address),"instruction":ins.mnemonic+" "+ins.op_str}
               for ins in dec.disasm(raw[start:end],start)]
        assert insns and insns[0]["pc"]==hex(start)
        results[name]={"start":hex(start),"end":hex(end),"original_instruction_count":len(insns),"original_instructions":insns}
        print("CHECKPOINT285_ORIGINAL_WINDOW",name,hex(start),hex(end),
              len(insns),flush=True)
        for x in insns:
            print("CHECKPOINT285_ORIGINAL_CODE",name,x["pc"],x["instruction"],flush=True)
    indexed={x["pc"]:x["instruction"] for win in results.values() for x in win["original_instructions"]}
    for name,load,call in CALLS:
        assert load in indexed and call in indexed, (name,load,call)
        assert indexed[call].startswith("blr "), (name,indexed[call])
        assert "#0x70" in indexed[load], (name,indexed[load])
    # Original two session candidate sequences observed in prior
    # checkpoint283: x0 comes from a virtual return at 11b940, versus
    # x0 from field +0x58 at 11bec0.
    assert indexed["0x11be4c"]=="mov x20, x0"
    assert indexed["0x11bed8"]=="ldr x0, [x20, #0x48]"
    assert indexed["0x11b918"]=="ldr x0, [x21, #0x48]"
    assert indexed["0x11b948"]=="mov x25, x0"
    assert indexed["0x11b940"]=="blr x8",indexed.get("0x11b940")
    assert indexed["0x11bed0"].startswith("ldr x8, [x9, #0x70]")
    assert indexed["0x11bec0"]=="ldr x0, [x20, #0x58]"
    assert indexed["0x11b950"]=="ldr x8, [x8, #0x70]"
    assert indexed["0x32227c"]=="mov w1, w23"
    assert indexed["0x323bec"]=="mov w1, w2"
    report={
        "original_elf_sha256":ORIGINAL_SHA,
        "windows":results,
        "two_session_nearby_candidates":{
            "0x11b950":{
                "original_indirect_blr":"0x11b954",
                "original_estimator_field_load":"0x11b918: ldr x0, [x21,#0x48]",
                "intervening_native_virtual_call":"0x11b940: blr x8",
                "original_receiver_x0_most_recent_source":"return of native virtual BLR at 0x11b940",
                "direct_estimator_field_load_into_receiver":False,
                "is_estimator_receiver_proven":False
            },
            "0x11bed0":{
                "original_indirect_blr":"0x11bed4",
                "original_receiver_x0_load_pc":"0x11bec0",
                "original_receiver_x0_field_displacement_hex":"0x58",
                "original_session_function_entry":"0x11be38",
                "original_x20_session_receiver_setup":"0x11be4c: mov x20,x0",
                "original_separate_estimator_field_load":"0x11bed8: ldr x0,[x20,#0x48]",
                "original_session_estimator_known_field_displacement_hex":"0x48",
                "receiver_is_direct_estimator_field_load":False,
                "actual_receiver_vptr_unverified":True
            }
        },
        "actual_original_call_target_proven":False,
        "actual_estimator_receiver_vptr_proven":False
    }
    Path("checkpoint285-original-receiver-context.json").write_text(json.dumps(report,indent=2)+"\n")
    print("CHECKPOINT285_ORIGINAL_RECEIVER_CONTEXT_PASSED",flush=True)

if __name__=="__main__":
    main()
