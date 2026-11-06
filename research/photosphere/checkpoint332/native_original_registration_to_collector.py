#!/usr/bin/env python3
"""Checkpoint332 original post-registration gate → collector → FOV gate.

Executes the unmodified original GCam ARM64 FOV estimator starting
*immediately after* its virtual registration producer returns at
0xf10c8. For successful registration W0 bit 0, runs actual original
0xf10c8..f10ec, entire original 0x318770 collector and selected-record
helpers, then original FOV acceptance gate to accepted/rejected PC.

The upstream producer and its 128-byte pair-record data are deliberately
synthetic/test-controlled; original Ceres, camera intrinsics and real
device pipeline are NOT executed. For failed registration, source
branches directly to diagnostic/cleanup entry 0xf11e0, with no
collector call and no FOV getter.
"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"checkpoint329"))
from native_original_collector_gate import (
 SHA, make_vm, get, put, rows_to_bytes, RETURN, GATE, GATE_OK,
 GATE_FAILED, SP, INPUT, INPUT_ROWS, FOCAL, MODEL, VTABLE,
 PREP, GETTER,
)

ENTRY=0xf10c8
REGISTRATION_FAILED_STOP=0xf11e0
COLLECTOR=0x318770

# Name, upstream registration return, selected pair-record tuples
# (first i32, second i32, full status u32), expected FOV acceptance.
CASES=[
 ("upstream_failure_zero_records",0,[],None),
 ("upstream_failure_even_status",2,[(0,1,0)],None),
 ("upstream_failure_high_bit",0x80000000,[(0,1,0)],None),
 ("upstream_failure_nonzero_pair",0,[(0,1,0x80000001)],None),
 ("upstream_success_empty",1,[],True),
 ("upstream_success_high_bit_empty",0x80000001,[],True),
 ("upstream_success_even_plus_one",3,[(0,1,0)],True),
 ("upstream_success_single_status_zero",1,[(0,1,0)],True),
 ("upstream_success_single_status_one",1,[(0,1,1)],False),
 ("upstream_success_single_status_high_bit",1,[(0,1,0x80000000)],False),
 ("upstream_success_first_zero_second_nonzero",1,[(0,1,0),(0,2,0x80000001)],False),
 ("upstream_success_first_nonzero_second_zero",1,[(0,2,0xffffffff),(0,1,0)],False),
 ("upstream_success_two_zero",1,[(0,1,0),(0,2,0)],True),
 ("upstream_success_nonmatching_ignored",1,[(1,3,0x80000000),(0,2,0)],True),
 ("upstream_success_last_nonzero",1,[(0,1,0),(0,2,0),(0,3,2)],False),
 ("upstream_success_three_zero",0xffffffff,[(0,1,0),(0,2,0),(0,3,0)],True),
]

def run_case(binary,case):
 name,registration_status,records,expected_ok=case
 u,st=make_vm(binary)
 # The caller's original X21 is SP+0xd0, and its +0x48 is the
 # begin/end descriptor of original 128-byte pair input records.
 u.mem_write(INPUT+0x48,struct.pack("<QQ",INPUT_ROWS,INPUT_ROWS+len(records)*128))
 if records:
  u.mem_write(INPUT_ROWS,rows_to_bytes(records))
 # A source-original return from the 0xf1d48 registration producer
 # has been intentionally stubbed: we supply its observed return W0.
 put(u,"SP",SP)
 put(u,"X0",registration_status)
 put(u,"X21",INPUT)
 put(u,"X19",FOCAL)
 put(u,"X30",RETURN)
 u.mem_write(FOCAL,b"\0"*4)
 # Native FOV gate loads its temporary camera/model graph from SP+0x70
 u.mem_write(SP+0x70,struct.pack("<Q",MODEL))
 u.mem_write(MODEL,struct.pack("<Q",VTABLE))
 u.mem_write(VTABLE+0x20,struct.pack("<Q",PREP))
 u.mem_write(VTABLE+0x40,struct.pack("<Q",GETTER))
 flow={"pc_trace":[],"collector_calls":0,"visited_after_reg":False,"stop":None}
 def flow_hook(vm,pc,size,ud):
  flow["pc_trace"].append(pc)
  if pc==ENTRY:flow["visited_after_reg"]=True
  if pc==COLLECTOR:flow["collector_calls"]+=1
  if pc==GATE:st["phase"]="gate"
  if pc==REGISTRATION_FAILED_STOP:
   flow["stop"]=pc
   vm.emu_stop()
  if pc in (GATE_OK,GATE_FAILED):
   flow["stop"]=pc
 u.hook_add(UC_HOOK_CODE,flow_hook)
 u.emu_start(ENTRY, GATE_FAILED+4,timeout=2_000_000,count=20000)
 # Existing checkpoint329 hook stops the VM synchronously when it
 # sees GATE_OK/GATE_FAILED, so a subsequently registered hook is
 # not guaranteed to observe that same instruction. Read its actual
 # stop PC instead of requiring a second hook to observe it.
 if flow["stop"] is None and st["stop"] in (GATE_OK,GATE_FAILED):
  flow["stop"]=st["stop"]
 assert flow["visited_after_reg"]
 expected_stop=REGISTRATION_FAILED_STOP if expected_ok is None else (GATE_OK if expected_ok else GATE_FAILED)
 assert flow["stop"]==expected_stop,(name,flow["stop"],hex(expected_stop),[hex(v) for v in flow["pc_trace"][-15:]])
 expected_collector_calls=int(expected_ok is not None)
 assert flow["collector_calls"]==expected_collector_calls,(name,flow["collector_calls"])
 if expected_ok is None:
  assert not st["getter_calls"],name
  assert COLLECTOR not in flow["pc_trace"] and GATE not in flow["pc_trace"],name
 else:
  assert COLLECTOR in flow["pc_trace"] and GATE in flow["pc_trace"],name
  assert st["getter_calls"]==(["virtual_0x20","virtual_0x40"] if expected_ok else []),(name,st["getter_calls"])
  # The original collector writes its 128-byte output vector into
  # [SP+0x18]..[SP+0x28], then the original FOV gate reads it.
  ob,oe,oc=struct.unpack("<QQQ",bytes(u.mem_read(SP+0x18,24)))
  output=[struct.unpack_from("<Iii",bytes(u.mem_read(ob+j*128,128)),0x40) for j in range((oe-ob)//128)]
  expect=[(status,a,b) for a,b,status in records if a==0 or b==0]
  assert output==expect,(name,output,expect)
  if expected_ok:assert all(q[0]==0 for q in output)
  else:assert any(q[0]!=0 for q in output)
 focal_bits=struct.unpack("<I",bytes(u.mem_read(FOCAL,4)))[0]
 assert focal_bits==(0x42908000 if expected_ok else 0),(name,hex(focal_bits))
 return {
  "name":name,
  "registration_virtual_return_u32":registration_status,
  "original_registration_producer_executed":False,
  "synthetic_pair_inputs":[list(x) for x in records],
  "collector_called":bool(flow["collector_calls"]),
  "original_pair_gate_called":GATE in flow["pc_trace"],
  "original_fov_getter_stub_calls":st["getter_calls"],
  "original_fov_float32_bits_at_stop":focal_bits,
  "original_stop_pc":hex(flow["stop"]),
  "original_pc_count":len(flow["pc_trace"]),
  "original_full_collector_executed":expected_ok is not None,
 }

def main():
 p=argparse.ArgumentParser();p.add_argument("elf",type=Path);p.add_argument("--output",type=Path,default=Path("checkpoint332-original-gated-collector.json"));a=p.parse_args()
 data=a.elf.read_bytes()
 assert hashlib.sha256(data).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 pins={
  0xf10c8:("mov","w20, wzr"),
  0xf10cc:("tbz","w0, #0, #0xf11e0"),
  0xf10d0:("add","x0, x21, #0x48"),
  0xf10d4:("add","x3, sp, #0x18"),
  0xf10d8:("mov","w1, wzr"),
  0xf10dc:("mov","w2, #1"),
  0xf10e8:("bl","#0x318770"),
  0xf10ec:("ldp","x9, x8, [sp, #0x18]"),
  0x3187f8:("ldp","w9, w8, [x0, #0x44]"),
  0x317128:("ldr","w8, [x20, #0x40]"),
  0x31712c:("str","w8, [x19, #0x40]"),
  0xf1100:("ldr","w8, [x9, #0x40]"),
 }
 for pc,expected in pins.items():
  got=list(cs.disasm(data[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected,(hex(pc),expected,got)
 out=[run_case(data,c) for c in CASES]
 report={
  "checkpoint":332,"elf_sha256":SHA,"original_entry_pc":hex(ENTRY),
  "opcode_pins":len(pins),
  "original_post_registration_fragment_source_executed":True,
  "original_complete_pair_collector_source_executed_on_success":True,
  "original_status_gate_source_executed_on_success":True,
  "original_registration_and_pair_producer_executed":False,
  "original_device_pixels_executed":False,
  "cases":out,
 }
 a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 for row in out:print("CHECKPOINT332_CASE_PASS",row["name"],row["original_stop_pc"],row["collector_called"],hex(row["original_fov_float32_bits_at_stop"]))
 print("CHECKPOINT332_GATED_COLLECTOR_PASS",len(out),len(pins))
if __name__=="__main__":main()
