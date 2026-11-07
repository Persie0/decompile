#!/usr/bin/env python3
"""Checkpoint342: unmodified original ARM64 *complete candidate-iteration loop*.

Entry 0x317574 (after the checkpoint336 original numeric candidate scoring).
Execute every synthetic candidate triangle and original:
  0x3175b0 triangle->pair transfer,
  0x3177c4 degree cohort,
  0x317920 winner,
  0x317994 status writer,
  0x317a18..0x317a2c next-triangle back-edge,
stopping at 0x317a44 just BEFORE cleanup/return/reporting.

The input graph vectors/score minima/degree counts are SYNTHETIC.
The enclosing 0x3172a4 graph entry, original 0x317b28 preparation,
original 0x318084/0xf4b7c numerical score, imported bionic libc,
the complete source return path and real camera are NOT executed.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID
from unicorn.arm64_const import (
    UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
    UC_ARM64_REG_X24, UC_ARM64_REG_X27, UC_ARM64_REG_X28,
    UC_ARM64_REG_X29, UC_ARM64_REG_S8,
)

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x317574
LOOP_HEAD=0x3175b0
COHORT=0x3177c4
WINNER=0x317920
STATUS_WRITER=0x3179d8
NEXT_CANDIDATE=0x317a18
BACK_EDGE=0x317a2c
FINISHED=0x317a44
EMPTY=0x317a34
ALLOC=0x3f19f4
FREE=0x3f1a98
MEMCPY=0x3fbb60
RET=bytes.fromhex("c0035fd6")
DATA=0x20000000
GRAPH=DATA+0x10000
PAIRS=DATA+0x20000
TRIPLES=DATA+0x30000
CANDIDATES=DATA+0x40000
MINIMA=DATA+0x50000
DEGREES=DATA+0x60000
STACK=DATA+0x98000
HEAP=DATA+0xc0000
NESTED=DATA+0x190000

# name, pair-record (score f32, status u32, signed degree i32), source
# pair-index triangles, ordered source candidate TRIANGLE indices,
# precomputed per-pair minimum-score f32, original angular threshold.
CASES=[
 ("one_single",[(4.,5,2),(9.,5,1),(7.,5,0)],[(0,1,2)],[0],[20.,20.,20.],10.),
 ("one_middle_wins",[(4.,5,2),(9.,5,6),(7.,5,1)],[(0,1,2)],[0],[20.,20.,20.],10.),
 ("one_score_tie",[(4.,5,7),(4.,7,7),(3.,5,0)],[(1,0,2)],[0],[20.,20.,20.],10.),
 ("one_no_pair",[(4.,5,2),(9.,5,1),(7.,5,0)],[(0,1,2)],[0],[3.,6.,10.],10.),
 ("one_filtered_second",[(4.,5,2),(9.,5,7),(7.,5,0)],[(0,1,2)],[0],[20.,9.,20.],10.),
 ("one_high_bit_winner",[(4.,0x80000005,7),(9.,5,2),(7.,5,1)],[(0,1,2)],[0],[20.,20.,20.],10.),
 ("two_disjoint",[(4.,5,8),(9.,5,2),(7.,5,1),(2.,5,9),(1.,5,3),(5.,5,0)],[(0,1,2),(3,4,5)],[0,1],[20.]*6,10.),
 ("two_reversed",[(4.,5,8),(9.,5,2),(7.,5,1),(2.,5,9),(1.,5,3),(5.,5,0)],[(0,1,2),(3,4,5)],[1,0],[20.]*6,10.),
 ("two_first_empty",[(4.,5,2),(9.,5,1),(7.,5,0),(3.,5,9)],[(0,1,2),(1,2,3)],[0,1],[3.,6.,10.,30.],10.),
 ("two_second_empty",[(4.,5,2),(9.,5,1),(7.,5,0),(3.,5,9)],[(1,2,3),(0,1,2)],[0,1],[3.,6.,10.,30.],10.),
 ("two_overlap_status",[(4.,5,7),(9.,5,1),(7.,5,0)],[(0,1,2),(0,1,2)],[0,1],[20.,20.,20.],10.),
 ("two_overlap_duplicate_triangle_index",[(4.,5,7),(9.,5,1),(7.,5,0)],[(0,1,2)],[0,0],[20.,20.,20.],10.),
 ("two_overlap_first_low_score_then_second",[(2.,5,5),(6.,5,6),(4.,5,6),(1.,7,8)],[(1,2,0),(2,3,1)],[0,1],[20.,20.,20.,20.],10.),
 ("two_skip_noneligible",[(1.,1,9),(5.,5,5),(4.,5,0)],[(0,1,2),(0,1,2)],[0,1],[20.]*3,10.),
 ("three_chain",[(1.,5,5),(2.,5,1),(3.,7,8),(4.,9,5),(5.,10,4)],[(0,1,2),(1,2,3),(0,3,4)],[0,1,2],[20.]*5,10.),
 ("three_scrambled",[(1.,5,5),(2.,5,1),(3.,7,8),(4.,9,5),(5.,10,4)],[(0,1,2),(1,2,3),(0,3,4)],[2,0,1],[20.]*5,10.),
 ("three_filtered",[(1.,5,5),(2.,5,1),(3.,7,8),(4.,9,5),(5.,10,4)],[(0,1,2),(1,2,3),(0,3,4)],[0,1,2],[20.,1.,20.,20.,9.],10.),
 ("four_growth",[(float(i+1),5,1+(i%5)) for i in range(8)],[(0,1,2),(2,3,4),(4,5,6),(5,6,7)],[0,1,2,3],[20.]*8,10.),
 ("negative_degree_no_cohort",[(4.,5,-3),(9.,5,-2),(7.,5,-1)],[(0,1,2)],[0],[20.,20.,20.],10.),
 ("near_threshold",[(4.,5,9),(9.,5,1),(7.,5,0)],[(0,1,2)],[0],[10.000000953674316,10.,9.999999046325684],10.),
 ("zero_degree",[(4.,5,0),(3.,5,0),(7.,5,-1)],[(0,1,2)],[0],[20.,20.,20.],10.),
 ("duplicate_pair_ids",[(4.,5,3),(3.,5,5),(7.,5,0)],[(1,1,0)],[0],[20.,20.,20.],10.),
]

def f32(v):
 return struct.unpack("<f",struct.pack("<f",v))[0]
def bits(v):
 return struct.unpack("<I",struct.pack("<f",v))[0]

def reference(pairs,triplets,indices,minima,threshold):
 # Independent bounded reference, preserving the LIVE status/score changes
 # between candidate triangles.
 before=[(f32(score),int(status),int(degree)) for score,status,degree in pairs]
 score=[x[0] for x in before]
 status=[x[1] for x in before]
 groups=[]
 marks=0
 for tri_idx in indices:
  selected=[k for k in triplets[tri_idx] if f32(minima[k])>f32(threshold)]
  max_degree=max([0]+[before[k][2] for k in selected])
  cohort=[k for k in selected if before[k][2]==max_degree]
  winner=None
  did_mark=False
  if cohort:
   winner=cohort[0]
   for k in cohort[1:]:
    if score[k]<score[winner]: winner=k
   old=status[winner]
   if old<=10 and (0x6a1 & (1 << old))!=0:
    status[winner]=6
    score[winner]=-1.
    marks+=1
    did_mark=True
  groups.append({"triangle_index":tri_idx,"selected_pair_indices":selected,
                 "max_degree_cohort_indices":cohort,
                 "winner":winner,"status_marked":did_mark})
 return {"status":status,"score_bits":[bits(v) for v in score],
         "mark_count":marks,"groups":groups}

def execute(raw,case):
 name,pairs,triplets,indices,minima,threshold=case
 assert len(pairs)>0 and all(0<=k<len(pairs) for tri in triplets for k in tri)
 assert all(0<=t<len(triplets) for t in indices)
 assert len(minima)==len(pairs) and all(s==s for s in minima)
 assert len(indices)<=20 and len(pairs)<=32
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0x317000,0x3000)
 vm.mem_write(0x317000,raw[0x317000:0x31a000])
 vm.mem_map(0x3f1000,0x2000)
 vm.mem_map(0x3fb000,0x2000)
 for pc in (ALLOC,FREE,MEMCPY):vm.mem_write(pc,RET)
 vm.mem_map(DATA,0x200000)
 input_blob=bytearray(len(pairs)*128)
 for i,(score,status,degree) in enumerate(pairs):
  b=i*128
  for j in range(128):input_blob[b+j]=(i*31+j*13+23)&255
  struct.pack_into("<f",input_blob,b+0x24,f32(score))
  struct.pack_into("<Iii",input_blob,b+0x40,int(status),i,i+1)
  addr=NESTED+i*0x80
  struct.pack_into("<QQQ",input_blob,b+0x50,addr,addr+8,addr+40)
  struct.pack_into("<QQQ",input_blob,b+0x68,addr+48,addr+56,addr+72)
 vm.mem_write(PAIRS,bytes(input_blob))
 vm.mem_write(GRAPH,struct.pack("<QQQ",PAIRS,PAIRS+len(input_blob),PAIRS+len(input_blob)))
 vm.mem_write(GRAPH+0x30,struct.pack("<QQQ",TRIPLES,TRIPLES+len(triplets)*12,TRIPLES+len(triplets)*12))
 vm.mem_write(TRIPLES,b"".join(struct.pack("<iii",*t) for t in triplets))
 if indices:
  vm.mem_write(CANDIDATES,struct.pack("<"+"i"*len(indices),*indices))
 vm.mem_write(MINIMA,struct.pack("<"+"f"*len(minima),*minima))
 vm.mem_write(DEGREES,struct.pack("<"+"i"*len(pairs),*(p[2] for p in pairs)))
 vm.mem_write(STACK+0x20,struct.pack("<Q",CANDIDATES))
 vm.mem_write(STACK+0x80,struct.pack("<Q",MINIMA))
 vm.mem_write(STACK+0x68,struct.pack("<Q",DEGREES))
 vm.mem_write(STACK+0x28,struct.pack("<Q",GRAPH))
 vm.mem_write(STACK+0xb8,struct.pack("<Q",DEGREES))
 vm.mem_write(STACK+0x10,struct.pack("<Q",CANDIDATES+4*len(indices)))
 vm.reg_write(UC_ARM64_REG_SP,STACK)
 vm.reg_write(UC_ARM64_REG_X24,CANDIDATES+4*len(indices))
 vm.reg_write(UC_ARM64_REG_X27,TRIPLES)
 vm.reg_write(UC_ARM64_REG_X28,CANDIDATES)
 vm.reg_write(UC_ARM64_REG_X29,CANDIDATES+4*len(indices))
 vm.reg_write(UC_ARM64_REG_S8,bits(threshold))
 stats={"heap":HEAP,"alloc":[],"free":[],"memcpy":[]}
 pcs=[]; invalid=[]; iterations=[]; group_scores=[]; mark_pc_count=0
 def bad(u,access,addr,size,value,unused):
  invalid.append([access,hex(addr),size,hex(pcs[-1] if pcs else 0)])
  return False
 def hook(u,pc,size,unused):
  nonlocal mark_pc_count
  pcs.append(pc)
  if pc in (FINISHED,EMPTY):
   u.emu_stop()
   return
  if pc==LOOP_HEAD:
   offset=u.reg_read(UC_ARM64_REG_X29)
   iterations.append(offset)
  elif pc==COHORT:
   group_scores.append(pc)
  elif pc==STATUS_WRITER:
   mark_pc_count+=1
  if pc==ALLOC:
   n=u.reg_read(UC_ARM64_REG_X0)
   assert 0<n<=8192,(name,n)
   dst=(stats["heap"]+15)&~15
   stats["heap"]=(dst+n+15)&~15
   assert stats["heap"]<DATA+0x180000,(name,stats["heap"])
   u.reg_write(UC_ARM64_REG_X0,dst)
   stats["alloc"].append(n)
  elif pc==MEMCPY:
   dst,src,n=(u.reg_read(k) for k in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
   assert 0<n<=8192,(name,n)
   u.mem_write(dst,bytes(u.mem_read(src,n)))
   stats["memcpy"].append(n)
  elif pc==FREE:
   stats["free"].append(u.reg_read(UC_ARM64_REG_X0))
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.hook_add(UC_HOOK_MEM_INVALID,bad)
 try:
  vm.emu_start(ENTRY,0x317b28,timeout=3_000_000,count=20000)
 except Exception:
  print("CHECKPOINT342_DIAGNOSTIC",name,"pcs",[hex(x) for x in pcs[-35:]],"invalid",invalid[-5:],"iterations",len(iterations),"alloc",stats["alloc"])
  raise
 assert pcs and pcs[0]==ENTRY
 if not indices:
  assert pcs[-1]==EMPTY,(name,hex(pcs[-1]))
  # The empty candidate path exits before the downstream loop.
  return {"name":name,"source_original_multi_candidate_dynamic_executed":True,
          "original_input_candidate_triangle_indices":indices,"source_stop_pc":hex(pcs[-1]),
          "original_mark_count":0,"original_winner_count":0,
          "original_final_statuses":[p[1] for p in pairs],
          "original_final_score_bits":[bits(p[0]) for p in pairs],
          "source_loop_candidate_indices":[],"source_malloc_bytes":stats["alloc"],
          "source_memcpy_bytes":stats["memcpy"],"source_instruction_count":len(pcs)}
 assert pcs[-1]==FINISHED,(name,"stop",hex(pcs[-1]),[hex(x) for x in pcs[-30:]])
 assert len(iterations)==len(indices),(name,"iterations",len(iterations),len(indices))
 assert mark_pc_count<=len(indices),(name,mark_pc_count)
 after=bytes(vm.mem_read(PAIRS,len(input_blob)))
 expect=reference(pairs,triplets,indices,minima,threshold)
 wanted=bytearray(input_blob)
 for i,(score,st,_) in enumerate(pairs):
  base=128*i
  if expect["status"][i]!=st:
   struct.pack_into("<I",wanted,base+0x24,0xbf800000)
   struct.pack_into("<I",wanted,base+0x40,6)
   struct.pack_into("<Q",wanted,base+0x58,NESTED+i*0x80)
 assert after==bytes(wanted),(name,"record diff",[(i,after[i],wanted[i]) for i in range(len(after)) if after[i]!=wanted[i]][:40],expect)
 assert bytes(vm.mem_read(TRIPLES,12*len(triplets)))==b"".join(struct.pack("<iii",*t) for t in triplets),(name,"triples modified")
 assert bytes(vm.mem_read(DEGREES,4*len(pairs)))==struct.pack("<"+"i"*len(pairs),*(p[2] for p in pairs)),(name,"degree input modified")
 assert bytes(vm.mem_read(MINIMA,4*len(pairs)))==struct.pack("<"+"f"*len(minima),*minima),(name,"minima modified")
 count=struct.unpack("<I",bytes(vm.mem_read(STACK+0xc,4)))[0]
 assert count==expect["mark_count"]==mark_pc_count,(name,count,mark_pc_count,expect)
 # Sanity: the loop returns to the exact original back-edge for 2+ candidates.
 if len(indices)>=2:
  assert pcs.count(BACK_EDGE)==len(indices)-1,(name,pcs.count(BACK_EDGE),len(indices)-1)
 assert pcs.count(COHORT)==sum(bool(group["selected_pair_indices"]) for group in expect["groups"]),(name,"cohort",pcs.count(COHORT),expect["groups"])
 statuses=[struct.unpack_from("<I",after,i*128+0x40)[0] for i in range(len(pairs))]
 scores=[struct.unpack_from("<I",after,i*128+0x24)[0] for i in range(len(pairs))]
 assert statuses==expect["status"] and scores==expect["score_bits"],(name,statuses,scores,expect)
 return {
  "name":name,
  "synthetic_original_pair_records":[{"score_bits":bits(score),"status_u32":status,"degree_i32":degree} for score,status,degree in pairs],
  "synthetic_triangle_pair_indices":[list(t) for t in triplets],
  "synthetic_candidate_triangle_indices":indices,
  "synthetic_pair_minimum_f32_bits":[bits(s) for s in minima],
  "threshold_f32_bits":bits(threshold),
  "original_final_statuses":statuses,
  "original_final_score_bits":scores,
  "original_winner_count":sum(v["winner"] is not None for v in expect["groups"]),
  "original_mark_count":count,
  "original_group_reference":expect["groups"],
  "source_stop_pc":hex(pcs[-1]),
  "source_loop_candidate_indices":indices,
  "source_native_cohort_calls":pcs.count(COHORT),
  "source_native_status_writer_calls":mark_pc_count,
  "source_original_pc_counts":{"candidate_loop":pcs.count(LOOP_HEAD),"back_edge":pcs.count(BACK_EDGE),
                                 "cohort":pcs.count(COHORT),"winner":pcs.count(WINNER)},
  "source_malloc_bytes":stats["alloc"],
  "source_memcpy_bytes":stats["memcpy"],
  "source_free_call_count":len(stats["free"]),
  "source_instruction_count":len(pcs),
 }

def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint342-original-multicandidate.json"))
 args=p.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 pins={
  0x317574:("ldr","x28, [sp, #0x20]"),
  0x3175b0:("ldrsw","x20, [x28, x29, lsl #2]"),
  0x3177c4:("subs","x8, x22, x24"),
  0x3177d4:("str","x9, [sp, #0xb8]"),
  0x317828:("b.eq","#0x317920"),
  0x317920:("cmp","x26, x25"),
  0x3179d8:("str","w8, [x9]"),
  0x317a18:("ldr","x8, [sp, #0x18]"),
  0x317a1c:("add","x29, x29, #1"),
  0x317a20:("cmp","x29, x8"),
  0x317a24:("b.eq","#0x317a44"),
  0x317a28:("ldr","x27, [x19, #0x30]"),
  0x317a2c:("b","#0x3175b0"),
  0x317a44:("ldr","x8, [sp, #0xb8]"),
 }
 for pc,ex in pins.items():
  d=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(d)==1 and (d[0].mnemonic,d[0].op_str)==ex,(hex(pc),d,ex)
 rows=[execute(raw,c) for c in CASES]
 data={"checkpoint":342,"original_elf_sha256":SHA,"opcode_pins":len(pins),
       "original_complete_candidate_iteration_source_executed":True,
       "original_candidate_records_and_minima_synthetic":True,
       "original_0x3172a4_entry_executed":False,
       "original_triangle_builder_and_numeric_source_executed":False,
       "original_full_cleanup_and_return_executed":False,
       "original_camera_and_pixel_parity_established":False,
       "cases":rows}
 args.output.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
 for row in rows:
  print("CHECKPOINT342_CASE_PASS",row["name"],row["original_mark_count"],row["original_final_statuses"],row["source_stop_pc"])
 print("CHECKPOINT342_ORIGINAL_MULTI_CANDIDATE_PASS",len(rows),len(pins))
if __name__=="__main__":
 main()
