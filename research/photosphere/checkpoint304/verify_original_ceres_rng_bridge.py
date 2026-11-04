#!/usr/bin/env python3
"""Checkpoint304: original Photo Sphere Ceres RTTI/virtual selector and RNG frontier.

All evidence is SHA-pinned to original GCam 8.8.225 liblightcycle.so.
Do not mistake static/conditional Ceres wiring for a live capture srand() event.
"""
import argparse
import hashlib
import json
from bisect import bisect_right
from collections import defaultdict, deque
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TEXT = 0xED630
PREFIX_AT = 0x622F0
EXPECTED_PREFIX = [1, 2, 1, 0]
VTABLES = {
    # (vptr, method slot, original method, Itanium RTTI suffix)
    "ceres_suite_sparse_cholesky": (
        0x3FF5B8, 0x18, 0x17D724, "SuiteSparseCholeskyE"
    ),
    "ceres_dynamic_sparse_normal_cholesky_solver": (
        0x3FFCE8, 0x20, 0x1955A4, "DynamicSparseNormalCholeskySolverE"
    ),
    "ceres_trust_region_preprocessor": (
        0x401470, 0x10, 0x1AD7F4, "TrustRegionPreprocessorE"
    ),
    "cityblock_bundle_adjusted_estimator": (
        0x3FDCA0, 0x28, 0x11D570, "BundleAdjustedEstimatorE"
    ),
    "cityblock_line_aligner": (
        0x40C8F8, 0x10, 0x303CF8, "LineAlignerImplE"
    ),
}
PINNED = {
    # Photo Sphere owns the Ceres solve and writes the trust-region prefix.
    0x129264: ("ldr", "q0, [x8, #0x2f0]"),
    0x12927C: ("str", "q0, [x19, #0x200]"),
    0x129564: ("bl", "#0x153900"),
    # Original Ceres Solve selection and actual virtual +0x10 dispatch.
    0x1527E8: ("ldr", "w0, [sp, #0x488]"),
    0x1527F0: ("bl", "#0x15ee4c"),
    0x1527FC: ("ldr", "x0, [sp, #0x480]"),
    0x15280C: ("ldr", "x8, [x0]"),
    0x152810: ("ldr", "x8, [x8, #0x10]"),
    0x152814: ("blr", "x8"),
    # Factory: type 1 allocates a TrustRegionPreprocessor vtable.
    0x15EE5C: ("cbz", "w0, #0x15ee7c"),
    0x15EE60: ("cmp", "w0, #1"),
    0x15EE64: ("b.ne", "#0x15eea4"),
    0x15EE70: ("adrp", "x8, #0x401000"),
    0x15EE74: ("add", "x8, x8, #0x460"),
    0x15EE90: ("add", "x8, x8, #0x10"),
    0x15EE98: ("str", "x8, [x0]"),
    # Ceres preprocessor can remap a solver type based on problem data.
    0x1AD80C: ("cbz", "x3, #0x1ae0c0"),
    0x1AD814: ("mov", "x19, x3"),
    0x1AD9EC: ("ldr", "w0, [x19, #0xe8]"),
    0x1ADA20: ("mov", "w0, w23"),
    0x1ADA24: ("bl", "#0x187c8c"),
    0x1ADA2C: ("str", "w0, [x19, #0xe8]"),
    0x1ADB7C: ("ldr", "w0, [x19, #0xe8]"),
    0x1ADB80: ("bl", "#0x1ba858"),
    0x1ADB8C: ("tbz", "w8, #0, #0x1adbb8"),
    0x1ADBAC: ("bl", "#0x1aefb8"),
    0x1ADBB8: ("cmp", "w0, #6"),
    0x1ADBC0: ("cmp", "w0, #2"),
    0x1ADBC4: ("b.ne", "#0x1adc38"),
    0x1ADBE8: ("bl", "#0x1af5c0"),
    0x1ADC00: ("cmp", "w8, #6"),
    0x1ADC30: ("bl", "#0x1af5c0"),
    # Actual original Ceres Schur/non-Schur type classifier: 3<=w0<=5.
    0x1BA858: ("sub", "w8, w0, #3"),
    0x1BA85C: ("cmp", "w8, #3"),
    0x1BA860: ("cset", "w0, lo"),
    0x1BA864: ("ret", ""),
    # Conditional Ceres descendant down to an original numeric srand caller.
    0x1AF758: ("bl", "#0x17d30c"),
    0x17D3C8: ("bl", "#0x2ba04c"),
    0x17D400: ("bl", "#0x2ba04c"),
    0x2BA8B4: ("bl", "#0x2b9a80"),
    0x2B9DC4: ("bl", "#0x2bbe10"),
    0x2B9F74: ("bl", "#0x2bbe10"),
    0x2BC1E8: ("mov", "x4, xzr"),
    0x2BC1F4: ("bl", "#0x2d4de4"),
    0x2D4E0C: ("mov", "w0, #2"),
    0x2D4E10: ("mov", "x1, x4"),
    0x2D4E28: ("bl", "#0x2d3d98"),
    0x2D4E38: ("ldr", "x0, [x0, #0x60]"),
    0x2D4E3C: ("bl", "#0x2d70a4"),
}
REQUIRED_DIRECT = {
    0x2D4DE4: [0x2BC1F4],
    0x2D3D98: [0x2C9C7C, 0x2D4E28],
    0x2D70A4: [0x2D41D8, 0x2D4E3C],
    0x30F860: [0x120914, 0x3074E4],
}
FDE_OWNERS = {
    "null_seed_frontier": 0x2BBE10,
    "alternate_seed_frontier": 0x2C9BB0,
    "original_ransac": 0x30F860,
    "alignment_addimage": 0x11D570,
    "jni_addimage": 0xEF720,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original_so", type=Path)
    ap.add_argument("--output", type=Path, default=Path("checkpoint304-original-ceres-rng.json"))
    args = ap.parse_args()
    b = args.original_so.read_bytes()
    assert hashlib.sha256(b).hexdigest() == SHA
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.elf.relocation import RelocationSection
    from elftools.dwarf.callframe import FDE

    with args.original_so.open("rb") as source:
        e = ELFFile(source)
        text = e.get_section_by_name(".text")
        assert text and int(text["sh_addr"]) == int(text["sh_offset"]) == TEXT
        end = TEXT + int(text["sh_size"])
        frames = sorted(
            (int(fde["initial_location"]), int(fde["initial_location"])+int(fde["address_range"]))
            for fde in e.get_dwarf_info().EH_CFI_entries()
            if isinstance(fde,FDE)
        )
        rel = {}
        for section in e.iter_sections():
            if not isinstance(section, RelocationSection):
                continue
            for item in section.iter_relocations():
                if item.is_RELA() and int(item["r_info_type"]) == 1027:
                    rel[int(item["r_offset"])] = int(item["r_addend"])
    def rtti(vptr):
        ti = rel.get(vptr-8)
        addr = rel.get(ti+8) if ti is not None else None
        assert addr is not None and 0 < addr < len(b), hex(vptr)
        end_str = b.find(b"\0", addr, addr+240)
        assert end_str > addr
        return b[addr:end_str].decode("ascii")
    identified={}
    for label,(vptr,off,method,suffix) in VTABLES.items():
        assert rel.get(vptr+off)==method,(label,"vtable method drift")
        name=rtti(vptr)
        assert name.endswith(suffix),(label,name,suffix)
        identified[label]={"vptr":hex(vptr),"slot":hex(off),"method":hex(method),"rtti":name}

    assert [int.from_bytes(b[PREFIX_AT+k:PREFIX_AT+k+4],"little") for k in (0,4,8,12)] == EXPECTED_PREFIX
    dec=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expected in PINNED.items():
        ins=list(dec.disasm(b[pc:pc+4],pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,[(i.mnemonic,i.op_str) for i in ins])
    starts=[x for x,y in frames]
    def owner(pc):
        i=bisect_right(starts,pc)-1
        return starts[i] if i>=0 and pc<frames[i][1] else None
    inbound=defaultdict(list);calls=defaultdict(list)
    for ins in dec.disasm(b[TEXT:end],TEXT):
        if ins.mnemonic not in ("bl","b") or not ins.op_str.startswith("#0x"):continue
        try:dest=int(ins.op_str[1:],16)
        except ValueError:continue
        if ins.mnemonic=="bl":calls[dest].append(ins.address)
        src_owner=owner(ins.address);dst_owner=owner(dest)
        if src_owner is None or dst_owner is None or src_owner==dst_owner:continue
        if ins.mnemonic=="b" and dest!=dst_owner:continue
        inbound[dst_owner].append((src_owner,ins.address,ins.mnemonic))
    for target,expected in REQUIRED_DIRECT.items():
        assert calls[target]==expected,(hex(target),[hex(i) for i in calls[target]])
    def ancestors(start):
        found={start:0};q=deque([(start,0)])
        while q:
            here,depth=q.popleft()
            for src,site,kind in inbound[here]:
                if src not in found:
                    found[src]=depth+1;q.append((src,depth+1))
        return found
    reach={name:ancestors(root) for name,root in FDE_OWNERS.items()}
    sizes={name:len(reach[name]) for name in reach}
    assert sizes["null_seed_frontier"]==15
    assert sizes["alternate_seed_frontier"]==10
    assert sizes["original_ransac"]==6
    # This negative claim is *only* for direct calls and function-entry tails.
    intersections={}
    for name in ("original_ransac","alignment_addimage","jni_addimage"):
        shared=sorted(set(reach["null_seed_frontier"]|reach["alternate_seed_frontier"]) & set(reach[name]))
        assert not shared,(name,[hex(i) for i in shared])
        intersections[name]=[hex(i) for i in shared]
    report={
        "checkpoint":304,
        "original_elf_sha256":SHA,
        "original_ceres_solver_options_prefix":EXPECTED_PREFIX,
        "selected_preprocessor_factory_option":1,
        "selected_preprocessor_class":"ceres::internal::TrustRegionPreprocessor",
        "original_rtti_method_owners":identified,
        "original_arm64_pinned_instruction_count":len(PINNED),
        "original_eh_frame_fde_count":len(frames),
        "complete_direct_call_ancestry_counts":sizes,
        "direct_and_entrypoint_tail_intersections_with_seed_chains":intersections,
        "ceres_schur_type_classifier_original_pc":"0x1ba858",
        "ceres_schur_classifier_true_integer_values":[3,4,5],
        "trust_region_preprocessor_source":"0x1ad7f4",
        "trust_region_schur_branch":"0x1adbac",
        "trust_region_conditional_non_schur_branch":"0x1adbe8",
        "trust_region_conditional_other_non_schur_branch":"0x1adc30",
        "preprocessor_can_remap_solver_type":True,
        "ceres_numeric_null_config_callsite":"0x2bc1f4",
        "ceres_numeric_null_config_argument_word":4321,
        "on_device_ceres_preprocessor_executed":False,
        "on_device_srand_executed":False,
        "actual_capture_ceres_reachability_proven":False,
        "actual_original_rand_draw_interleaving_proven":False,
        "production_rng_switch_justified":False,
        "real_device_pixel_parity_proven":False,
    }
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT304_ORIGINAL_CERES_RNG_ORACLE",json.dumps(report,sort_keys=True))
    print("CHECKPOINT304_ORIGINAL_STATIC_VERIFIED",len(PINNED),len(frames),sum(sizes.values()))


if __name__=="__main__":
    main()
