#!/usr/bin/env python3
"""Checkpoint405: disassemble the ORIGINAL Google Camera ARM64 postlink
candidate/constructor branch, anchored to a pinned ELF, and correlate with
already source-executed 2nd/3rd AddImage receipts. NO native execution,
patching, branch emulation, Ceres, or device parity claimed.
"""
import argparse
import hashlib
import json
import pathlib
import re
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

PINNED_ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START = 0x11db50
END = 0x11e050

def inspect(original_elf, prior_source_json):
    original_elf=pathlib.Path(original_elf)
    sha=hashlib.sha256(original_elf.read_bytes()).hexdigest()
    assert sha == PINNED_ELF_SHA256, ("wrong original library",sha)
    with original_elf.open("rb") as f:
        elf=ELFFile(f)
        segment=next((seg for seg in elf.iter_segments()
            if seg.header.p_type=="PT_LOAD" and
            seg.header.p_vaddr<=START and
            END<=seg.header.p_vaddr+seg.header.p_filesz),None)
        assert segment is not None, "native postlink code not in source ELF PT_LOAD"
        segment_offset=segment.header.p_offset+(START-segment.header.p_vaddr)
        f.seek(segment_offset)
        native_code=f.read(END-START)
    assert len(native_code)==END-START
    md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    insns=list(md.disasm(native_code,START))
    assert len(insns)==(END-START)//4
    assert all(i.address==START+4*n for n,i in enumerate(insns)), "incomplete ARM64 decode"
    branches=[{"pc":hex(i.address),"native_4_bytes_hex":i.bytes.hex(),
        "mnemonic":i.mnemonic,"operands":i.op_str}
        for i in insns if (i.mnemonic.startswith("b.") or i.mnemonic in
            ("b","bl","blr","br","ret","cbz","cbnz","tbz","tbnz"))]
    focused=[{"pc":hex(i.address),"native_4_bytes_hex":i.bytes.hex(),
        "mnemonic":i.mnemonic,"operands":i.op_str}
        for i in insns if 0x11dd30<=i.address<0x11de34 or 0x11e008<=i.address<=0x11e01c]
    known={i.address:i for i in insns}
    assert all(pc in known for pc in
        (0x11dccc,0x11dd40,0x11dd58,0x11dd60,0x11dd64,0x11de1c,0x11e014))
    # Source comparison uses the REAL already collected original ARM64
    # three-frame VM receipt; no synthetic invented branch paths.
    prior=json.loads(pathlib.Path(prior_source_json).read_text())
    assert prior["original_elf_sha256"]==sha
    a=prior["natural_pair_matrix_provenance"]
    b=prior["checkpoint403_second_postlink"]
    assert a["pair_matrix_abi_reached"] is False
    assert b["source_original_native_exit_branch_pc"]=="0x11e014"
    assert b["source_original_natural_return_verified"] is True
    assert b["source_original_pair_constructor_callsite_reached"] is False
    assert b["source_native_all_three_graph_pair_links_executed"] is True
    previous=[{
        "source_pc":r["pc"],
        "source_current_image_w21":r["w21_before_instruction"],
        "source_w26":r["w26_before_instruction"],
        "source_x8":r["x8_before_instruction"],
        "source_x9":r["x9_before_instruction"],
    } for r in a["postlink_guard_snapshots"]]
    third=[{
        "source_pc":r["source_pc"],
        "source_current_image_w21":r["source_current_image_index_w21"],
        "source_candidate_image_w25":r["source_candidate_image_index_w25"],
        "source_tree_counter_f0":r["source_native_tree_counter_f0"],
        "source_component_cache_b0_3_u64":r["source_native_component_cache_b0_3_u64"]
    } for r in b["native_source_postlink_trace"]]
    report={
        "checkpoint":405,
        "source_original_elf_sha256":sha,
        "source_original_pt_load_offset":hex(segment_offset),
        "original_arm64_pc_window":[hex(START),hex(END)],
        "source_instruction_count":len(insns),
        "original_branch_instructions":branches,
        "original_focus_instructions":focused,
        "original_second_addimage_branch_observations":previous,
        "original_third_addimage_branch_observations":third,
        "source_second_addimage_constructor_gate_reached":a["pair_matrix_abi_reached"],
        "source_third_addimage_constructor_gate_reached":
            b["source_original_pair_constructor_callsite_reached"],
        "native_arm64_constructor_executed":False,
        "general_graph_branch_parity_claimed":False,
        "native_bionic_rng_reproduced":False,
        "production_alignment_changed":False,
    }
    return report

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--elf",required=True)
    ap.add_argument("--source-json",required=True)
    ap.add_argument("--out",required=True)
    args=ap.parse_args()
    r=inspect(args.elf,args.source_json)
    pathlib.Path(args.out).write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT405_ORIGINAL_ARM64_POSTLINK_BRANCH_DISASSEMBLED="+json.dumps({
        "elf_sha256":r["source_original_elf_sha256"],
        "branch_instructions":len(r["original_branch_instructions"]),
        "focused_instructions":len(r["original_focus_instructions"]),
        "second_constructor_gate_reached":r["source_second_addimage_constructor_gate_reached"],
        "third_constructor_gate_reached":r["source_third_addimage_constructor_gate_reached"]
    },sort_keys=True))
    for x in r["original_focus_instructions"]:
        print(x["pc"],x["native_4_bytes_hex"],x["mnemonic"],x["operands"])
