#!/usr/bin/env python3
"""Checkpoint296: verify original capture AddImage/index ownership via pinned ELF.

Original Java source evidence is from existing checkpoint102/103/152/183:
- accepted ProcessFrame pose passed to JNI AddImage before still exposure;
- JPEG callback resamples eyi.m8046f() for orientations.txt;
- native AddImage returns the destination filename;
- callback writer enqueues JPEG bytes separately.
This script checks only the original ARM64 portions, *not Java runtime
scheduling* or one-to-one wall-clock equality between the two pose reads.
"""
import argparse
import hashlib
import json
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS={
  0xef754: "ldp q1, q0, [x0]",
  0xef760: "ldr w9, [x0, #0x20]",
  0xef76c: "stp q1, q0, [sp, #0x20]",
  0xef770: "str w9, [sp, #0x40]",
  0xef77c: "add x1, sp, #0x20",
  0xef788: "ldr x0, [x8]",
  0xef78c: "ldr x8, [x0]",
  0xef790: "ldr x9, [x8, #0x18]",
  0xef798: "blr x9",
  0x10f6e4: "mov x21, x1",
  0x10f6e8: "mov x22, x8",
  0x10f6f0: "ldr x0, [x20, #0x38]",
  0x10f71c: "mov w1, w23",
  0x10f720: "ldr x9, [x8, #0x40]",
  0x10f724: "mov x8, x22",
  0x10f728: "blr x9",
  0x10f730: "mov x1, x22",
  0x10f734: "mov x2, x21",
  0x10f73c: "ldr x8, [x8, #0x10]",
  0x10f740: "blr x8",
  0x10f780: "ldr x0, [x20, #0x40]",
  0x10f784: "mov x1, x21",
  0x10f78c: "ldr x8, [x8, #0x48]",
  0x10f790: "blr x8",
  0x12152c: "ldr w1, [x21]",
  0x121544: "bl #0x3d140c",
  0x11d780: "ldr x0, [x20, #0x80]",
  0x11d784: "mov x1, x26",
  0x11d78c: "ldr x8, [x8, #0x48]",
  0x11d790: "blr x8",
  0x11d794: "ldr x0, [x20, #0x70]",
  0x11d798: "mov x1, x28",
  0x11d79c: "mov x2, x25",
  0x11d8a8: "str x9, [x20, #0x58]",
}
def relocations(path):
  from elftools.elf.elffile import ELFFile
  rel={}
  with path.open("rb") as fd:
    e=ELFFile(fd)
    for sec in e.iter_sections():
      if sec["sh_type"]!="SHT_RELA":continue
      for r in sec.iter_relocations():
        if r["r_info_type"]==1027:rel[int(r["r_offset"])]=int(r["r_addend"])
  return rel

def main():
  p=argparse.ArgumentParser()
  p.add_argument("original_so",type=Path)
  p.add_argument("--output",type=Path,default=Path("checkpoint296-original-capture-index-verified.json"))
  a=p.parse_args()
  raw=a.original_so.read_bytes()
  assert hashlib.sha256(raw).hexdigest()==SHA
  from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
  c=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
  exact={}
  for pc,expected in PINS.items():
    ins=list(c.disasm(raw[pc:pc+4],pc))
    assert len(ins)==1,hex(pc)
    actual=(ins[0].mnemonic+" "+ins[0].op_str).strip()
    assert actual==expected,(hex(pc),actual,expected)
    exact[hex(pc)]=actual
  rel=relocations(a.original_so)
  assert rel[0x3fd478+0x18]==0x10f6c8
  output={
    "checkpoint":296,"original_elf_sha256":SHA,
    "exact_original_arm64_instructions":exact,
    "verified_reset_builder_vptr_and_slot":{"vptr":"0x3fd478","slot":"+0x18","callee":"0x10f6c8"},
    "original_JNI_packs_accepted_matrix_bytes":"Nine f32 elements copied into stack at 0xef76c/0xef770, then forwarded at 0xef798",
    "original_Java_JPEG_writer_source":"checkpoint102-103 exk.java lines 29-48; separate JPEG callback eyi.m8046f read and orientation file writer",
    "original_Java_acceptance_source":"checkpoint183 exp.java lines 1000-1043; AddImage completes before still worker request",
    "original_native_filename_style":"Unpadded decimal from native integer stream insert 0x12152c..0x121544, followed by .jpg; previous checkpoint93",
    "original_Java_sidecar_source_is_distinct_from_AddImage_source":True,
    "actual_device_JPEG_time_pose_equal_to_original_AddImage_pose_proven":False,
    "actual_saved_JPEG_identity_per_source_verified":False,
    "real_native_session_executed":False,
    "new_capture_sidecar_f32_bytes_from_original_device_provided":False
  }
  a.output.write_text(json.dumps(output,indent=2)+"\n")
  print("CHECKPOINT296_NATIVE_ADDIMAGE_PATH_AND_CAPTURE_INDEX_PASSED",len(PINS))

if __name__=="__main__":main()
