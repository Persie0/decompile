#!/usr/bin/env python3
"""Checkpoint307: exact-original LineAligner same-activation CFG ordering.

Disassembly and control-flow edges are from SHA-pinned GCam original ARM64.
BL/BLR is treated as returning to the next instruction. This does not
model asynchronous reentry, exception unwinding, indirect callback effects,
or process-global libc rand()/srand() ordering.
"""
import argparse
import hashlib
import json
from collections import deque
from pathlib import Path

ORIGINAL_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START = 0x303CF8
END = 0x305618
EARLY = 0x304254
LATE = 0x304F48
PINNED = {
    0x3041F0: ("tbz", "w8, #0, #0x3041c0"),
    0x304204: ("ldrb", "w9, [x9, #0x1c]"),
    0x30420C: ("cbz", "w9, #0x3042d0"),
    0x304254: ("bl", "#0x306d64"),
    0x304318: ("bl", "#0x306bc4"),
    0x304F48: ("bl", "#0x303900"),
    0x304EDC: ("cmp", "x8, x9"),
    0x304EE0: ("b.eq", "#0x305064"),
    0x303954: ("bl", "#0x306fcc"),
    0x306968: ("bl", "#0x31367c"),
    0x3074E4: ("bl", "#0x30f860"),
    0x313948: ("sub", "x28, x27, #1"),
    0x31394C: ("bl", "#0x3fbf30"),
    0x3140B0: ("cmp", "x27, #2"),
    0x3140B4: ("b.lt", "#0x314380"),
    0x3140BC: ("mov", "x27, x28"),
    0x3140C0: ("b", "#0x313948"),
    0x30FD60: ("bl", "#0x3fbf30"),
    0x30FD6C: ("bl", "#0x3fbf30"),
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint307-line-cfg.json"))
    args=p.parse_args()
    b=args.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==ORIGINAL_SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with args.elf.open("rb") as src:
        elf=ELFFile(src)
        fdes=sorted((int(v["initial_location"]),int(v["initial_location"])+int(v["address_range"])) for v in elf.get_dwarf_info().EH_CFI_entries() if isinstance(v,FDE))
    assert (START,END) in fdes
    dec=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expected in PINNED.items():
        ins=list(dec.disasm(b[pc:pc+4],pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,[(i.mnemonic,i.op_str) for i in ins])
    inst={i.address:i for i in dec.disasm(b[START:END],START)}
    assert len(inst)==1608
    edges={}
    for pc,i in inst.items():
        name=i.mnemonic;nextpc=pc+4
        if name in ("ret","eret","br"):
            dest=[]
        elif name=="b" or name.startswith(("b.","cbz","cbnz","tbz","tbnz")):
            operand=i.op_str.split(",")[-1].strip()
            assert operand.startswith("#0x"),(hex(pc),i.mnemonic,i.op_str)
            target=int(operand[1:],16)
            dest=[target] if name=="b" else [nextpc,target]
        else:
            # Includes BL and BLR returning to the next instruction.
            dest=[nextpc]
        edges[pc]=[v for v in dest if v in inst]
    assert sum(len(v) for v in edges.values())==1758
    assert edges[0x30420C]==[0x304210,0x3042D0]
    assert edges[EARLY]==[EARLY+4]
    assert edges[LATE]==[LATE+4]
    def reachable(source,target,blocked=()):
        if source in blocked:return None
        q=deque([(source,0)]);seen=set(blocked)|{source}
        while q:
            pc,hops=q.popleft()
            if pc==target:return hops
            for nextpc in edges.get(pc,()):
                if nextpc not in seen:
                    seen.add(nextpc);q.append((nextpc,hops+1))
        return None
    checks={
        "entry_to_candidate": reachable(START,EARLY),
        "entry_to_ransac": reachable(START,LATE),
        "entry_to_ransac_skipping_candidate": reachable(START,LATE,(EARLY,)),
        "candidate_to_ransac": reachable(EARLY,LATE),
        "ransac_to_earlier_candidate": reachable(LATE,EARLY),
        "line_flag_disabled_branch_to_ransac": reachable(0x3042D0,LATE),
        "line_flag_enabled_call_return_to_ransac": reachable(0x304258,LATE),
    }
    assert checks=={
        "entry_to_candidate":177,
        "entry_to_ransac":346,
        "entry_to_ransac_skipping_candidate":346,
        "candidate_to_ransac":240,
        "ransac_to_earlier_candidate":None,
        "line_flag_disabled_branch_to_ransac":259,
        "line_flag_enabled_call_return_to_ransac":239,
    },checks
    report={
        "checkpoint":307,
        "original_elf_sha256":ORIGINAL_SHA,
        "original_line_aligner_fde":[hex(START),hex(END)],
        "original_line_aligner_instruction_count":len(inst),
        "original_intra_fde_cfg_edge_count":sum(len(v) for v in edges.values()),
        "original_arm64_pinned_instruction_count":len(PINNED),
        "original_eh_frame_fde_count":len(fdes),
        "candidate_call_pc":hex(EARLY),
        "ransac_call_pc":hex(LATE),
        "line_mode_flag_pc":"0x30420c",
        "line_mode_flag_false_branch":"0x3042d0",
        "candidate_call_to_ransac_possible":True,
        "ransac_call_to_prior_candidate_in_same_activation_possible":False,
        "ransac_possible_without_candidate":True,
        "bypass_may_use_alternate_0x306bc4":True,
        "cfg_shortest_paths":checks,
        "bl_blr_assumed_to_return_synchronously":True,
        "asynchronous_reentry_or_other_libraries_analyzed":False,
        "on_device_capture_order_or_rng_interleaving_observed":False,
    }
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT307_ORIGINAL_CFG_ORACLE",json.dumps(report,sort_keys=True))
    print("CHECKPOINT307_ORIGINAL_CFG_VERIFIED",len(PINNED),len(inst),len(fdes))


if __name__=="__main__":main()
