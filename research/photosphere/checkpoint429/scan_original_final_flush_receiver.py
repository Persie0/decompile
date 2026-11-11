#!/usr/bin/env python3
"""Inspect original SessionImpl final/flush virtual receiver at 0x11b7bc.

Original source ELF, Capstone only. Do not execute original native solver.
"""
from __future__ import annotations
import argparse,hashlib,json,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile

ELF_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
BEGIN=0x11b5f4
END=0x11b7c0

def inspect(path:Path):
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==ELF_SHA
    with path.open("rb") as fh:
        elf=ELFFile(fh)
        segment=next((s for s in elf.iter_segments()
             if s["p_type"]=="PT_LOAD" and s["p_flags"] & 1 and
             int(s["p_vaddr"])<=BEGIN and
             END<=int(s["p_vaddr"])+int(s["p_filesz"])),None)
        assert segment is not None,"original ARM64 flush executable span missing"
        offset=int(segment["p_offset"])+BEGIN-int(segment["p_vaddr"])
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    dis=list(cs.disasm(data[offset:offset+END-BEGIN],BEGIN))
    assert len(dis)==(END-BEGIN)//4
    assert all(ins.address==BEGIN+i*4 for i,ins in enumerate(dis))
    known={ins.address:ins for ins in dis}
    def pin(pc,mnemonic,op):
        ins=known[pc]
        assert ins.mnemonic==mnemonic and ins.op_str==op,(
            "original receiver opcode changed",hex(pc),ins.mnemonic,ins.op_str)
    pin(0x11b7b4,"ldr","x8, [x0]")
    pin(0x11b7b8,"ldr","x8, [x8, #0x40]")
    pin(0x11b7bc,"blr","x8")
    entries=[{"pc":hex(i.address),"mnemonic":i.mnemonic,
              "operands":i.op_str} for i in dis]
    x0_candidates=[]
    for i,x in enumerate(dis):
        if x.address>=0x11b7b4:break
        if re.match(r"^(x0|w0)(?:,|$)",x.op_str) or (
            x.mnemonic in ("ldp","ldnp") and re.match(r"^(x0|w0),",x.op_str)):
            x0_candidates.append({"source_pc":hex(x.address),
                "native_instruction":x.mnemonic+" "+x.op_str,
                "preceding_original_instructions":[{"pc":hex(y.address),
                    "instruction":y.mnemonic+" "+y.op_str}
                    for y in dis[max(0,i-3):i]]})
    local=[x for x in entries if x["pc"] in {
         hex(pc) for pc in range(0x11b740,END,4)}]
    return {
       "checkpoint":429,
       "original_elf_sha256":ELF_SHA,
       "original_session_flush_entry":hex(BEGIN),
       "original_static_window":[hex(BEGIN),hex(END)],
       "original_finalizer_indirect_call_pc":"0x11b7bc",
       "original_vtable_source_x0_pc":"0x11b7b4",
       "original_vtable_offset_0x40_pc":"0x11b7b8",
       "source_original_local_instruction_window":local,
       "source_original_receiver_candidate_writes":x0_candidates,
       "original_source_instruction_count":len(entries),
       "original_native_session_or_ceres_executed":False,
    }

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("elf",type=Path)
    ap.add_argument("--out",type=Path,default=Path("checkpoint429-original-flush-receiver.json"))
    arg=ap.parse_args()
    result=inspect(arg.elf)
    arg.out.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT429_ORIGINAL_FINAL_RECEIVER_CONTEXT",json.dumps(
        result["source_original_local_instruction_window"],separators=(",",":")))
    print("CHECKPOINT429_ORIGINAL_FINAL_RECEIVER_X0_WRITES",json.dumps(
        result["source_original_receiver_candidate_writes"],separators=(",",":")))
    print("CHECKPOINT429_ORIGINAL_SOURCE_RECEIVER_SCAN_PASS",json.dumps({
        "opcodes":result["original_source_instruction_count"],
        "source_callsite":result["original_finalizer_indirect_call_pc"],
        "x0_candidate_writes":len(result["source_original_receiver_candidate_writes"]),
        "original_elf_sha256":result["original_elf_sha256"]
    },sort_keys=True))
