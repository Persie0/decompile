#!/usr/bin/env python3
"""Checkpoint431: locate potential original matcher/point-owner pair.status writes.

Pinned original ARM64 ELF source disassembly only. Do NOT mistake a memory
store at offset +0x40 for a proved write to a particular live pair owner:
receiver provenance and actual execution would still be needed.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={
    "original_matcher_highlevel":0x120600,
    "native_point_row_append":0x122384,
    "original_pair_constructor":0x316e24,
    "outer_estimator_addimage":0x11d570,
}
EXPECTED_PINS={
    0x11db88:("bl","#0x120600"),
    0x120914:("bl","#0x30f860"),
}

def inspect(original_elf:Path):
    data=original_elf.read_bytes()
    assert hashlib.sha256(data).hexdigest()==SHA
    with original_elf.open("rb") as fh:
        elf=ELFFile(fh)
        fdes=sorted((int(x["initial_location"]),
                     int(x["initial_location"])+int(x["address_range"]))
                     for x in elf.get_dwarf_info().EH_CFI_entries()
                     if isinstance(x,FDE))
        starts=[a for a,b in fdes]
        segs=[(int(x["p_vaddr"]),int(x["p_vaddr"])+int(x["p_filesz"]),
               int(x["p_offset"])) for x in elf.iter_segments()
              if x["p_type"]=="PT_LOAD" and x["p_flags"] & 1]
    md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def owner(pc):
        i=bisect.bisect_right(starts,pc)-1
        assert i>=0 and fdes[i][0]<=pc<fdes[i][1],("missing unwind owner",hex(pc))
        return fdes[i]
    def decode(begin,end):
        assert begin<end and (end-begin)%4==0
        segment=next(((a,b,off) for a,b,off in segs if a<=begin and end<=b),None)
        assert segment is not None,("source code missing",hex(begin),hex(end))
        start=segment[2]+begin-segment[0]
        raw=data[start:start+end-begin]
        out=list(md.disasm(raw,begin))
        assert len(out)==(end-begin)//4
        assert all(x.address==begin+4*i for i,x in enumerate(out))
        return out
    pins=[]
    for pc,(op,arg) in EXPECTED_PINS.items():
        i=decode(pc,pc+4)[0]
        assert (i.mnemonic,i.op_str)==(op,arg),(
            "original static control point changed",hex(pc),i.mnemonic,i.op_str)
        pins.append({"pc":hex(pc),"original_instruction":i.mnemonic+" "+i.op_str})

    regions=[]
    for name,pc in TARGETS.items():
        begin,end=owner(pc)
        assert begin==pc and 0<end-begin<=0x9000,(
            "source original function entry drift",name,hex(begin),hex(end))
        inst=decode(begin,end)
        stores=[]
        for j,i in enumerate(inst):
            if not i.mnemonic.startswith(("str","stur","stp","stnp")):
                continue
            if not re.search(r"\[x\d+, #0x40\]",i.op_str):
                continue
            context=inst[max(0,j-5):min(len(inst),j+6)]
            stores.append({
                "source_pc":hex(i.address),
                "source_instruction":i.mnemonic+" "+i.op_str,
                "source_nearby_instructions":[{
                    "pc":hex(z.address),
                    "instruction":z.mnemonic+" "+z.op_str
                } for z in context],
                "store_targets_particular_live_pair_owner_proven":False,
            })
        calls=[{"source_pc":hex(i.address),
                "source_direct_callee":i.op_str}
               for i in inst if i.mnemonic=="bl" and (
                   "#0x122384" in i.op_str or
                   "#0x316e24" in i.op_str or
                   "#0x30f860" in i.op_str)]
        regions.append({
            "native_role":name,
            "source_original_fde":[hex(begin),hex(end)],
            "source_original_instruction_count":len(inst),
            "source_status_offset_0x40_store_candidates":stores,
            "source_selected_matcher_related_calls":calls,
        })
    return {
        "checkpoint":431,
        "source_original_elf_sha256":SHA,
        "source_exact_opcode_pins":pins,
        "source_function_scans":regions,
        "source_original_matcher_success_status_at_return_u32":0,
        "source_original_status_at_return_observed_in_checkpoint430":True,
        "source_original_status_writer_exact_receiver_proven":False,
        "source_original_status_zero_transition_executed_here":False,
        "original_ceres_executed":False,
        "original_device_pixel_parity":False,
    }

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("original_elf",type=Path)
    ap.add_argument("--out",type=Path,default=Path("checkpoint431-native-status-writer-map.json"))
    ap.add_argument("--source-pairs",type=Path,required=True,
                    help="verified original fourth-image status receipt from checkpoint430")
    a=ap.parse_args()
    pairs=json.loads(a.source_pairs.read_text())
    assert pairs["original_source_elf_sha256"]==SHA
    assert pairs["source_previous_original_four_image_run"]==43046378909
    assert [(p["original_source_pair_indices"],p["source_original_status_u32"],
             p["source_original_point_row_count"]) for p in
            pairs["original_accepted_pair_records"]]==[
                ([0,3],0,11),([2,3],0,19)]
    assert all(p["native_solver_original_predicate_eligible"]
               for p in pairs["original_accepted_pair_records"])
    report=inspect(a.original_elf)
    a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT431_ORIGINAL_NATIVE_STATUS_STORE_MAP_PASS",json.dumps({
        "source_original_elf_sha256":report["source_original_elf_sha256"],
        "regions":[{
            "name":r["native_role"],"instructions":r["source_original_instruction_count"],
            "candidate_pcs":[x["source_pc"] for x in r["source_status_offset_0x40_store_candidates"]],
            "related_calls":r["source_selected_matcher_related_calls"],
        } for r in report["source_function_scans"]],
        "original_status_writer_receiver_proven":False,
    },sort_keys=True))
