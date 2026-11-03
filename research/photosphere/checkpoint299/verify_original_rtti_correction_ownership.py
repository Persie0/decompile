#!/usr/bin/env python3
"""Bounded original ELF audit of concrete camera correction RTTI and owners.

Do not interpret an absence of a *named* RTTI class as proof that a
hidden, stripped, externally configured or later-provided correction
cannot exist. This script pins the entire inspected candidate set and
the original default-null/clone-only instruction semantics.

Input must be GCam 8.8.225 original ARM64 liblightcycle.so.
"""
import argparse
import hashlib
import json
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
CAMERA_VPTRS={
    "LinearCamera":0x40d540,
    "FisheyeCamera":0x40d480,
    "EquirectCamera":0x40d3c8,
    "RotatedVerticalEquirectCamera":0x40cdb8,
}
PINS={
    0x33134c:"str xzr, [x0, #0x30]",
    0x331630:"str xzr, [x0, #0x30]",
    0x331650:"ldr x0, [x20, #0x30]",
    0x331654:"cbz x0, #0x331680",
    0x331658:"ldr x8, [x0]",
    0x33165c:"ldr x8, [x8, #0x10]",
    0x331660:"blr x8",
    0x33166c:"str x8, [x19, #0x30]",
    0x330b0c:"ldr x0, [x20, #0x30]",
    0x330b1c:"cbz x0, #0x330b30",
    0x330b20:"ldr x8, [x0]",
    0x330b24:"ldr x8, [x8, #0x10]",
    0x330b28:"blr x8",
    0x330b2c:"str x0, [x19, #0x30]",
}
# Exact filter, not a semantic proof that no other numeric model exists.
NAME_TOKENS=("correction","distortion","undistort","lens","radial","calibrat")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("original_so",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint299-original-correction-ownership-verification.json"))
    args=p.parse_args()
    raw=args.original_so.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    with args.original_so.open("rb") as f:
        e=ELFFile(f)
        rel={}
        for sec in e.iter_sections():
            if sec["sh_type"]!="SHT_RELA":continue
            for item in sec.iter_relocations():
                if item["r_info_type"]==1027:rel[int(item["r_offset"])]=int(item["r_addend"])
    assert rel[0x40d540+0x10]==0x3315f8
    assert rel[0x40d480+0x10]==0x330acc
    assert rel[0x40d540+0x80]==0x331b54
    assert rel[0x40d540+0x88]==0x331c38

    def name_for_vptr(v):
        ti=rel.get(v-8)
        if ti is None:return None
        at=rel.get(ti+8)
        if at is None or not 0<at<len(raw):return None
        end=raw.find(b"\0",at,at+350)
        if end<0 or end-at>300:return None
        try:return raw[at:end].decode("ascii")
        except UnicodeDecodeError:return None
    candidates=[]
    named=[]
    for v in sorted(rel):
        if v-8 not in rel or not all(v+off in rel for off in (0,8,16,24,32,40)):
            continue
        if not all(0xed630<=rel[v+off]<0x3fb000 for off in (0,8,16,24,32,40)):
            continue
        candidates.append(v)
        name=name_for_vptr(v)
        if name:named.append((v,name))
    assert len(candidates)==2605,(len(candidates),"original candidate scan has drifted")
    assert len(named)==466,(len(named),"RTTI-backed candidate name inventory has drifted")
    for label,v in CAMERA_VPTRS.items():
        assert (v,next(name for addr,name in named if addr==v)) in named
        assert label in name_for_vptr(v)
    cityblock=[(hex(v),name) for v,name in named if "cityblock" in name]
    assert len(cityblock)==33,len(cityblock)
    flagged=[(hex(v),name) for v,name in named if any(t in name.lower() for t in NAME_TOKENS)]
    assert not flagged,flagged

    decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    exact={}
    for pc,expected in PINS.items():
        ins=list(decoder.disasm(raw[pc:pc+4],pc))
        assert len(ins)==1,hex(pc)
        actual=(ins[0].mnemonic+" "+ins[0].op_str).strip()
        assert actual==expected,(hex(pc),actual,expected)
        exact[hex(pc)]=actual

    from capstone.arm64 import ARM64_OP_MEM, ARM64_REG_SP
    decoder.detail=True
    camera_region_direct=[]
    for ins in decoder.disasm(raw[0x330000:0x333000],0x330000):
        if ins.mnemonic not in ("str","stur","stp","stnp") or len(ins.operands)<2:continue
        m=ins.operands[-1]
        if m.type==ARM64_OP_MEM and m.mem.disp==0x30 and m.mem.base!=ARM64_REG_SP:
            camera_region_direct.append((ins.address,(ins.mnemonic+" "+ins.op_str).strip()))
    assert len(camera_region_direct)==11,(len(camera_region_direct),camera_region_direct)
    nonzero=[(hex(pc),asm) for pc,asm in camera_region_direct if "xzr" not in asm]
    assert {a for a,_ in nonzero}=={"0x330b2c","0x33166c"}
    report={
        "checkpoint":299,
        "original_elf_sha256":SHA,
        "relative_relocations":len(rel),
        "six_contiguous_executable_method_candidate_windows":len(candidates),
        "RTTI_named_candidates":len(named),
        "RTTI_named_cityblock_candidates":cityblock,
        "RTTI_name_substring_search_tokens":NAME_TOKENS,
        "matching_named_correction_candidates":flagged,
        "pinned_original_instructions":exact,
        "all_direct_camera_region_plus30_stores":[
            {"pc":hex(pc),"asm":asm} for pc,asm in camera_region_direct
        ],
        "nonzero_register_plus30_stores_in_bounded_region":nonzero,
        "both_nonzero_stores_are_proven_clone_of_preattached_correction":True,
        "first_nonnull_correction_producer_proven":False,
        "negative_RTTI_name_match_proves_global_absence":False,
        "whole_binary_dataflow_alias_stores_exhaustively_checked":False,
        "real_source_device_correction_state_measured":False,
    }
    args.output.write_text(json.dumps(report,indent=2)+"\n")
    print("CHECKPOINT299_RTTI_AND_CORRECTION_CLONE_OWNER_PINS_PASSED",len(PINS),len(named),len(camera_region_direct))

if __name__=="__main__":main()
