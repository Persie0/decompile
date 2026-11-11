#!/usr/bin/env python3
"""Source-original GCam final-session dispatch to global-focal optimizer.

Static source ELF only. Does not execute original Ceres, finalization, JNI,
camera callbacks, or original device capture. No proprietary bytes in JSON.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from elftools.dwarf.callframe import FDE

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
SESSION_FLUSH=0x11b5f4
ESTIMATOR_VPTR=0x3fdca0
ESTIMATOR_FINAL_SLOT=0x40
ESTIMATOR_FINAL=0x11e87c
OPTIMIZER_WRAPPER=0x122fcc
GLOBAL_ADJUSTER_VPTR=0x3fdf88
GLOBAL_ADJUSTER_METHOD=0x1287c0

def inspect(path:Path):
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==SHA,"wrong original ELF"
    with path.open("rb") as fd:
        elf=ELFFile(fd)
        fdes=sorted((int(x["initial_location"]),
             int(x["initial_location"])+int(x["address_range"]))
             for x in elf.get_dwarf_info().EH_CFI_entries() if isinstance(x,FDE))
        fde_starts=[x[0] for x in fdes]
        segments=[(int(x["p_vaddr"]),int(x["p_vaddr"])+int(x["p_filesz"]),
                   int(x["p_offset"])) for x in elf.iter_segments()
                  if x["p_type"]=="PT_LOAD" and x["p_flags"] & 1]
        relocs={}
        for section in elf.iter_sections():
            if isinstance(section,RelocationSection):
                for rel in section.iter_relocations():
                    if rel.is_RELA() and int(rel["r_info_type"])==1027:
                        relocs[int(rel["r_offset"])]=int(rel["r_addend"])
    def owner(pc):
        i=bisect.bisect_right(fde_starts,pc)-1
        assert i>=0 and fdes[i][0]<=pc<fdes[i][1],("no original FDE",hex(pc))
        return fdes[i]
    md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(lo,hi):
        seg=next(((a,b,off) for a,b,off in segments if a<=lo and hi<=b),None)
        assert seg is not None,("not in source executable segment",hex(lo),hex(hi))
        raw=data[seg[2]+lo-seg[0]:seg[2]+hi-seg[0]]
        inst=list(md.disasm(raw,lo))
        assert len(inst)==(hi-lo)//4
        assert all(inst[i].address==lo+i*4 for i in range(len(inst)))
        return inst
    def pin(pc,mnemonic,operand):
        ins=decode(pc,pc+4)[0]
        assert ins.mnemonic==mnemonic and operand in ins.op_str,(
             "source opcode drift",hex(pc),ins.mnemonic,ins.op_str)
        return {"pc":hex(pc),"mnemonic":ins.mnemonic,"operands":ins.op_str}

    estslot=ESTIMATOR_VPTR+ESTIMATOR_FINAL_SLOT
    assert relocs.get(estslot)==ESTIMATOR_FINAL,("estimator final vtable",relocs.get(estslot))
    adjuster_slot=GLOBAL_ADJUSTER_VPTR+0x18
    assert relocs.get(adjuster_slot)==GLOBAL_ADJUSTER_METHOD,(
        "original concrete adjuster",relocs.get(adjuster_slot))
    session_slots=[{"original_slot_va":hex(slot),"source_method":hex(target),
        "session_vptr_if_slot_0x38":hex(slot-0x38)}
        for slot,target in sorted(relocs.items())
        if 0x3fdb00<=slot<0x3fdbc0 and target==SESSION_FLUSH]
    assert len(session_slots)==1,("original SessionImpl flush relocation",session_slots)

    flush_lo,flush_hi=owner(SESSION_FLUSH)
    assert flush_lo==SESSION_FLUSH and flush_hi-flush_lo<0x3000
    final_lo,final_hi=owner(ESTIMATOR_FINAL)
    assert final_lo==ESTIMATOR_FINAL and final_hi-final_lo<0x3000
    wrapped_lo,wrapped_hi=owner(OPTIMIZER_WRAPPER)
    assert wrapped_lo==OPTIMIZER_WRAPPER
    adjust_lo,adjust_hi=owner(GLOBAL_ADJUSTER_METHOD)
    assert adjust_lo==GLOBAL_ADJUSTER_METHOD
    ins=decode(flush_lo,flush_hi)
    # Record every indirect flush call along with nearby original source
    # operands. Explicitly avoid guessing a receiver from slot offset alone.
    indirect=[]
    candidates=[]
    for i,x in enumerate(ins):
        if x.mnemonic!="blr":
            continue
        recent=ins[max(0,i-11):i]
        context=[{"pc":hex(y.address),"mnemonic":y.mnemonic,
            "operands":y.op_str} for y in recent[-10:]+[x]]
        this={"source_callsite":hex(x.address),"source_branch_register":x.op_str,
              "source_context":context}
        indirect.append(this)
        if any(y.mnemonic in ("ldr","ldur") and
           re.search(r"\[x\d+, #0x40\]",y.op_str) for y in recent):
            candidates.append(this)
    assert indirect, "no original flush indirect dispatch"
    assert candidates, "no source flush vtable+0x40 load near BLR"

    # Independently confirmed original finalizer -> 0x122fcc solver wrapper
    # and concrete virtual adjuster dispatch.
    pins=[
        pin(0x11e970,"bl","#0x128780"),
        pin(0x11eaf4,"bl","#0x122fcc"),
        pin(0x123018,"ldr","[x8, #0x18]"),
        pin(0x123020,"blr","x8"),
        pin(0x12879c,"str","x9, [x0]"),
    ]
    # Does not assert the final-session receiver identity from this scan
    # until its particular source load-chain is reviewed.
    return {
      "checkpoint":428,
      "original_elf_sha256":SHA,
      "session_flush_entry":hex(SESSION_FLUSH),
      "session_flush_fde":[hex(flush_lo),hex(flush_hi)],
      "original_session_flush_vtable_relocations":session_slots,
      "source_flush_indirect_calls":indirect,
      "source_flush_vtable_0x40_candidates":candidates,
      "original_estimator_vptr":hex(ESTIMATOR_VPTR),
      "original_estimator_final_method_slot":hex(estslot),
      "original_estimator_final_method":hex(ESTIMATOR_FINAL),
      "original_estimator_final_method_fde":[hex(final_lo),hex(final_hi)],
      "original_finalizer_to_wrapper_call":"0x11eaf4",
      "original_adjuster_wrapper":hex(OPTIMIZER_WRAPPER),
      "original_wrapper_fde":[hex(wrapped_lo),hex(wrapped_hi)],
      "original_concrete_adjuster_vptr":hex(GLOBAL_ADJUSTER_VPTR),
      "original_concrete_adjuster_method_slot":hex(adjuster_slot),
      "original_concrete_adjuster_method":hex(GLOBAL_ADJUSTER_METHOD),
      "original_concrete_adjuster_method_fde":[hex(adjust_lo),hex(adjust_hi)],
      "original_pinned_instructions":pins,
      "original_final_session_or_optimizer_executed":False,
      "original_global_ceres_executed":False,
      "device_pixel_parity_claimed":False,
    }

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("original_elf",type=Path)
    ap.add_argument("--out",type=Path,default=Path("checkpoint428-final-session-map.json"))
    args=ap.parse_args()
    r=inspect(args.original_elf)
    args.out.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT428_ORIGINAL_FINAL_SESSION_DISPATCH_PASS",json.dumps({
       "original_flush_fde":r["session_flush_fde"],
       "source_flush_calls":len(r["source_flush_indirect_calls"]),
       "source_finalizer_candidates":[x["source_callsite"]
           for x in r["source_flush_vtable_0x40_candidates"]],
       "original_finalizer":r["original_estimator_final_method"],
       "original_global_adjuster":r["original_concrete_adjuster_method"],
       "source_elf_sha256":r["original_elf_sha256"],
    },sort_keys=True))
