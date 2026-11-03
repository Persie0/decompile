#!/usr/bin/env python3
"""Verify the original optimizer's per-index rosette writeback receiver chain.

Original GCam 8.8.225 liblightcycle.so required by exact SHA256. Static
source- and vptr-backed ownership, not an executed entire Ceres solve.
"""
import argparse
import hashlib
import json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS = {
    # Estimator wrapper forwards its own child +0x70 as adjuster fourth arg.
    0x122fe4: "mov x22, x0",
    0x123008: "ldr x4, [x22, #0x70]",
    0x123014: "mov x2, x20",
    0x123018: "ldr x8, [x8, #0x18]",
    0x123020: "blr x8",
    # GlobalFocalLength adjuster retains the source child in a stack local.
    0x1287f8: "mov x24, x4",
    0x128abc: "str x24, [sp, #0x20]",
    0x129764: "ldp x9, x23, [sp, #0x18]",
    # Writeback uses SAME index as corresponding quaternion, no sorting.
    0x129778: "add x22, x8, #0x10",
    0x129790: "ldr x8, [x23]",
    0x129798: "mov x0, x23",
    0x12979c: "mov w1, w21",
    0x1297ec: "ldr x8, [x8, #0x88]",
    0x129808: "str s1, [sp, #0x90]",
    0x12980c: "blr x8",
    0x129858: "add x21, x21, #1",
    0x12985c: "add x22, x22, #0x20",
    0x129860: "cmp x19, x21",
    0x129864: "b.eq #0x1299a8",
    # Original StandardRosette+0x88 checked indexed overwrite.
    0x345664: "ldp x8, x10, [x0, #0x10]",
    0x34566c: "sxtw x0, w1",
    0x34567c: "sub x10, x10, x8",
    0x345680: "asr x10, x10, #2",
    0x345684: "mul x9, x10, x9",
    0x345688: "cmp w9, w1",
    0x34568c: "b.le #0x3456b8",
    0x345690: "mov w9, #0x24",
    0x345698: "ldp q1, q0, [x2]",
    0x3456a0: "madd x8, x0, x9, x8",
    0x3456a4: "ldr w9, [x2, #0x20]",
    0x3456a8: "stp q1, q0, [x8]",
    0x3456ac: "str w9, [x8, #0x20]",
    0x3456b4: "ret",
    # StandardRosette constructor checks orientation count == camera count
    # and checks original image accessor count separately.
    0x343ed0: "sub x8, x10, x9",
    0x343ee4: "asr x1, x8, #3",
    0x343ee8: "cmp x0, x1",
    0x343eec: "b.ne #0x343ffc",
    0x343efc: "ldr x8, [x8, #0x20]",
    0x343f00: "blr x8",
    0x343f10: "cmp w0, w10",
    0x343f14: "b.ne #0x344060",
    0x343f24: "ldp x1, x2, [x23]",
    0x343f28: "bl #0x124510",
}

def relative_relocs(path):
    d={}
    with path.open("rb") as f:
        e=ELFFile(f)
        for sec in e.iter_sections():
            if sec["sh_type"]!="SHT_RELA":continue
            for r in sec.iter_relocations():
                if r["r_info_type"]==1027:
                    d[int(r["r_offset"])]=int(r["r_addend"])
    return d

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("original_so",type=Path)
    parser.add_argument("--output",type=Path,default=Path("checkpoint294-original-indexed-writeback.json"))
    a=parser.parse_args()
    data=a.original_so.read_bytes()
    assert hashlib.sha256(data).hexdigest()==SHA
    dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    checked={}
    for pc, expected in PINS.items():
        ins=list(dis.disasm(data[pc:pc+4],pc))
        assert len(ins)==1,hex(pc)
        actual=(ins[0].mnemonic+" "+ins[0].op_str).strip()
        assert actual==expected,(hex(pc),actual,expected)
        checked[hex(pc)]=actual
    rel=relative_relocs(a.original_so)
    expected_relocations={
        0x3fdca0+0x48:0x11ec84,
        0x3fdca0+0x50:0x11eef4,
        0x40dc10+0x28:0x3448d0,
        0x40dc10+0x70:0x3454ec,
        0x40dc10+0x88:0x34565c,
        0x40dc10+0x90:0x3456f4,
    }
    for k,v in expected_relocations.items():
        assert rel.get(k)==v,(hex(k),hex(rel.get(k,0)),hex(v))
    # Inspect the straightforward same-frame stack local; reusing physical
    # stack offsets for unrelated branches is not ruled out by this filter.
    instr=list(dis.disasm(data[0x128abc:0x129764],0x128abc))
    direct_stores_to_saved_rosette=[
      {"pc":hex(i.address),"instruction":(i.mnemonic+" "+i.op_str).strip()}
      for i in instr
      if i.mnemonic.startswith("st") and
         ("[sp, #0x20]" in i.op_str or "[sp, #0x18]" in i.op_str)
    ]
    assert direct_stores_to_saved_rosette==[{
        "pc":"0x128abc","instruction":"str x24, [sp, #0x20]"
    }],direct_stores_to_saved_rosette
    report={
        "checkpoint":294,
        "original_elf_sha256":SHA,
        "original_instruction_pins":checked,
        "original_vptr_relocations":{hex(k):hex(v) for k,v in expected_relocations.items()},
        "verified_original_direct_stores_to_stack_rosette_pair":direct_stores_to_saved_rosette,
        "proven_owner_chain":[
            "BundleAdjustedEstimator helper 0x122fcc passes [estimator+0x70] in x4 at 0x123008",
            "Original GlobalFocalLength entry 0x1287c0 saves x4 into x24 then [sp+0x20]",
            "Final accepted quaternion loop restores x23=[sp+0x20] at 0x129764",
            "Original x23 vptr+0x88 dispatches to StandardRosette 0x34565c",
            "The loop passes w1=w21, increments index by one, and writes 36 bytes into that indexed pose"
        ],
        "constructor_cardinality_checks":[
            "pose count == camera pointer count in original StandardRosette ctor",
            "image accessor count == camera pointer count in original ctor"
        ],
        "assumptions_and_limits":[
            "Source-level image/JPEG identity for each pose index is not established by count checks",
            "No actual Ceres post-solve output was executed in this verification",
            "Negative-index behavior was not exercised; Rust should reject negative indices via unsigned input",
            "Non-default camera correction and physical device panorama output remain unverified",
        ],
        "production_eligibility_caller_found":False
    }
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print("CHECKPOINT294_ORIGINAL_INDEXED_WRITEBACK_CHAIN_PASSED",len(checked))
    print("CHECKPOINT294_ORIGINAL_ROSETTE_SETTER_PLUS88",hex(expected_relocations[0x40dc10+0x88]))
    print("CHECKPOINT294_ORIGINAL_GFL_ROSETTE_OWNER_STACK",direct_stores_to_saved_rosette)

if __name__=="__main__":
    main()
