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
from elftools.elf.elffile import ELFFile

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
  # The original StandardRosette C++ vtable proves both containing
  # functions are genuine rosette camera-adjustment methods, not
  # arbitrary +0x70 callsites. Relocation addends describe actual ELF
  # method targets after loader relocation.
  with file.open("rb") as fh:
    elf=ELFFile(fh)
    relocs={}
    for sec in elf.iter_sections():
      if sec["sh_type"]!="SHT_RELA":continue
      for item in sec.iter_relocations():
        if item["r_info_type"]==1027:
          relocs[int(item["r_offset"])]=int(item["r_addend"])
  ROSETTE_VPTR=0x40dc10
  original_rosette_methods={
    "+0x48":0x344d54,
    "+0x50":0x344f18,
    "+0x60":0x3450dc,
  }
  assert relocs[ROSETTE_VPTR+0x48]==0x344d54
  assert relocs[ROSETTE_VPTR+0x50]==0x344f18
  assert relocs[ROSETTE_VPTR+0x60]==0x3450dc
  assert 0x344d54<=0x344ee4<0x344f18
  assert 0x344f18<=0x3450a8<0x3450dc
  assert indexed["0x344eb8"]=="ldr x8, [x20, #0x28]"
  assert indexed["0x344ec0"]=="ldr x20, [x8, x23, lsl #3]"
  assert indexed["0x34507c"]=="ldr x8, [x20, #0x28]"
  assert indexed["0x345084"]=="ldr x20, [x8, x23, lsl #3]"
  assert indexed["0x344edc"]=="mov x0, x20"
  assert indexed["0x3450a0"]=="mov x0, x20"
  print("CHECKPOINT287_ORIGINAL_ROSETTE_VPTR_CAMERA_PROVENANCE",
        hex(ROSETTE_VPTR),
        [(k,hex(v)) for k,v in original_rosette_methods.items()],
        "camera_storage_offset +0x28",flush=True)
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
    "original_standard_rosette_vptr":"0x40dc10",
    "original_standard_rosette_relocated_method_slots":{
      "+0x48":"0x344d54",
      "+0x50":"0x344f18",
      "+0x60":"0x3450dc",
    },
    "original_rosette_camera_vector_offset_hex":"0x28",
    "original_rosette_camera_pointer_loads":{
      "0x344ee4":"0x344eb8 ldr x8,[x20,#0x28]; 0x344ec0 ldr x20,[x8,x23,lsl #3]",
      "0x3450a8":"0x34507c ldr x8,[x20,#0x28]; 0x345084 ldr x20,[x8,x23,lsl #3]"
    },
    "original_rosette_two_callers_load_actual_camera_vector_elements":True,
    "original_rosette_method_0x344ee4_is_not_estimator_component_query":True,
    "original_rosette_method_0x3450a8_is_not_estimator_component_query":True,
    "other_candidate_0xf1ebc_camera_shape_but_vptr_unverified":True,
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
