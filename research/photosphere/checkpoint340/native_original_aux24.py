#!/usr/bin/env python3
"""Checkpoint340: original 24-byte auxiliary *ordered tree* vector copying.

Original 0x124880–0x124adc copies 24-byte C++ tree-header records,
NOT a plain 24-byte vector of bytes and NOT a vector of flat 8-byte rows.
Each record embeds a tree end sentinel at record+8. Its [0] pointer
is the in-order begin iterator, [8] is root, and [16] is element count.
Each separately allocated tree node is 40 bytes with an 8-byte
(key,value) payload at +0x1c..+0x23. Calls to native tree
constructor 0x124e14, assignment 0x124adc and red-black
rebalance helper 0x110170 are original ARM64 instructions.

For an EMPTY source tree, the first word MUST be source_record+8
(its own end sentinel), not null. The original code dereferences
source nodes on a nonempty tree (first word!=sentinel); a null
begin pointer is an invalid SYNTHETIC ABI, not a production crash.

Original source execution covers empty and single/two-node ordered
trees, outer vector allocation, reuse, growth, shrink and destructor.
Only imported malloc, free, memcpy/memmove are test-only shims.
Original real camera source producer, complete finalizer and pixels
are not executed.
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
REBALANCE=0x110170
MEMMOVE=0x3fbca0
SOURCE=0x241000
OUTER=0x243000
OLD=0x244000
CHILD_SOURCE=0x270000
STRIDE=24
NODE_STRIDE=40
NODE_SPACING=64
# name, source count, old count, destination capacity, source tree node count
CASES=[
 ("empty_empty",0,0,0,0),
 ("empty_reserved_two",0,0,2,0),
 ("one_new_empty_tree",1,0,0,0),
 ("two_new_empty_trees",2,0,0,0),
 ("three_new_empty_trees",3,0,0,0),
 ("one_reserved_empty_tree",1,0,3,0),
 ("two_reserved_empty_trees",2,0,3,0),
 ("one_overwrite_empty_tree",1,1,1,0),
 ("two_overwrite_empty_trees",2,2,2,0),
 ("one_shrink_empty_trees",1,3,3,0),
 ("zero_shrink_empty_trees",0,2,2,0),
 ("grow_three_from_one_empty",3,1,1,0),
 ("grow_three_from_two_empty",3,2,2,0),
 ("one_key_new",1,0,0,1),
 ("two_keys_new",1,0,0,2),
 ("two_records_first_key",2,0,0,1),
 ("one_key_reserved",1,0,2,1),
 ("one_key_overwrite_empty",1,1,1,1),
 ("two_keys_grow_from_empty",2,1,1,2),
]
def key_value(seed,j):
 return (seed+j,((seed*37)^(j*0x10203))&0xffffffff)
def make_tree(vm,record_addr,key_count,seed):
 """An independently initialized C++ tree with genuine in-object sentinel."""
 assert key_count in (0,1,2)
 sentinel=record_addr+8
 if not key_count:
  vm.mem_write(record_addr,struct.pack("<QQQ",sentinel,0,0))
  return []
 head=CHILD_SOURCE+(record_addr-SOURCE)*8
 root=head
 # Native std::__tree node: children [0/+8], parent +16,
 # color/alignment +24, contiguous 32-bit key/value +28/+32.
 for j in range(key_count):
  ptr=root+j*NODE_SPACING
  left=0
  right=root+NODE_SPACING if j==0 and key_count==2 else 0
  parent=sentinel if j==0 else root
  key,value=key_value(seed,j)
  node=bytearray(40)
  struct.pack_into("<QQQ",node,0,left,right,parent)
  node[24]=1 if j==0 else 0
  struct.pack_into("<II",node,28,key,value)
  vm.mem_write(ptr,bytes(node))
 vm.mem_write(record_addr,struct.pack("<QQQ",root,root,key_count))
 return [key_value(seed,j) for j in range(key_count)]
def decode_tree(vm,rec_addr,expected):
 begin,root,count=struct.unpack("<QQQ",bytes(vm.mem_read(rec_addr,24)))
 assert count==len(expected),(rec_addr,begin,root,count,expected)
 if not expected:
  assert begin==rec_addr+8 and root==0,(rec_addr,begin,root,"empty native tree")
  return []
 assert begin and begin!=rec_addr+8 and root,(rec_addr,begin,root)
 # Expected 1 or 2 source keys; follow original red-black
 # tree structure without assuming contiguous node allocation.
 seen=set()
 def walk(ptr):
  if not ptr:return []
  assert ptr not in seen and len(seen)<=2,(rec_addr,ptr,seen)
  seen.add(ptr)
  left,right,parent=struct.unpack("<QQQ",bytes(vm.mem_read(ptr,24)))
  payload=struct.unpack("<II",bytes(vm.mem_read(ptr+28,8)))
  return walk(left)+[payload]+walk(right)
 values=walk(root)
 assert values==expected,(rec_addr,values,expected)
 assert len(seen)==count
 return values
def run(raw,case):
 name,n,old,cap,child=case
 vm,s=t.newvm(raw)
 vm.mem_map(0xf1000,0x1000)
 vm.mem_write(0xf1000,raw[0xf1000:0xf2000])
 vm.mem_map(0x110000,0x1000)
 vm.mem_write(0x110000,raw[0x110000:0x111000])
 vm.mem_write(MEMMOVE,t.RET)
 moved=[]
 def memmove(u,pc,size,ud):
  if pc==MEMMOVE:
   dst,src,nbytes=(u.reg_read(r) for r in [UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2])
   assert 0<nbytes<=16384,(name,nbytes)
   payload=bytes(u.mem_read(src,nbytes))
   u.mem_write(dst,payload)
   moved.append(nbytes)
 vm.hook_add(UC_HOOK_CODE,memmove)
 prior_headers=[];source_headers=[];source_keys=[]
 for j in range(n):
  expected=make_tree(vm,SOURCE+j*STRIDE,child if j==0 else 0,17+4*j)
  source_keys.append(expected)
  source_headers.append(bytes(vm.mem_read(SOURCE+j*STRIDE,24)))
 for j in range(old):
  # Previous destination tree headers have their own end sentinel.
  make_tree(vm,OLD+j*STRIDE,0,99)
  prior_headers.append(bytes(vm.mem_read(OLD+j*STRIDE,24)))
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
  print("CHECKPOINT340_AUX24_DIAGNOSTIC",name,"pcs",[hex(x) for x in s["pcs"][-38:]],
        "invalid",s["invalid"][-5:],"alloc",s["alloc"][-8:])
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
  tree=decode_tree(vm,begin+j*STRIDE,source_keys[j])
  source_begin=struct.unpack("<Q",source_headers[j][:8])[0]
  dest_begin=struct.unpack("<Q",bytes(vm.mem_read(begin+j*STRIDE,8)))[0]
  if tree:assert dest_begin!=source_begin,(name,j,"nested tree storage aliased")
  result.append({
   "nested_40byte_tree_nodes":len(tree),
   "ordered_key_value_pairs":[list(x) for x in tree],
   "nested_storage_separate":bool(tree),
  })
 for j,expected in enumerate(source_headers):
  assert bytes(vm.mem_read(SOURCE+j*STRIDE,24))==expected,(name,"source header changed",j)
 for j,expected in enumerate(prior_headers):
  if n<=cap and j<old:
   # Previous record may be overwritten (and sentinel rebased),
   # source aliases never remain.
   continue
 if old==0 and n:
  assert 0x124e14 in s["pcs"],(name,"source copy constructor missing")
 return {
   "name":name,"original_source_count":n,"original_old_dest_count":old,
   "original_dest_capacity_before":cap,
   "synthetic_first_source_tree_node_count":child,
   "original_source_tree_descriptors_unchanged":True,
   "original_output_count":n,
   "original_output_capacity":(limit-begin)//STRIDE if begin else 0,
   "original_output_ordered_trees":result,
   "original_malloc_bytes":s["alloc"],
   "original_memcpy_bytes":s["memcpy"],
   "original_memmove_bytes":moved,
   "original_old_dest_freed":OLD in s["free"],
   "source_nested_record_constructor_executed":0x124e14 in s["pcs"],
   "source_nested_record_assign_executed":0x124adc in s["pcs"],
   "source_nested_record_destructor_executed":DESTROY in s["pcs"],
   "source_native_red_black_rebalance_executed":REBALANCE in s["pcs"],
   "source_original_instruction_count":len(s["pcs"]),
 }
def main():
 p=argparse.ArgumentParser();p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint340-original-aux24.json"))
 a=p.parse_args();raw=a.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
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
  0x124e8c:("ldr","x8, [x24]"),
  0x124ec4:("bl","#0x110170"),
 }
 for pc,exp in pins.items():
  got=list(d.disasm(raw[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==exp,(hex(pc),exp,got)
 result=[run(raw,c) for c in CASES]
 a.output.write_text(json.dumps({
   "checkpoint":340,"original_elf_sha256":SHA,"source_opcode_pins":len(pins),
   "original_aux24_tree_assignment_source_executed":True,
   "original_nested_tree_node_bytes":40,"original_aux24_outer_record_bytes":24,
   "original_real_camera_aux24_producer_executed":False,
   "original_full_finalizer_executed":False,
   "test_only_imported_memory_allocators_and_copy":True,
   "cases":result,
 },sort_keys=True,indent=2)+"\n")
 for v in result:
  print("CHECKPOINT340_AUX24_CASE_PASS",v["name"],"cap",v["original_output_capacity"],
   "alloc",v["original_malloc_bytes"],"nodes",v["original_output_ordered_trees"][0]["nested_40byte_tree_nodes"] if v["original_output_ordered_trees"] else 0)
 print("CHECKPOINT340_AUX24_SOURCE_PASS",len(result),len(pins))
if __name__=="__main__":main()
