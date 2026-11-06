#!/usr/bin/env python3
"""Checkpoint340 source-execute original pair status5->group status6->FOV copy.

Original AddImage instruction chain, without changing its code:
  0x11de1c..0x11de34 sets score, record stack address, image index W26/W21,
  two source 3x3 f32 camera transforms, then BL 0x316e24.
  0x316e24 constructs 128-byte pair record, status=10 at +0x40.
  Original 0x11de44 stores status=5 at stack-record +0x40.
  Original 0x11de48 BL 0x3171cc appends 128-byte record to the exact
  estimator+0xf8 vector, using original 0x1246e8 copy constructor
  and original 0x318b28 grower when needed.
Stop at 0x11de4c before any original matcher or estimator finalizer.

The estimator pair-vector owner pointer at original [SP+0x28]
comes from original AddImage 0x11dae4..0x11daec (source-pinned),
and is set in this bounded synthetic ABI test to estimator+0xf8.

Only imported malloc, free, memcpy and opaque C++ +0x28
member copier are test-only shims. No original RANSAC, images,
rosette provider, registration, full finalizer or pixels execute.
"""
from __future__ import annotations
import argparse,hashlib,json,math,struct,sys
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X20,UC_ARM64_REG_W21,UC_ARM64_REG_W26,UC_ARM64_REG_X19,UC_ARM64_REG_X22,UC_ARM64_REG_X25,UC_ARM64_REG_X26
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"checkpoint328"))
import native_original_output_vector as copy

SHA=copy.EXPECTED_SHA
ENTRY=0x11de1c
STOP=0x11de4c
PAIR_INIT=0x316e24
PAIR_APPEND=0x3171cc
GROUP_SELECTION=0x317920
GROUP_RETURN=0x3179e0
GROUP_INDICES=0x249000
ESTIMATOR=0x245000
PAIR_HEADER=ESTIMATOR+0xf8
FOV_OWNER=0x247000
FOV_DEST=FOV_OWNER+0x48
FIRST_CAM=copy.STACK+0x1a0
SECOND_CAM=copy.STACK+0x170
TMP=copy.STACK+0xf0
SAVED_HEADER_PTR=copy.STACK+0x28

CASES=[
 ("empty_first_identity",0,1,0,0,"identity","identity"),
 ("empty_first_z30",0,1,0,0,"identity","z30"),
 ("empty_first_zneg30",0,1,0,0,"identity","zneg30"),
 ("empty_first_x90",2,5,0,0,"identity","x90"),
 ("empty_first_y90",3,7,0,0,"identity","y90"),
 ("empty_first_both_z30",0,3,0,0,"z30","z30"),
 ("empty_first_z30_zneg30",0,1,0,0,"z30","zneg30"),
 ("empty_first_zneg30_z30",0,1,0,0,"zneg30","z30"),
 ("reserve_two_identity",4,9,0,2,"identity","identity"),
 ("reserve_three_z30",1,2,0,3,"identity","z30"),
 ("append_existing_one",2,3,1,1,"identity","identity"),
 ("append_existing_two",5,11,2,2,"identity","z30"),
 ("append_spare_one",2,5,1,2,"identity","x90"),
 ("append_spare_two",0,5,2,4,"identity","identity"),
 ("append_after_high_status",1,4,1,1,"z30","x90"),
]
def identity():
 return [1.,0.,0.,0.,1.,0.,0.,0.,1.]
def matrix(kind):
 if kind=="identity":return identity()
 axis,theta={
   "z30":("z",30.0),"zneg30":("z",-30.0),
   "x90":("x",90.0),"y90":("y",90.0)}[kind]
 a=math.radians(theta);co=math.cos(a);si=math.sin(a)
 if axis=="x":return [1.,0.,0.,0.,co,-si,0.,si,co]
 if axis=="y":return [co,0.,si,0.,1.,0.,-si,0.,co]
 return [co,-si,0.,si,co,0.,0.,0.,1.]
def flat(mat):return struct.pack("<9f",*mat)
def run(raw,c):
 name,first,second,nprior,capacity,m1,m2=c
 vm,s=copy.make_vm(raw)
 for page in (0x11d000,0x316000,0x317000):
  vm.mem_map(page,0x1000)
  vm.mem_write(page,raw[page:page+0x1000])
 vm.mem_write(FIRST_CAM,flat(matrix(m1)))
 vm.mem_write(SECOND_CAM,flat(matrix(m2)))
 vm.mem_write(SAVED_HEADER_PTR,struct.pack("<Q",PAIR_HEADER))
 vm.reg_write(UC_ARM64_REG_X20,ESTIMATOR)
 vm.reg_write(UC_ARM64_REG_W26,first)
 vm.reg_write(UC_ARM64_REG_W21,second)
 old=[]
 if capacity:
  for j in range(nprior):
   oldrec=copy.record(0x80000001+j*17,j+11,j+12,j+17)
   vm.mem_write(copy.OLD+j*128,bytes(oldrec))
   old.append(bytes(oldrec))
  vm.mem_write(PAIR_HEADER,struct.pack("<QQQ",copy.OLD,copy.OLD+nprior*128,copy.OLD+capacity*128))
 else:
  assert nprior==0
  vm.mem_write(PAIR_HEADER,bytes(24))
 pcs=[]
 def stop_hook(u,pc,size,ud):
  pcs.append(pc)
  if pc==STOP:u.emu_stop()
 vm.hook_add(UC_HOOK_CODE,stop_hook)
 try:
  vm.emu_start(ENTRY,STOP+4,timeout=2_500_000,count=20000)
 except Exception:
  print("CHECKPOINT339_PAIR_PRODUCER_DIAGNOSTIC",name,"pcs",[hex(z) for z in s["pcs"][-32:]],"observed",[hex(z) for z in pcs[-22:]])
  raise
 assert pcs and pcs[0]==ENTRY and pcs[-1]==STOP,(name,pcs[-12:])
 assert PAIR_INIT in s["pcs"] and PAIR_APPEND in s["pcs"],(name,"real producer not executed")
 temp=bytes(vm.mem_read(TMP,128))
 assert struct.unpack_from("<Iii",temp,0x40)==(5,first,second),(name,"source original status initialization/patch",temp[0x40:0x4c].hex())
 assert temp[0x50:0x80]==bytes(48),(name,"source zero nested owned arrays")
 begin,end,cap=struct.unpack("<QQQ",bytes(vm.mem_read(PAIR_HEADER,24)))
 assert end-begin==(nprior+1)*128,(name,hex(begin),hex(end))
 expected_cap=max(nprior+1,capacity*2) if nprior>=capacity else capacity
 assert (cap-begin)//128==expected_cap,(name,(cap-begin)//128,expected_cap)
 if nprior<capacity:
  assert begin==copy.OLD,(name,"source original direct append changed ownership unexpectedly")
 else:
  assert begin not in (copy.OLD,TMP)
  assert s["alloc"] and s["alloc"][0]["bytes"]==expected_cap*128,(name,s["alloc"])
 if nprior:
  for i,oldrec in enumerate(old):
   after=bytes(vm.mem_read(begin+i*128,128))
   assert after[:0x28]==oldrec[:0x28],(name,i,"old prefix changed")
   assert after[0x40:0x4c]==oldrec[0x40:0x4c],(name,i,"old status/indices changed")
 dest=bytes(vm.mem_read(begin+nprior*128,128))
 assert dest[:0x28]==temp[:0x28],(name,"new record prefix not copied")
 assert dest[0x40:0x4c]==temp[0x40:0x4c],(name,"new record status/endpoints not copied")
 assert dest[0x50:0x80]==bytes(48),(name,"source nested record unexpectedly aliases vectors")
 assert s["member_copy"]>=1,(name,"original +0x28 C++ member copy not reached")

 # Execute ORIGINAL 0x317920 group-winner source on the newly
 # source-constructed AddImage record, using a synthetic one-element
 # group index. Parent graph-group construction is NOT executed.
 assert struct.unpack("<I",bytes(vm.mem_read(begin+nprior*128+0x40,4)))[0]==5
 vm.mem_write(GROUP_INDICES,struct.pack("<i",nprior))
 vm.mem_write(copy.STACK+0x10,bytes(8))
 vm.mem_write(copy.STACK+0x20,bytes(8))
 vm.mem_write(copy.STACK+0x28,struct.pack("<QQ",PAIR_HEADER,0))
 vm.mem_write(copy.STACK+0x0c,struct.pack("<I",3))
 vm.reg_write(UC_ARM64_REG_X19,PAIR_HEADER)
 vm.reg_write(UC_ARM64_REG_X26,GROUP_INDICES)
 vm.reg_write(UC_ARM64_REG_X25,GROUP_INDICES+4)
 graph_pcs=[]
 def graph_hook(u,pc,size,ud):
  graph_pcs.append(pc)
  if pc==GROUP_RETURN:u.emu_stop()
 vm.hook_add(UC_HOOK_CODE,graph_hook)
 try:
  vm.emu_start(GROUP_SELECTION,GROUP_RETURN+4,timeout=2_500_000,count=1000)
 except Exception:
  print("CHECKPOINT340_GRAPH_JOIN_DIAGNOSTIC",name,"pcs",[hex(x) for x in graph_pcs[-30:]])
  raise
 assert graph_pcs and graph_pcs[0]==GROUP_SELECTION and graph_pcs[-1]==GROUP_RETURN,(name,graph_pcs[-20:])
 assert 0x3179d8 in graph_pcs,(name,"native status writer not executed")
 mutated_record=bytes(vm.mem_read(begin+nprior*128,128))
 assert struct.unpack_from("<I",mutated_record,0x40)[0]==6,(name,"original 5-to-6 status")
 assert struct.unpack_from("<I",mutated_record,0x24)[0]==0xbf800000,(name,"source score -1.0")
 assert mutated_record[:0x24]==dest[:0x24],(name,"rotation payload modified")
 assert mutated_record[0x44:0x80]==dest[0x44:0x80],(name,"other field changes")
 assert struct.unpack("<I",bytes(vm.mem_read(copy.STACK+0x0c,4)))[0]==4,(name,"marker count")
 for i,oldrec in enumerate(old):
  prior_now=bytes(vm.mem_read(begin+i*128,128))
  assert prior_now[:0x28]==oldrec[:0x28] and prior_now[0x40:0x4c]==oldrec[0x40:0x4c],(name,i,"original previous record was mutated")

 # Join the actual original producer's live 128-byte estimator+0xf8
 # vector to the original finalizer's 0x11ec00..0x11ec18 copy, all in
 # the SAME original emulated memory. No synthesizing any source record
 # after the original 0x316e24 constructor and 0x3171cc append.
 vm.mem_map(0x11e000,0x1000)
 vm.mem_write(0x11e000,raw[0x11e000:0x11f000])
 vm.mem_write(ESTIMATOR+0x270,struct.pack("<Q",FOV_OWNER))
 vm.mem_write(FOV_DEST,bytes(24))
 before_pair=bytes(vm.mem_read(begin,(nprior+1)*128))
 vm.reg_write(UC_ARM64_REG_X19,ESTIMATOR)
 vm.reg_write(UC_ARM64_REG_X22,0)
 joined=[]
 def copy_join_stop(u,pc,size,ud):
  joined.append(pc)
  if pc==0x11ec18:u.emu_stop()
 vm.hook_add(UC_HOOK_CODE,copy_join_stop)
 try:
  vm.emu_start(0x11ec00,0x11ec1c,timeout=2_500_000,count=20000)
 except Exception:
  print("CHECKPOINT339_PRODUCER_FOV_JOIN_DIAGNOSTIC",name,"pcs",[hex(x) for x in s["pcs"][-30:]],"caller",[hex(x) for x in joined[-15:]])
  raise
 assert joined and joined[0]==0x11ec00 and joined[-1]==0x11ec18,(name,"finalizer did not return from copy")
 assert 0x124098 in s["pcs"],(name,"original FOV copy helper not executed")
 fbegin,fend,fcap=struct.unpack("<QQQ",bytes(vm.mem_read(FOV_DEST,24)))
 assert fend-fbegin==(nprior+1)*128,(name,"original FOV copy output size")
 assert fbegin!=begin,(name,"source estimator pair and FOV destination alias")
 fov_source_records=[]
 for i in range(nprior+1):
  srcbytes=bytes(vm.mem_read(begin+i*128,128))
  fovbytes=bytes(vm.mem_read(fbegin+i*128,128))
  assert fovbytes[:0x28]==srcbytes[:0x28],(name,i,"FOV copied 40-byte prefix")
  assert fovbytes[0x40:0x4c]==srcbytes[0x40:0x4c],(name,i,"FOV full u32 status/index copy")
  assert fovbytes[0x50:0x80]==bytes(48),(name,i,"FOV nested empty source")
  fov_source_records.append({
   "status":struct.unpack_from("<I",fovbytes,0x40)[0],
   "endpoints":list(struct.unpack_from("<ii",fovbytes,0x44)),
   "source_40_hex":fovbytes[:40].hex(),
  })
 assert bytes(vm.mem_read(begin,(nprior+1)*128))==before_pair,(name,"finalizer transfer mutates estimator pair source")
 assert (fcap-fbegin)//128==nprior+1,(name,"FOV assignment capacity not exact")

 matrix_bits=list(struct.unpack("<9I",dest[:36]))
 assert matrix_bits==list(struct.unpack("<9I",temp[:36]))
 return {
  "name":name,"original_image_indices":[first,second],
  "source_matrix_first":m1,"source_matrix_second":m2,
  "original_prior_records":nprior,"original_prior_capacity":capacity,
  "source_new_record_status_initialized_10_then_overwritten_5":True,
  "source_record_size":128,"source_pair_record_f32_matrix_bits":matrix_bits,
  "source_new_record_first_40_hex":dest[:40].hex(),
  "source_new_record_full_status_u32":struct.unpack_from("<I",dest,0x40)[0],
  "source_original_pair_creator_to_fov_copier_joined":True,
  "source_initial_status_u32":5,
  "source_group_selected_record_index":nprior,
  "source_status_after_native_graph_group":6,
  "source_score_after_native_graph_group_bits":0xbf800000,
  "source_original_graph_group_winner_instructions_executed":True,
  "source_original_group_selection_is_synthetic":True,
  "source_original_FOV_owner_vector_is_separately_allocated":True,
  "source_original_FOV_pair_copy_helper_called":True,
  "source_original_FOV_copied_record_metadata":fov_source_records,
  "source_final_FOV_pair_status":fov_source_records[-1]["status"],
  "source_original_FOV_output_capacity_records":(fcap-fbegin)//128,

  "source_new_record_endpoints_i32":list(struct.unpack_from("<ii",dest,0x44)),
  "source_new_record_nested_pointer_headers_zero":True,
  "source_original_destination_capacity":(cap-begin)//128,
  "source_original_append_used_grower":0x318b28 in s["pcs"],
  "source_original_append_used_constructor":copy.COPY_ENTRY in s["pcs"],
  "source_malloc_requests_bytes":[d["bytes"] for d in s["alloc"]],
  "source_memcpy_calls_bytes":s["memcpy"],
  "source_member_copy_stub_calls":s["member_copy"],
  "source_previous_storage_freed":copy.OLD in s["free"],
  "source_original_opcode_count":len(s["pcs"]),
  "source_stop_pc":hex(pcs[-1]),
 }
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint340-original-pair-status-join.json"))
 a=p.parse_args()
 raw=a.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 pins={
  0x11dae4:("add","x8, x20, #0xf8"),
  0x11daec:("str","x8, [sp, #0x28]"),
  0x11de1c:("movi","d0, #0000000000000000"),
  0x11de20:("add","x0, sp, #0xf0"),
  0x11de24:("add","x3, sp, #0x1a0"),
  0x11de28:("add","x4, sp, #0x170"),
  0x11de2c:("mov","w1, w26"),
  0x11de30:("mov","w2, w21"),
  0x11de34:("bl","#0x316e24"),
  0x11de38:("mov","w8, #5"),
  0x11de3c:("add","x1, sp, #0xf0"),
  0x11de40:("ldr","x0, [sp, #0x28]"),
  0x11de44:("str","w8, [sp, #0x130]"),
  0x11de48:("bl","#0x3171cc"),
  0x316e4c:("stp","w8, w1, [x0, #0x40]"),
  0x316e50:("str","w2, [x0, #0x48]"),
  0x3171f8:("mov","x0, x20"),
  0x3171fc:("bl","#0x1246e8"),
  0x317228:("b","#0x318b28"),
  0x11ec00:("ldr","x21, [x19, #0x270]"),
  0x11ec04:("add","x0, x21, #0x48"),
  0x11ec10:("ldp","x1, x2, [x19, #0xf8]"),
  0x11ec14:("bl","#0x124098"),
  0x11ec18:("ldp","x1, x2, [x19, #0x110]"),
  0x317920:("cmp","x26, x25"),
  0x317994:("add","x8, x8, x10, lsl #7"),
  0x3179d8:("str","w8, [x9]"),
 }
 for pc,expected in pins.items():
  ins=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
 rows=[run(raw,c) for c in CASES]
 report={
  "checkpoint":340,"original_elf_sha256":SHA,"opcode_pins":len(pins),
  "source_original_addimage_pair_record_creation_and_append_joined":True,
  "source_original_unmodified_constructor_0x316e24_executed":True,
  "source_original_unmodified_append_0x3171cc_executed":True,
  "source_original_128byte_copy_and_growth_executed":True,
  "original_full_addimage_successful_return_executed":False,
  "source_original_matcher_and_RANSAC_executed_in_this_probe":False,
  "source_camera_matrices_are_synthetic":True,
  "source_original_bionic_memory_and_opaque_member_copy_stubbed":True,
  "source_original_FOV_transfer_executed_in_this_probe":True,
  "source_original_addimage_constructor_through_finalizer_transfer_joined":True,
  "source_original_status5_to6_graph_group_joined":True,
  "source_full_graph_partition_executed":False,
  "cases":rows,
 }
 a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 for r in rows:
  print("CHECKPOINT340_STATUS_CASE_PASS",r["name"],"status",r["source_new_record_full_status_u32"],
        "indices",r["source_new_record_endpoints_i32"],
        "capacity",r["source_original_destination_capacity"],
        "alloc",r["source_malloc_requests_bytes"],
        "f32",list(map(hex,r["source_pair_record_f32_matrix_bits"])))
 print("CHECKPOINT340_ORIGINAL_STATUS_GROUP_JOIN_PASS",len(rows),len(pins))
if __name__=="__main__":main()
