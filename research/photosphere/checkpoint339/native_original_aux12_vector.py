#!/usr/bin/env python3
"""Checkpoint339 original ARM64 12-byte auxiliary-vector copy oracle.

The original camera-update source at 0x11ee74..0x11ee88 copies
estimator+0x128 / +0x140 into FOV-owner+0x78 / +0x90 using
the same vector-assignment helper 0x12512c (106 source instructions).
The helper operates on 12-byte source elements, not 128-byte pairs.

Executes 0x12512c unchanged on allocated original native memory.
Test-only external libc allocator/free/memcpy/memmove shims, following
the exact original ABI. No full finalizer, original pair producer,
Ceres or real camera data is executed.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"checkpoint338"))
import native_original_pair_transfer as pairtransfer

SHA=pairtransfer.SHA
ENTRY=0x12512c
MEMMOVE=0x3fbca0
STRIDE=12
# name, source count, old count, destination capacity, seed
CASES=[
 ("empty_empty",0,0,0,1),
 ("empty_reserve_two",0,0,2,2),
 ("one_new",1,0,0,3),
 ("two_new",2,0,0,4),
 ("three_new",3,0,0,5),
 ("one_reserved",1,0,3,6),
 ("two_reserved",2,0,3,7),
 ("equal_capacity",3,0,3,8),
 ("one_overwrite",1,1,1,9),
 ("two_overwrite",2,2,2,10),
 ("one_shrink",1,3,3,11),
 ("empty_shrink",0,3,3,12),
 ("three_grow_from_one",3,1,1,13),
 ("five_grow_from_two",5,2,2,14),
 ("five_reserve_eight",5,3,8,15),
 ("four_shrink_from_five",4,5,6,16),
 ("six_new",6,0,0,17),
 ("six_overwrite",6,6,6,18),
]
def element(seed,j):
 return struct.pack("<iii",((j+1)*0x10101)^seed, -(1000+j*17+seed), 0x7f000000|(seed<<10)|j)

def run(raw,case):
 name,n,old,cap,seed=case
 vm,s=pairtransfer.newvm(raw)
 vm.mem_write(MEMMOVE,pairtransfer.RET)
 memmove=[]
 def moved(u,pc,size,ud):
  if pc==MEMMOVE:
   dst,src,length=(u.reg_read(r) for r in [UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2])
   assert 0<length<=8192,(name,length)
   data=bytes(u.mem_read(src,length))
   u.mem_write(dst,data)
   memmove.append(length)
 vm.hook_add(UC_HOOK_CODE,moved)
 src=b"".join(element(seed,j) for j in range(n))
 if src:vm.mem_write(pairtransfer.SRC,src)
 previous=b"".join(element(seed+117,j) for j in range(old))
 if previous:vm.mem_write(pairtransfer.OLD,previous)
 if cap:
  vm.mem_write(pairtransfer.HEADER,struct.pack("<QQQ",pairtransfer.OLD,pairtransfer.OLD+len(previous),pairtransfer.OLD+cap*STRIDE))
 else:
  assert old==0
  vm.mem_write(pairtransfer.HEADER,bytes(24))
 vm.reg_write(UC_ARM64_REG_X0,pairtransfer.HEADER)
 vm.reg_write(UC_ARM64_REG_X1,pairtransfer.SRC)
 vm.reg_write(UC_ARM64_REG_X2,pairtransfer.SRC+len(src))
 try:
  vm.emu_start(ENTRY,pairtransfer.RETURN+4,timeout=2_000_000,count=10000)
 except Exception:
  print("CHECKPOINT339_AUX_DIAGNOSTIC",name,[hex(x) for x in s["pcs"][-30:]],s["invalid"][-5:],s["alloc"][-6:])
  raise
 assert s["pcs"][0]==ENTRY and s["pcs"][-1]==pairtransfer.RETURN,(name,s["pcs"][-15:])
 begin,end,limit=struct.unpack("<QQQ",bytes(vm.mem_read(pairtransfer.HEADER,24)))
 assert end-begin==len(src),(name,begin,end,len(src))
 assert limit>=end,(name,limit,end)
 if n<=cap:
  if cap: assert begin==pairtransfer.OLD,(name,hex(begin))
  else: assert (begin,end,limit)==(0,0,0)
  assert (limit-begin)//STRIDE==cap if cap else True,(name,"capacity")
 else:
  assert begin not in (pairtransfer.OLD,pairtransfer.SRC),name
  assert (limit-begin)//STRIDE>=n,(name,(limit-begin)//STRIDE,n)
 destination=bytes(vm.mem_read(begin,end-begin)) if n else b""
 assert destination==src,(name,destination.hex(),src.hex())
 assert bytes(vm.mem_read(pairtransfer.SRC,len(src)))==src if src else True
 allocations=s["alloc"]
 if n>cap:assert allocations and allocations[0]>=n*STRIDE,(name,allocations)
 else:assert allocations==[],(name,allocations)
 return {
  "name":name,"input_count":n,"old_count":old,"old_capacity_count":cap,
  "source_12_byte_payload_hex":src.hex(),
  "prior_12_byte_payload_hex":previous.hex(),
  "source_original_input_unchanged":True,
  "original_output_12_byte_payload_hex":destination.hex(),
  "original_output_capacity_count":(limit-begin)//STRIDE if begin else 0,
  "original_allocations_bytes":allocations,
  "original_memcpy_bytes":s["memcpy"],
  "original_memmove_bytes":memmove,
  "original_old_storage_freed":pairtransfer.OLD in s["free"],
  "original_source_instruction_count":len(s["pcs"]),
  "original_aux_helper_entry":hex(s["pcs"][0]),
  "source_original_return_pc":hex(s["pcs"][-1]),
 }
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint339-original-12byte-vector.json"))
 a=p.parse_args()
 raw=a.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 pins={
  0x11ee74:("ldp","x1, x2, [x19, #0x128]"),
  0x11ee78:("add","x0, x22, #0x78"),
  0x11ee7c:("bl","#0x12512c"),
  0x11ee80:("ldp","x1, x2, [x19, #0x140]"),
  0x11ee84:("add","x0, x22, #0x90"),
  0x11ee88:("bl","#0x12512c"),
  0x12512c:("str","x30, [sp, #-0x50]!"),
  0x125148:("ldr","x23, [x0]"),
  0x1251e4:("bl","#0x3f19f4"),
  0x12521c:("bl","#0x3fbb60"),
  0x125264:("bl","#0x3fbca0"),
  0x125298:("bl","#0x3fbb60"),
  0x1252c8:("ret",""),
 }
 for pc,expected in pins.items():
  ins=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
 rows=[run(raw,c) for c in CASES]
 a.output.write_text(json.dumps({
  "checkpoint":339,"original_elf_sha256":SHA,"source_opcode_pins":len(pins),
  "original_12byte_vector_assign_source_executed":True,
  "original_real_camera_aux_vector_producer_executed":False,
  "original_original_aux_transfer_callers_executed":False,
  "imported_malloc_free_memcpy_memmove_test_stubbed":True,
  "cases":rows,
 },indent=2,sort_keys=True)+"\n")
 for r in rows:
  print("CHECKPOINT339_AUX12_CASE_PASS",r["name"],r["original_output_capacity_count"],r["original_allocations_bytes"],r["original_memcpy_bytes"],r["original_memmove_bytes"])
 print("CHECKPOINT339_AUX12_SOURCE_PASS",len(rows),len(pins))
if __name__=="__main__":main()
