#!/usr/bin/env python3
"""Checkpoint287: original camera-shaped +0x70 BLR candidate dataflow.

Disassembles three original ARM64 call paths where +0x70 is used with
two image-dimension arguments. Source owner identity (camera vs estimator)
requires tracing the provider/pointer through the original instructions;
this script does not assume that all +0x70 calls are camera calls.
"""
import hashlib,json,sys
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM

ELF_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
  "standard_rosette_scale_candidate_344ee4":(0x344d90,0x344ef0),
  "standard_rosette_scale_candidate_3450a8":(0x344fa0,0x3450b4),
  "other_native_camera_shape_candidate_0f1ebc":(0xf1de0,0xf1f10),
}
EXPECTED={
  "0x344ed4":"ldr x8, [x20]",
  "0x344ed8":"mov w1, w0",
  "0x344edc":"mov x0, x20",
  "0x344ee0":"mov w2, w22",
  "0x344ee4":"ldr x8, [x8, #0x70]",
  "0x344ee8":"blr x8",
  "0x345098":"ldr x8, [x20]",
  "0x34509c":"mov w1, w0",
  "0x3450a0":"mov x0, x20",
  "0x3450a4":"mov w2, w22",
  "0x3450a8":"ldr x8, [x8, #0x70]",
  "0x3450ac":"blr x8",
  "0xf1e9c":"ldr x8, [x22]",
  "0xf1ea0":"mov x0, x22",
  "0xf1ea4":"ldr x8, [x8, #0x10]",
  "0xf1ea8":"blr x8",
  "0xf1eb0":"mov x23, x0",
  "0xf1eb4":"ldr x9, [x0]",
  "0xf1eb8":"ldp w1, w2, [x8, #8]",
  "0xf1ebc":"ldr x8, [x9, #0x70]",
  "0xf1ec0":"blr x8",
  "0xf1ec8":"mov x0, x23",
  "0xf1ed0":"ldr x8, [x8, #0x68]",
  "0xf1ed4":"blr x8",
}
def main():
  file=Path(sys.argv[1] if len(sys.argv)>1 else "original.so")
  raw=file.read_bytes()
  assert hashlib.sha256(raw).hexdigest()==ELF_SHA
  c=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
  windows={}
  indexed={}
  for name,(start,end) in WINDOWS.items():
    instructions=[
      {"pc":hex(i.address),"instruction":i.mnemonic+" "+i.op_str}
      for i in c.disasm(raw[start:end],start)
    ]
    assert instructions[0]["pc"]==hex(start)
    for i in instructions:indexed[i["pc"]]=i["instruction"]
    windows[name]={
      "original_start":hex(start),
      "original_end":hex(end),
      "original_instructions":instructions,
    }
    print("CHECKPOINT287_ORIGINAL_CODE_WINDOW",name,
          hex(start),hex(end),len(instructions),flush=True)
    for ins in instructions:
      print("CHECKPOINT287_ORIGINAL_ARM64",name,
            ins["pc"],ins["instruction"],flush=True)
  for pc,expected in EXPECTED.items():
    assert indexed.get(pc)==expected,(pc,indexed.get(pc),expected)
  assert int("0x344ee4",16) in range(*WINDOWS["standard_rosette_scale_candidate_344ee4"])
  assert int("0x3450a8",16) in range(*WINDOWS["standard_rosette_scale_candidate_3450a8"])
  assert int("0xf1ebc",16) in range(*WINDOWS["other_native_camera_shape_candidate_0f1ebc"])
  result={
    "original_elf_sha256":ELF_SHA,
    "original_disassembly_windows":windows,
    "original_plus70_targets_from_callsite_instructions":[
      "0x344ee4","0x3450a8","0xf1ebc"
    ],
    "native_rosette_candidates_two_dimension_arguments_verified":True,
    "other_candidate_clones_then_sets_two_dimensions_and_width":True,
    "original_linear_camera_plus70_target_known_from_checkpoint286":"0x3317bc",
    "original_estimator_plus70_target_known_from_checkpoint281":"0x11ef24",
    "original_real_receiver_vptr_observed_at_callsite":False,
    "original_session_component_eligibility_callsite_identified":False,
    "actual_addimage_not_executed":True,
  }
  Path("checkpoint287-original-camera-shapes.json").write_text(
      json.dumps(result,indent=2)+"\n")
  print("CHECKPOINT287_ORIGINAL_CAMERA_SHAPED_CALLS_VERIFIED",flush=True)
if __name__=="__main__":
  main()
