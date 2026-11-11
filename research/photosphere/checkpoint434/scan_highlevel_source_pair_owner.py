#!/usr/bin/env python3
"""Checkpoint434: exact original high-level matcher output-owner producer instructions.

Reads SHA-pinned original GCam ARM64 executable only. Resolves the actual
callsite prelude preceding native 28-byte source pair point append; DOES NOT
execute matcher, claim a dynamic owner, or infer Ceres results.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

ELF_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ORIGINAL_MATCHER = 0x120600
SOURCE_APPEND_CALLSITE = 0x120edc
SOURCE_APPEND_FUNCTION = 0x122384
SOURCE_OUTER_CALLSITE = 0x11db88

RANGES = {
    "outer_addimage_highlevel_call": (0x11db50, 0x11db94),
    "highlevel_entry_abi": (0x120600, 0x1206b0),
    "highlevel_post_robust": (0x120914, 0x1209c0),
    "highlevel_source_point_append_preparation": (0x120db0, 0x120ef0),
    "source_point_append_entry": (0x122384, 0x1223d0),
    "source_temp_pair_constructor": (0x316d94, 0x316e24),
    "source_pair_vector_append": (0x3171cc, 0x317230),
}
PINS = {
    SOURCE_OUTER_CALLSITE: ("bl", "#0x120600"),
    0x120624: ("mov", "x23, x7"),
    0x120998: ("bl", "#0x316d94"),
    0x1209a0: ("mov", "x0, x23"),
    0x1209a4: ("bl", "#0x3171cc"),
    0x316da0: ("mov", "w8, #0xa"),
    0x316dc4: ("stp", "w8, w1, [x0, #0x40]"),
    0x3171e8: ("ldp", "x20, x8, [x0, #8]"),
    0x317200: ("add", "x8, x20, #0x80"),
    0x317208: ("str", "x8, [x19, #8]"),
    0x120eb8: ("ldr", "x10, [x23, #8]"),
    0x120ec4: ("sub", "x0, x10, #0x80"),
    SOURCE_APPEND_CALLSITE: ("bl", "#0x122384"),
}

def inspect(original: Path):
    raw = original.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ELF_SHA
    with original.open("rb") as stream:
        elf = ELFFile(stream)
        executable = [
            (int(p["p_vaddr"]), int(p["p_vaddr"]) + int(p["p_filesz"]),
             int(p["p_offset"]))
            for p in elf.iter_segments()
            if p["p_type"] == "PT_LOAD" and p["p_flags"] & 1
        ]
    dis = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    def decode(first, last):
        assert first < last and (last-first) % 4 == 0
        found = next(((lo,hi,offset) for lo,hi,offset in executable
                      if lo <= first and last <= hi), None)
        assert found, (hex(first), hex(last))
        lo, _, file_off = found
        code = raw[file_off+first-lo:file_off+last-lo]
        insns = list(dis.disasm(code, first))
        assert len(insns) * 4 == last-first
        return insns
    for pc, instruction in PINS.items():
        inst = decode(pc, pc+4)[0]
        assert (inst.mnemonic, inst.op_str) == instruction, (
            hex(pc), inst.mnemonic, inst.op_str)
    windows = {}
    for label, (lo,hi) in RANGES.items():
        windows[label] = [
            {"pc":hex(inst.address),"op":inst.mnemonic,"args":inst.op_str}
            for inst in decode(lo,hi)
        ]
    before=windows["highlevel_source_point_append_preparation"]
    call_index=next(i for i,ins in enumerate(before)
                    if ins["pc"]==hex(SOURCE_APPEND_CALLSITE))
    assert before[call_index]["args"]=="#0x122384"
    assert before[call_index]["op"]=="bl"
    original_prelude=before[max(0,call_index-40):call_index+1]
    # Do not mistake an unrelated earlier X0 write or return value for the
    # original owner's actual pointer. Retain the complete literal prelude.
    return {
        "checkpoint":434,
        "original_elf_sha256":ELF_SHA,
        "original_highlevel_matcher_entry":hex(ORIGINAL_MATCHER),
        "original_outer_matcher_call":hex(SOURCE_OUTER_CALLSITE),
        "original_native_point_writer_call":hex(SOURCE_APPEND_CALLSITE),
        "original_native_point_writer_callee":hex(SOURCE_APPEND_FUNCTION),
        "source_original_point_owner_abi_x0_at_call":True,
        "source_exact_opcodes_pinned":len(PINS),
        "source_native_temp_pair_constructor":"0x316d94",
        "source_native_vector_append":"0x3171cc",
        "native_owner_equals_vector_end_minus_128_on_source_branch":True,
        "source_original_callsite_prelude":original_prelude,
        "source_original_disassembly_windows":windows,
        "source_original_accepted_pair_owner_live_provenance_executed":False,
        "source_original_status_zero_init_executed":False,
        "source_original_ceres_executed":False,
        "source_device_pixels_verified":False,
    }

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("original_elf",type=Path)
    parser.add_argument("--output",type=Path,default=Path(
        "checkpoint434-original-highlevel-pair-owner-source.json"))
    args=parser.parse_args()
    result=inspect(args.original_elf)
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT434_ORIGINAL_HIGHLEVEL_PAIR_OWNER_CALLSITE_PASS",json.dumps({
        "point_writer_callsite":result["original_native_point_writer_call"],
        "source_point_owner_prelude":result["source_original_callsite_prelude"],
        "source_original_elf_sha256":ELF_SHA,
        "source_original_status_zero_init_executed":False,
    },sort_keys=True))

if __name__=="__main__":
    main()
