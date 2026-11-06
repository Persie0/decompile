#!/usr/bin/env python3
"""Checkpoint340: execute original 24-byte owned auxiliary vector assignment.

Original 0x124880–0x124adc operates on 24-byte descriptors, each
holding a nested owned 8-byte-stride C++ vector. The input ABI is
X0=destination outer std::vector header, X1=source begin, X2=source
end. Original per-record nested deep copy functions 0x124adc and
0x124e14 and native destructor 0xf1728 are NOT stubbed.

Only imported Bionic allocator, delete, memcpy and optional memmove
are test-only shims. No original AddImage/Ceres execution.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"checkpoint338"))
import native_original_pair_transfer as t
SHA=t.SHA
ENTRY=0x124880
DESTROY=0xf1728
MEMMOVE=0x3fbca0
SOURCE=0x241000
OUTER=0x243000
OLD=0x244000
CHILD_SOURCE=0x270000
CHILD_OLD=0x272000
STRIDE=24
# name, source count, current count, old capacity, nested rows in first source
CASES=[
 ("empty_empty",0,0,0,0),
 ("empty_reserved_two",0,0,2,0),
 ("one_new_empty",1,0,0,0),
 ("two_new_empty",2,0,0,0),
 ("three_new_empty",3,0,0,0),
 ("one_reserved_empty",1,0,3,0),
 ("two_reserved_empty",2,0,3,0),
 ("one_overwrite_empty",1,1,1,0),
 ("two_overwrite_empty",2,2,2,0),
 ("one_shrink_empty",1,3,3,0),
 ("zero_shrink_empty",0,2,2,0),
 ("grow_three_from_one",3,1,1,0),
 ("grow_three_from_two",3,2,2,0),
 ("one_nested8",1,0,0,1),
 ("one_nested16",1,0,0,2),
 ("two_first_nested8",2,0,0,1),
 ("nested_reserved_two",1,0,2,2),
 ("nested_overwrite",1,1,1,1),
 ("nested_grow_from_one",2,1,1,2),
]
def rows(seed,n):
 return b"".join(struct.pack("<Q",0x0123456789abcdef^(seed<<32)^j) for j in range(n))
def run(raw,case):
 name,n,old,cap,child=case
 vm,s=t.newvm(raw)
 vm.mem_map(0xf1000,0x1000)
 vm.mem_write(0xf1000,raw[0xf1000:0xf2000])
 vm.mem_write(MEMMOVE,t.RET)
 moved=[]
 def shim(u,pc,size,ud):
  if pc==MEMMOVE:
   dst,src,nbytes=(u.reg_read(r) for r in [UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2])
   assert 0<nbytes<=16384,(name,nbytes)
   payload=bytes(u.mem_read(src,nbytes))
   u.mem_write(dst,payload)
   moved.append(nbytes)
 vm.hook_add(UC_HOOK_CODE,shim)
 before=[]
 for j in range(n):
  b=bytearray(24)
  if j==0 and child:
   payload=rows(17,child)
   at=CHILD_SOURCE
   vm.mem_write(at,payload)
   struct.pack_into("<QQQ",b,0,at,at+len(payload),at+len(payload))
  vm.mem_write(SOURCE+j*STRIDE,bytes(b))
  before.append(bytes(b))
 old_headers=[]
 for j in range(old):
  b=bytes(24)
  vm.mem_write(OLD+j*STRIDE,b)
  old_headers.append(b)
 if cap:
  vm.mem_write(OUTER,struct.pack("<QQQ",OLD,OLD+old*STRIDE,OLD+cap*STRIDE))
 else:
  assert old==0
  vm.mem_write(OUTER,bytes(24))
 vm.reg_write(UC_ARM64_REG_X0,OUTER)
 vm.reg_write(UC_ARM64_REG_X1,SOURCE)
 vm.reg_write(UC_ARM64_REG_X2,SOURCE+n*STRIDE)
 try:
  vm.emu_start(ENTRY,t.RETURN+4,timeout=2_000_000,count=14000)
 except Exception:
  print("CHECKPOINT340_AUX24_DIAGNOSTIC",name,"pc",[hex(x) for x in s["pcs"][-35:]],
    "invalid",s["invalid"][-5:],"malloc",s["alloc"][-5:])
  raise
 assert s["pcs"] and s["pcs"][0]==ENTRY and s["pcs"][-1]==t.RETURN,(name,s["pcs"][-16:])
 begin,end,limit=struct.unpack("<QQQ",bytes(vm.mem_read(OUTER,24)))
 assert end-begin==n*STRIDE,(name,end-begin,n)
 assert limit>=end,(name,begin,end,limit)
 if n<=cap:
  if cap:assert begin==OLD,(name,hex(begin),hex(OLD))
  else:assert begin==end==limit==0,(name,begin,end,limit)
 else:
  assert begin and begin!=OLD and begin!=SOURCE,(name,hex(begin))
 result=[]
 for j in range(n):
  db,de,dc=struct.unpack("<QQQ",bytes(vm.mem_read(begin+j*STRIDE,24)))
  if j==0 and child:
   assert db and db!=CHILD_SOURCE and de-db==child*8 and dc>=de,(name,"owned nested",db,de,dc)
   expected=rows(17,child)
   actual=bytes(vm.mem_read(db,child*8))
   assert actual==expected,(name,"nested bytes")
  else:
   assert (db,de,dc)==(0,0,0),(name,j,(db,de,dc))
  result.append({
   "nested_8byte_rows":child if j==0 else 0,
   "nested_payload_hex":rows(17,child).hex() if j==0 else "",
   "output_is_independently_allocated":True if j==0 and child else None,
  })
 for j,expected in enumerate(before):
  assert bytes(vm.mem_read(SOURCE+j*STRIDE,24))==expected,(name,"source header modified",j)
 return {
   "name":name,"original_source_count":n,"original_old_dest_count":old,
   "original_dest_capacity_before":cap,
   "synthetic_first_source_nested_row_count":child,
   "original_source_descriptors_unchanged":True,
   "original_output_count":(end-begin)//STRIDE,
   "original_output_capacity":(limit-begin)//STRIDE if begin else 0,
   "original_output_nested_records":result,
   "original_malloc_bytes":s["alloc"],
   "original_memcpy_bytes":s["memcpy"],
   "original_memmove_bytes":moved,
   "original_old_dest_freed":OLD in s["free"],
   "source_nested_record_constructor_executed":0x124e14 in s["pcs"],
   "source_nested_record_assign_executed":0x124adc in s["pcs"],
   "source_nested_record_destructor_executed":DESTROY in s["pcs"],
   "source_original_instruction_count":len(s["pcs"]),
 }
def main():
 p=argparse.ArgumentParser();p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint340-original-aux24.json"))
 a=p.parse_args()
 raw=a.elf.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 d=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 pins={
  0x124880:("str","x30, [sp, #-0x60]!"),
  0x1248f0:("bl","#0xf1728"),
  0x124974:("bl","#0x124adc"),
  0x1249b4:("bl","#0x124e14"),
  0x1249e8:("bl","#0xf1728"),
  0x124a68:("bl","#0x3f19f4"),
  0x124a9c:("bl","#0x124e14"),
  0x124ad0:("ret",""),
 }
 for pc,exp in pins.items():
  got=list(d.disasm(raw[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==exp,(hex(pc),exp,got)
 result=[run(raw,c) for c in CASES]
 a.output.write_text(json.dumps({
   "checkpoint":340,"original_elf_sha256":SHA,"source_opcode_pins":len(pins),
   "original_aux24_outer_and_nested_assignment_source_executed":True,
   "test_only_imported_memory_allocators_and_copy":True,
   "original_real_camera_aux24_producer_executed":False,
   "original_full_finalizer_executed":False,
   "cases":result,
 },sort_keys=True,indent=2)+"\n")
 for v in result:
  print("CHECKPOINT340_AUX24_CASE_PASS",v["name"],"count",v["original_output_count"],
   "cap",v["original_output_capacity"],"alloc",v["original_malloc_bytes"],
   "nested",v["original_output_nested_records"][0]["nested_8byte_rows"] if v["original_output_nested_records"] else 0)
 print("CHECKPOINT340_AUX24_SOURCE_PASS",len(result),len(pins))
if __name__=="__main__":main()
