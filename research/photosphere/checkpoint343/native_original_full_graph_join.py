#!/usr/bin/env python3
"""Checkpoint343: joined ORIGINAL ARM64 graph pipeline, not separately spliced stages.

Unmodified Google Camera 8.8.225 ARM64 0x3172a4 graph parent ->
0x317b28/0x318354 graph builder -> original 0x318084/0xf4b7c
numeric scorer -> 0x317574..0x317a44 original all-candidate
degree/cohort/winner/status6 loop, on ONE native memory graph.

All pair records, matrices, graph source and threshold are synthetic.
Only imported Bionic malloc/free/memcpy/memset/acosf/sinf are
test-only ABI stubs. By default stops BEFORE source cleanup
at 0x317a34 (zero candidates) or 0x317a44 (nonempty).
Optional --continue-marked-return executes success cleanup and return;
--continue-no-candidate-return also executes the no-candidate cleanup
branch through original return. Candidate-present but zero-mark error
reporting remains a separate, unverified native branch.
NO original camera capture, image matching, Ceres/FOV/device pixels.
"""
from __future__ import annotations
import argparse, hashlib, itertools, json, math, struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID
from unicorn.arm64_const import (
 UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
 UC_ARM64_REG_X9, UC_ARM64_REG_X23, UC_ARM64_REG_X29,
 UC_ARM64_REG_S0, UC_ARM64_REG_S8, UC_ARM64_REG_X30,
)
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x3172a4
BUILDER=0x318354
GRAPH_PREP=0x317b28
SCORER=0x318084
METRIC=0xf4b7c
SCORE_RETURN=0x31742c
CANDIDATE_STORE=0x317440
TRANSFER_START=0x317574
CANDIDATE_STEP=0x3175b0
COHORT=0x3177c4
WINNER=0x317920
MARK=0x3179d8
BACK_EDGE=0x317a2c
DONE=0x317a44
NONE=0x317a34
ACOS=0x3fbbd0
SIN=0x3fbbe0
ALLOC=0x3f19f4
FREE=0x3f1a98
MEMCPY=0x3fbb60
MEMSET=0x3fbba0
DATA=0x20000000
GRAPH=DATA+0x10000
PAIRS=DATA+0x20000
STACK=DATA+0xf8000
HEAP=DATA+0x120000
NESTED=DATA+0x210000
RETURN=DATA+0x2f0000
RET=bytes.fromhex("c0035fd6")
STATUS_ELIGIBLE={0,5,7,9,10}
I=[1.,0.,0.,0.,1.,0.,0.,0.,1.]

def f32(v):return struct.unpack("<f",struct.pack("<f",v))[0]
def bits(v):return struct.unpack("<I",struct.pack("<f",v))[0]
def unbits(w):return struct.unpack("<f",struct.pack("<I",w))[0]
def rotation(deg):
 t=math.radians(deg)
 c=f32(math.cos(t));s=f32(math.sin(t))
 return [c,-s,0.,s,c,0.,0.,0.,1.]
def p(a,b,deg=0.,status=5,score=1.):
 return (status,a,b,deg,score)
# The real source graph builder creates the two triplet vectors.
# Angular score inputs below are matrices on the corresponding PAIR
# records, not already-built triangle matrices.
CASES=[
 ("empty_graph",[],10.),
 ("one_edge",[p(0,1)],10.),
 ("chain",[p(0,1),p(1,2)],10.),
 ("triangle_identity",[p(0,1),p(1,2),p(0,2)],10.),
 ("triangle_angle_5",[p(0,1),p(1,2,5),p(0,2)],10.),
 ("triangle_angle_30",[p(0,1,0,5,4),p(1,2,30,5,2),p(0,2,0,5,6)],10.),
 ("triangle_angle_30_threshold_40",[p(0,1),p(1,2,30),p(0,2)],40.),
 ("triangle_status_0",[p(0,1,0,0,2),p(1,2,30,5,4),p(0,2,0,5,6)],10.),
 ("triangle_status_7",[p(0,1,0,5,2),p(1,2,30,7,4),p(0,2,0,5,6)],10.),
 ("triangle_invalid_status6",[p(0,1),p(1,2,30),p(0,2,0,6)],10.),
 ("triangle_reversed_edges",[p(1,0,0,5,5),p(2,1,30,5,1),p(2,0,0,5,9)],10.),
 ("triangle_reordered_pairs",[p(0,2,0,5,8),p(1,2,30,5,7),p(0,1,0,5,5)],10.),
 ("square_two_triangles",[p(0,1,0,5,4),p(1,2,0,5,1),p(2,3,0,5,9),
                           p(0,3,0,5,5),p(0,2,30,5,2)],10.),
 ("square_second_candidate_only",[p(0,1,30,5,4),p(1,2,0,5,1),p(2,3,0,5,9),
                                   p(0,3,0,5,5),p(0,2,30,5,2)],10.),
 ("two_disjoint_triangles",[p(0,1,0,5,6),p(1,2,30,5,2),p(0,2,0,5,4),
                             p(3,4,0,5,5),p(4,5,30,5,1),p(3,5,0,5,3)],10.),
 ("two_disjoint_one_below",[p(0,1,0,5,6),p(1,2,30,5,2),p(0,2,0,5,4),
                             p(3,4,0,5,5),p(4,5,5,5,1),p(3,5,0,5,3)],10.),
 ("k4_four_triangles",[p(0,1,0,5,7),p(0,2,30,5,2),p(0,3,0,5,9),
                        p(1,2,0,5,4),p(1,3,30,5,1),p(2,3,0,5,6)],10.),
 ("duplicate_edge_first_wins",[p(0,1,0,5,8),p(0,1,90,5,1),
                               p(1,2,30,5,2),p(0,2,0,5,7)],10.),
 ("duplicate_invalid_first",[p(0,1,90,6,8),p(0,1,0,5,1),
                              p(1,2,30,5,2),p(0,2,0,5,7)],10.),
 ("sparse_image_vertices",[p(2,5,0,5,8),p(5,8,30,5,1),p(2,8,0,5,2)],10.),
]

def graph_reference(pairs):
 mapping={}
 for i,(status,a,b,_,_) in enumerate(pairs):
  if status not in STATUS_ELIGIBLE:continue
  edge=tuple(sorted((a,b)))
  if edge[0]==edge[1]:continue
  if edge not in mapping:mapping[edge]=i
 if not mapping:return [],[],0
 vertex_count=max(max(edge) for edge in mapping)+1
 pair_triangles=[];image_triangles=[]
 for a,b,c in itertools.combinations(range(vertex_count),3):
  ab=mapping.get((a,b));ac=mapping.get((a,c));bc=mapping.get((b,c))
  if ab is not None and ac is not None and bc is not None:
   pair_triangles.append([ab,ac,bc])
   image_triangles.append([a,b,c])
 return pair_triangles,image_triangles,vertex_count

def main_case(raw,case,continue_marked_return=False,continue_no_candidate_return=False):
 name,pairs,threshold=case
 assert len(pairs)<100 and threshold>=0 and all(0<=a<64 and 0<=b<64 for _,a,b,_,_ in pairs)
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 origin=0x10000
 mapped=((len(raw)-origin+4095)//4096)*4096
 vm.mem_map(origin,mapped)
 vm.mem_write(origin,raw[origin:])
 vm.mem_map(DATA,0x300000)
 vm.mem_write(RETURN,RET)
 for pc in (ALLOC,FREE,MEMCPY,MEMSET,ACOS,SIN):vm.mem_write(pc,RET)
 before=bytearray(len(pairs)*128)
 for i,(status,a,b,deg,score) in enumerate(pairs):
  base=i*128
  before[base:base+36]=struct.pack("<"+"f"*9,*rotation(deg))
  struct.pack_into("<f",before,base+0x24,f32(score))
  struct.pack_into("<Iii",before,base+0x40,status,a,b)
  nested=NESTED+i*0x80
  vm.mem_write(nested,bytes([i+1])*28)
  struct.pack_into("<QQQ",before,base+0x50,nested,nested+28,nested+28)
  struct.pack_into("<QQQ",before,base+0x68,0,0,0)
 if before:vm.mem_write(PAIRS,bytes(before))
 vm.mem_write(GRAPH,struct.pack("<QQQ",PAIRS,PAIRS+len(before),PAIRS+len(before)))
 for off in (0x18,0x30,0x48):
  vm.mem_write(GRAPH+off,bytes(24))
 vm.reg_write(UC_ARM64_REG_X0,GRAPH)
 vm.reg_write(UC_ARM64_REG_S0,bits(threshold))
 vm.reg_write(UC_ARM64_REG_X30,RETURN)
 vm.reg_write(UC_ARM64_REG_SP,STACK)

 heap=HEAP
 pcs=[];alloc=[];frees=[];copies=[];memsets=[];math_calls=[]
 scorer_indices=[];triangle_score_words=[];candidate_ids=[];direct_store_candidates=[];native_compare_words=[];loop_counters=[]
 mark_pair_ids=[];invalid=[]
 snapshot={}
 def bad(u,access,addr,size,value,ud):
  invalid.append((access,hex(addr),size,hex(pcs[-1] if pcs else 0)))
  return False
 def hook(u,pc,size,ud):
  nonlocal heap
  pcs.append(pc)
  if pc==DONE:
   if not (continue_marked_return and bool(mark_pair_ids)):
    u.emu_stop()
   return
  if pc==NONE:
   if not continue_no_candidate_return:
    u.emu_stop()
   return
  if pc==RETURN:
   u.emu_stop()
   return
  if pc==SCORER:
   scorer_indices.append(u.reg_read(UC_ARM64_REG_X1)&0xffffffff)
  elif pc==SCORE_RETURN:
   triangle_score_words.append(u.reg_read(UC_ARM64_REG_S0)&0xffffffff)
  elif pc==0x317430:
   native_compare_words.append([u.reg_read(UC_ARM64_REG_S0)&0xffffffff,u.reg_read(UC_ARM64_REG_S8)&0xffffffff])
  elif pc==CANDIDATE_STORE:
   direct_store_candidates.append(u.reg_read(UC_ARM64_REG_X23)&0xffffffff)
  elif pc==CANDIDATE_STEP:
   loop_counters.append(u.reg_read(UC_ARM64_REG_X29))
  elif pc==MARK:
   address=u.reg_read(UC_ARM64_REG_X9)
   assert address>=PAIRS+0x40 and (address-PAIRS-0x40)%128==0,(name,hex(address))
   record=(address-PAIRS-0x40)//128
   assert 0<=record<len(pairs),(name,record)
   mark_pair_ids.append(record)
  elif pc==TRANSFER_START:
   sp=u.reg_read(UC_ARM64_REG_SP)
   minima_ptr=struct.unpack("<Q",bytes(u.mem_read(sp+0x80,8)))[0]
   degrees_ptr=struct.unpack("<Q",bytes(u.mem_read(sp+0xb8,8)))[0]
   cand_ptr=struct.unpack("<Q",bytes(u.mem_read(sp+0x20,8)))[0]
   cand_end=u.reg_read(UC_ARM64_REG_X29)
   assert cand_end>=cand_ptr and (cand_end-cand_ptr)%4==0 and (cand_end-cand_ptr)//4<=1000,(name,"native source candidate vector",hex(cand_ptr),hex(cand_end))
   candidate_ids[:]=list(struct.unpack("<"+"i"*((cand_end-cand_ptr)//4),bytes(u.mem_read(cand_ptr,cand_end-cand_ptr)))) if cand_end>cand_ptr else []
   snapshot.update({"minima":minima_ptr,"degrees":degrees_ptr,"candidates":cand_ptr,"native_candidate_end":cand_end})
  if pc in (ACOS,SIN):
   w=u.reg_read(UC_ARM64_REG_S0)&0xffffffff
   v=unbits(w)
   if pc==ACOS:
    rv=math.acos(v) if -1.<=v<=1. else float("nan")
   else:
    rv=math.sin(v)
   result=bits(rv)
   u.reg_write(UC_ARM64_REG_S0,result)
   math_calls.append([hex(pc),w,result])
  elif pc==ALLOC:
   n=u.reg_read(UC_ARM64_REG_X0)
   assert 0<n<=500000,(name,"malloc",n)
   dest=(heap+15)&~15
   heap=(dest+n+15)&~15
   assert heap<DATA+0x200000,(name,"out-of-memory",hex(heap))
   u.reg_write(UC_ARM64_REG_X0,dest)
   alloc.append(n)
  elif pc==FREE:
   frees.append(u.reg_read(UC_ARM64_REG_X0))
  elif pc==MEMCPY:
   dest,src,n=(u.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
   assert 0<n<=500000,(name,"memcpy",n)
   u.mem_write(dest,bytes(u.mem_read(src,n)))
   copies.append(n)
  elif pc==MEMSET:
   dest,value,n=(u.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
   assert n<=500000,(name,"memset",n)
   if n:u.mem_write(dest,bytes([value&255])*n)
   memsets.append(n)
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.hook_add(UC_HOOK_MEM_INVALID,bad)
 try:
  vm.emu_start(ENTRY,RETURN+4,timeout=10_000_000,count=200000)
 except Exception:
  print("CHECKPOINT343_DIAGNOSTIC",name,"last",[hex(x) for x in pcs[-45:]],
        "invalid",invalid[-5:],"malloc",alloc[-10:],
        "scores",triangle_score_words,"cand",candidate_ids,
        "marks",mark_pair_ids)
  raise
 assert pcs and pcs[0]==ENTRY,(name,"source entry missing")
 ref_tri,ref_vertices,ref_node_count=graph_reference(pairs)
 assert GRAPH_PREP in pcs and BUILDER in pcs,(name,"source builder missing",pcs[-20:])
 assert SCORER in pcs if ref_tri else SCORER not in pcs,(name,"source scorer path")
 assert scorer_indices==list(range(len(ref_tri))),(name,"original source scorer indices",scorer_indices,ref_tri)
 assert len(triangle_score_words)==len(ref_tri),(name,"source score words",len(triangle_score_words),len(ref_tri))
 expected_candidates=[i for i,w in enumerate(triangle_score_words) if unbits(w)>f32(threshold)]
 assert candidate_ids==expected_candidates,(name,"original candidate IDs",candidate_ids,expected_candidates,"native compare",native_compare_words,"scorer",scorer_indices,"scores",triangle_score_words,"source",ref_tri,"direct store visits",direct_store_candidates)
 expected_terminal=RETURN if ((continue_marked_return and candidate_ids and mark_pair_ids) or (continue_no_candidate_return and not candidate_ids)) else (DONE if candidate_ids else NONE)
 assert pcs[-1]==expected_terminal,(name,"unexpected stop",hex(pcs[-1]),[hex(x) for x in pcs[-30:]])
 headers={}
 for off,key,stride in ((0x18,"nodes",24),(0x30,"pair_triangles",12),(0x48,"vertex_triangles",12)):
  beg,end,cap=struct.unpack("<QQQ",bytes(vm.mem_read(GRAPH+off,24)))
  assert beg<=end<=cap and (end-beg)%stride==0,(name,key,beg,end,cap)
  count=(end-beg)//stride
  payload=bytes(vm.mem_read(beg,end-beg)) if count else b""
  if stride==12:
   tris=[list(struct.unpack_from("<iii",payload,i*12)) for i in range(count)]
   assert tris==(ref_tri if key=="pair_triangles" else ref_vertices),(name,key,tris,ref_tri,ref_vertices)
  else:
   assert count==ref_node_count,(name,"node count",count,ref_node_count)
  headers[key]={"count":count,"capacity_bytes":cap-beg if beg else 0,
                "payload_hex":payload.hex() if stride==12 else ""}
 if candidate_ids:
  assert TRANSFER_START in pcs and pcs.count(CANDIDATE_STEP)==len(candidate_ids)
  assert pcs.count(BACK_EDGE)==len(candidate_ids)-1
 else:
  assert pcs.count(CANDIDATE_STEP)==0
 after=bytes(vm.mem_read(PAIRS,len(before))) if before else b""
 # Original original graph source owns one independent f32 minima and i32 degree
 # array per PAIR record. They must be read from original pointer provenance.
 degrees=[0]*len(pairs);minimum=[-1.]*len(pairs)
 for tri,w in zip(ref_tri,triangle_score_words):
  value=unbits(w)
  for k in tri:
   if minimum[k]<-0.5 or value<minimum[k]:minimum[k]=value
  if value>f32(threshold):
   for k in tri:degrees[k]+=1
 if candidate_ids:
  assert snapshot["minima"] and snapshot["degrees"],(name,snapshot)
  src_min=list(struct.unpack("<"+"I"*len(pairs),bytes(vm.mem_read(snapshot["minima"],4*len(pairs))))) if pairs else []
  src_deg=list(struct.unpack("<"+"i"*len(pairs),bytes(vm.mem_read(snapshot["degrees"],4*len(pairs))))) if pairs else []
  assert src_min==list(map(bits,minimum)),(name,"minima",src_min,list(map(bits,minimum)))
  assert src_deg==degrees,(name,"degree",src_deg,degrees)
 else:
  src_min=[];src_deg=[]
 statuses=[q[0] for q in pairs];pair_score=[f32(q[4]) for q in pairs]
 expected_mark=[]
 for tri_id in candidate_ids:
  filtered=[k for k in ref_tri[tri_id] if minimum[k]>f32(threshold)]
  highest=max([0]+[degrees[k] for k in filtered])
  cohort=[k for k in filtered if degrees[k]==highest]
  if not cohort:continue
  winner=cohort[0]
  for k in cohort[1:]:
   if pair_score[k]<pair_score[winner]:winner=k
  st=statuses[winner]
  if st<=10 and 0x6a1 & (1<<st):
   expected_mark.append(winner)
   statuses[winner]=6
   pair_score[winner]=-1.
 assert mark_pair_ids==expected_mark,(name,"original live mutation",mark_pair_ids,expected_mark)
 returned_mark_count=(vm.reg_read(UC_ARM64_REG_X0)&0xffffffff) if pcs[-1]==RETURN else None
 if returned_mark_count is not None:
  assert returned_mark_count==len(expected_mark),(name,"source original caller return",returned_mark_count,len(expected_mark))
 expect_bytes=bytearray(before)
 for k in expected_mark:
  struct.pack_into("<I",expect_bytes,128*k+0x24,0xbf800000)
  struct.pack_into("<I",expect_bytes,128*k+0x40,6)
  ptr=NESTED+k*0x80
  struct.pack_into("<Q",expect_bytes,128*k+0x58,ptr)
 assert after==bytes(expect_bytes),(name,"original pair record bytes differ",
        [(i,after[i],expect_bytes[i]) for i in range(len(after)) if after[i]!=expect_bytes[i]][:30])
 # Original graph preparation does not modify the input matrices or endpoints.
 return {
  "name":name,
  "synthetic_input_pairs":[{"status_u32":s,"image_a_i32":a,"image_b_i32":b,
                            "matrix_z_degrees":d,"pair_score_f32_bits":bits(v)}
                           for s,a,b,d,v in pairs],
  "threshold_f32_bits":bits(threshold),
  "source_graph_pair_triangles":ref_tri,
  "source_graph_image_triangles":ref_vertices,
  "source_graph_vertex_count":headers["nodes"]["count"],
  "source_scorer_calls":scorer_indices,
  "source_original_triangle_score_f32_bits":triangle_score_words,
  "source_original_candidate_triangle_indices":candidate_ids,
  "source_per_pair_minimum_score_bits":src_min,
  "source_per_pair_signed_degree":src_deg,
  "source_loop_candidate_count":pcs.count(CANDIDATE_STEP),
  "source_back_edges":pcs.count(BACK_EDGE),
  "source_original_marked_pair_indices":mark_pair_ids,
  "source_original_final_pair_statuses":[struct.unpack_from("<I",after,i*128+0x40)[0] for i in range(len(pairs))],
  "source_original_final_pair_score_f32_bits":[struct.unpack_from("<I",after,i*128+0x24)[0] for i in range(len(pairs))],
  "source_graph_vector_lengths":{"nodes":headers["nodes"]["count"],
                                  "pair_triangles":headers["pair_triangles"]["count"],
                                  "image_triangles":headers["vertex_triangles"]["count"]},
  "source_original_instruction_count":len(pcs),
  "source_original_builder_calls":pcs.count(BUILDER),
  "source_original_graph_prep_calls":pcs.count(GRAPH_PREP),
  "source_original_metric_calls":pcs.count(METRIC),
  "source_original_mutation_writer_calls":pcs.count(MARK),
  "source_original_last_pc":hex(pcs[-1]),
  "source_original_cleanup_and_return_executed":pcs[-1]==RETURN,
  "source_original_return_mark_count":returned_mark_count,
  "source_original_continuation_requested":continue_marked_return,
  "source_original_no_candidate_return_requested":continue_no_candidate_return,
  "source_imported_libm_calls":len(math_calls),
  "source_imported_allocator_sizes":alloc,
  "source_imported_memcpy_sizes":copies,
  "source_imported_memset_sizes":memsets,
  "source_imported_free_count":len(frees),
  "source_graph_pair_triplet_payload_hex":headers["pair_triangles"]["payload_hex"],
  "source_graph_image_triplet_payload_hex":headers["vertex_triangles"]["payload_hex"],
 }

def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint343-original-joined.json"))
 p.add_argument("--continue-marked-return",action="store_true")
 p.add_argument("--continue-no-candidate-return",action="store_true")
 a=p.parse_args()
 raw=a.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA, "Unexpected Google Camera ARM64 ELF"
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 pins={
  0x3172a4:("sub","sp, sp, #0x130"),
  0x3172e0:("bl","#0x317b28"),
  0x317b48:("bl","#0x318354"),
  0x3173c8:("ldp","x27, x8, [x19, #0x30]"),
  0x317428:("bl","#0x318084"),
  0x317574:("ldr","x28, [sp, #0x20]"),
  0x3175b0:("ldrsw","x20, [x28, x29, lsl #2]"),
  0x3177c4:("subs","x8, x22, x24"),
  0x3179d8:("str","w8, [x9]"),
  0x317a24:("b.eq","#0x317a44"),
  0x317a2c:("b","#0x3175b0"),
  0x317a44:("ldr","x8, [sp, #0xb8]"),
 }
 for pc,want in pins.items():
  rows=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(rows)==1 and (rows[0].mnemonic,rows[0].op_str)==want,(hex(pc),want,rows)
 result=[main_case(raw,c,a.continue_marked_return,a.continue_no_candidate_return) for c in CASES]
 out={"checkpoint":343,"original_elf_sha256":SHA,"source_opcode_pins":len(pins),
      "source_original_entry_builder_scorer_and_multi_candidate_loop_joined":True,
      "source_original_pair_records_and_matrices_synthetic":True,
      "source_original_imported_libc_libm_test_stubs":True,
      "source_original_cleanup_and_return_executed_for_all_cases":all(c["source_original_cleanup_and_return_executed"] for c in result),
      "source_original_marked_case_cleanup_and_return_executed":a.continue_marked_return and all(not c["source_original_marked_pair_indices"] or c["source_original_cleanup_and_return_executed"] for c in result),
      "source_original_zero_candidate_cleanup_and_return_executed":a.continue_no_candidate_return and all(c["source_original_candidate_triangle_indices"] or c["source_original_cleanup_and_return_executed"] for c in result),
      "source_original_nonempty_zero_mark_reporting_and_return_executed":False,
      "source_original_camera_device_parity":False,"cases":result}
 a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
 for v in result:
  print("CHECKPOINT343_JOINED_CASE_PASS",v["name"],v["source_graph_vector_lengths"],
        v["source_original_candidate_triangle_indices"],
        v["source_original_marked_pair_indices"],v["source_original_last_pc"])
 print("CHECKPOINT343_JOINED_ORIGINAL_PASS",len(result),len(pins))
 if a.continue_marked_return:
  complete=sum(bool(c["source_original_marked_pair_indices"]) and c["source_original_cleanup_and_return_executed"] for c in result)
  assert complete==sum(bool(c["source_original_marked_pair_indices"]) for c in result)
  print("CHECKPOINT343_MARKED_RETURN_PASS",complete,len(result))
 if a.continue_no_candidate_return:
  complete=sum(not c["source_original_candidate_triangle_indices"] and c["source_original_cleanup_and_return_executed"] for c in result)
  assert complete==sum(not c["source_original_candidate_triangle_indices"] for c in result)
  print("CHECKPOINT343_NO_CANDIDATE_RETURN_PASS",complete,len(result))
 if a.continue_marked_return and a.continue_no_candidate_return:
  assert all(c["source_original_cleanup_and_return_executed"] for c in result)
  print("CHECKPOINT343_ALL_CASE_RETURN_PASS",len(result),len(result))
if __name__=="__main__":main()
