#!/usr/bin/env python3
"""Checkpoint 306 — SHA-pinned original line-candidate RNG ownership and gates.

Static original ARM64 and ELF unwind metadata only. It proves the paths
and conditional guards, not their execution order in an actual capture.
"""
import argparse
import hashlib
import json
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TEXT_START = 0xED630
RANSAC_CHAIN = [
    (0x303CF8, 0x303900, 0x304F48),
    (0x303900, 0x306FCC, 0x303954),
    (0x306FCC, 0x30F860, 0x3074E4),
]
LINE_CHAIN = [
    (0x303CF8, 0x306D64, 0x304254),
    (0x306D64, 0x3068D0, 0x306E98),
    (0x3068D0, 0x31367C, 0x306968),
]
PINS = {
    0x3041F0: ("tbz", "w8, #0, #0x3041c0"),
    0x304204: ("ldrb", "w9, [x9, #0x1c]"),
    0x30420C: ("cbz", "w9, #0x3042d0"),
    0x304254: ("bl", "#0x306d64"),
    0x304F48: ("bl", "#0x303900"),
    0x303954: ("bl", "#0x306fcc"),
    0x3074E4: ("bl", "#0x30f860"),
    0x306D7C: ("cbz", "x2, #0x306f24"),
    0x306D84: ("cbz", "x3, #0x306f44"),
    0x306E98: ("bl", "#0x3068d0"),
    0x3068E8: ("cbz", "x4, #0x306b9c"),
    0x306968: ("bl", "#0x31367c"),
    0x3136AC: ("cbz", "x3, #0x314508"),
    0x313914: ("cmp", "w9, #1"),
    0x313918: ("b.lt", "#0x314380"),
    0x31394C: ("bl", "#0x3fbf30"),
    0x313950: ("sdiv", "w8, w0, w27"),
    0x313954: ("msub", "w8, w8, w27, w0"),
    0x313958: ("sbfiz", "x8, x8, #3, #0x20"),
    0x31395C: ("ldr", "x29, [x19, x8]"),
    0x313960: ("str", "x29, [sp, #0xe8]"),
    0x313964: ("ldr", "x9, [x19, w28, uxtw #3]"),
    0x313968: ("str", "x9, [x19, x8]"),
    0x3140B0: ("cmp", "x27, #2"),
    0x3140B4: ("b.lt", "#0x314380"),
    0x3140B8: ("ldr", "x19, [sp, #0x160]"),
    0x3140BC: ("mov", "x27, x28"),
    0x3140C0: ("b", "#0x313948"),
    0x30FD60: ("bl", "#0x3fbf30"),
    0x30FD6C: ("bl", "#0x3fbf30"),
}
EXPECTED_FDES = {
    0x303CF8: (0x303CF8, 0x305618),
    0x304254: (0x303CF8, 0x305618),
    0x304F48: (0x303CF8, 0x305618),
    0x3074E4: (0x306FCC, 0x3075D4),
    0x30F860: (0x30F860, 0x31082C),
    0x31394C: (0x31367C, 0x3145C8),
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("elf", type=Path)
    p.add_argument("--output", type=Path, default=Path("checkpoint306-original-line-rng-ownership.json"))
    args = p.parse_args()
    original = args.elf.read_bytes()
    assert hashlib.sha256(original).hexdigest() == SHA

    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with args.elf.open("rb") as src:
        elf = ELFFile(src)
        section = elf.get_section_by_name(".text")
        assert section
        start = int(section["sh_addr"])
        end = start + int(section["sh_size"])
        assert start == int(section["sh_offset"]) == TEXT_START
        fdes = sorted(
            (int(fde["initial_location"]), int(fde["initial_location"]) + int(fde["address_range"]))
            for fde in elf.get_dwarf_info().EH_CFI_entries()
            if isinstance(fde, FDE)
        )
    starts = [a for a, b in fdes]
    def owner(pc):
        i = bisect_right(starts, pc) - 1
        if i < 0 or pc >= fdes[i][1]:
            return None
        return fdes[i]
    for pc, expected in EXPECTED_FDES.items():
        assert owner(pc) == expected, (hex(pc), owner(pc), expected)
    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    for pc, expected in PINS.items():
        found = list(cs.disasm(original[pc:pc+4], pc))
        assert len(found) == 1
        assert (found[0].mnemonic, found[0].op_str) == expected, (
            hex(pc), found[0].mnemonic, found[0].op_str, expected
        )
    direct = defaultdict(list)
    for inst in cs.disasm(original[start:end], start):
        if inst.mnemonic != "bl" or not inst.op_str.startswith("#0x"):
            continue
        direct[int(inst.op_str[1:],16)].append(inst.address)
    for chain in (RANSAC_CHAIN, LINE_CHAIN):
        for source, target, site in chain:
            assert owner(site)[0] == source, (hex(site),hex(source),owner(site))
            assert owner(target)[0] == target, hex(target)
            assert site in direct[target], (hex(target),hex(site))
    assert direct[0x31367C] == [0x306968]
    assert direct[0x30F860] == [0x120914,0x3074E4]
    assert direct[0x3FBF30] == [0x2D80E0,0x2D80E8,0x30FD60,0x30FD6C,0x31394C]
    assert 0x304254 < 0x304F48
    report = {
        "checkpoint": 306,
        "original_elf_sha256": SHA,
        "arm64_pinned_instruction_count": len(PINS),
        "original_eh_frame_fde_count": len(fdes),
        "line_aligner_entry": "0x303cf8",
        "line_candidate_call_chain": [[hex(a),hex(b),hex(pc)] for a,b,pc in LINE_CHAIN],
        "ransac_call_chain": [[hex(a),hex(b),hex(pc)] for a,b,pc in RANSAC_CHAIN],
        "line_candidate_rand_callsite": "0x31394c",
        "ransac_rand_callsites": ["0x30fd60","0x30fd6c"],
        "line_candidate_array_entry_size_bytes": 8,
        "line_candidate_rand_remainder_is_signed": True,
        "line_candidate_replaces_selected_with_last": True,
        "line_candidate_active_count_decrement_opcode": "0x3140bc",
        "line_candidate_count_precondition": "count >= 2",
        "line_candidate_path_is_optional": True,
        "line_candidate_source_call_before_ransac_source_call": True,
        "real_capture_line_candidate_before_ransac_proven": False,
        "original_libc_rand_process_interleaving_proven": False,
        "original_device_full_pixel_parity_proven": False,
    }
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT306_ORIGINAL_LINE_RNG_ORACLE",json.dumps(report,sort_keys=True))
    print("CHECKPOINT306_ORIGINAL_LINE_RNG_VERIFIED",len(PINS),len(fdes),len(direct[0x3FBF30]))


if __name__=="__main__":
    main()
