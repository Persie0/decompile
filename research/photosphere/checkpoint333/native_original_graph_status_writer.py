#!/usr/bin/env python3
"""Checkpoint333: execute original ARM64 128-byte alignment graph status mutation.

Execute unmodified ELF 0x317994..0x3179dc against a synthetic single
128-byte input pair record. The original code tests the old full-u32
status, conditionally writes status 6 at +0x40, writes float32 -1.0 at
+0x24, sets nested-28 begin/end equal (+0x58 := +0x50), and increments
the local marked-pair counter. Stops at 0x3179e0 before allocator free.

This is an inner ORIGINAL executed fragment. The parent graph grouping,
actual input-vector provenance, original Ceres solve and Android device
have NOT been executed.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X8,UC_ARM64_REG_X10,UC_ARM64_REG_SP
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x317994
STOP=0x3179e0
RECORD=0x241000
STACK=0x250800
NESTED=0x244000
BEFORE_MARKS=3
MASK=0x6a1
MUTATED_STATUSES=frozenset(i for i in range(11) if (MASK>>i)&1)
STATUSES=[0,1,2,3,4,5,6,7,8,9,10,11,12,31,32,33,0x80000000,0x80000005,0xffffffff]

def case(binary,status):
 u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 u.mem_map(0x317000,0x1000)
 u.mem_write(0x317000,binary[0x317000:0x318000])
 u.mem_map(0x240000,0x10000)
 u.mem_map(0x250000,0x2000)
 original=bytearray(((j*17+23)&255) for j in range(128))
 struct.pack_into("<f",original,0x24,7.25)
 struct.pack_into("<Iii",original,0x40,status,1,2)
 struct.pack_into("<QQQ",original,0x50,NESTED,NESTED+28,NESTED+56)
 struct.pack_into("<QQQ",original,0x68,NESTED+0x100,NESTED+0x100+36,NESTED+0x100+72)
 u.mem_write(RECORD,bytes(original))
 u.mem_write(STACK+0xc,struct.pack("<I",BEFORE_MARKS))
 u.reg_write(UC_ARM64_REG_X8,RECORD)
 u.reg_write(UC_ARM64_REG_X10,0) # graph record index, original 128-byte stride
 u.reg_write(UC_ARM64_REG_SP,STACK)
 pcs=[]
 def hook(vm,pc,size,unused):
  pcs.append(pc)
  if pc==STOP:
   vm.emu_stop()
 u.hook_add(UC_HOOK_CODE,hook)
 u.emu_start(ENTRY,STOP+4,timeout=1_000_000,count=80)
 assert pcs and pcs[0]==ENTRY and pcs[-1]==STOP,(status,pcs[-8:])
 after=bytes(u.mem_read(RECORD,128))
 native_status=struct.unpack_from("<I",after,0x40)[0]
 score_word=struct.unpack_from("<I",after,0x24)[0]
 nested_begin,nested_end,nested_cap=struct.unpack_from("<QQQ",after,0x50)
 marks=struct.unpack("<I",bytes(u.mem_read(STACK+0xc,4)))[0]
 expected=status in MUTATED_STATUSES
 assert native_status==(6 if expected else status),(hex(status),hex(native_status),expected)
 assert score_word==(0xbf800000 if expected else struct.unpack_from("<I",original,0x24)[0]),(status,hex(score_word))
 assert nested_begin==NESTED,(hex(status),hex(nested_begin))
 assert nested_end==(NESTED if expected else NESTED+28),(hex(status),hex(nested_end))
 assert nested_cap==NESTED+56,(status,hex(nested_cap))
 assert marks==BEFORE_MARKS+int(expected),(status,marks)
 # Explicitly pin *all* unchanged bytes, including endpoints, nested-36
 # vector and payload prefix. Only 4+8+4 byte fields may change.
 expected_buf=bytearray(original)
 if expected:
  struct.pack_into("<I",expected_buf,0x24,0xbf800000)
  struct.pack_into("<I",expected_buf,0x40,6)
  struct.pack_into("<Q",expected_buf,0x58,NESTED)
 assert after==bytes(expected_buf),(status,[(i,after[i],original[i]) for i in range(128) if after[i]!=expected_buf[i]])
 return {
  "source_old_status_u32":status,
  "source_new_status_u32":native_status,
  "native_graph_pair_marked":expected,
  "native_score_f32_bits":score_word,
  "native_nested28_begin":hex(nested_begin),
  "native_nested28_end":hex(nested_end),
  "native_nested28_capacity":hex(nested_cap),
  "native_mark_counter":marks,
  "original_stop_pc":hex(pcs[-1]),
  "original_executed_instruction_count":len(pcs),
 }

def main():
 p=argparse.ArgumentParser();p.add_argument("elf",type=Path);p.add_argument("--output",type=Path,default=Path("checkpoint333-original-graph-status.json"));a=p.parse_args()
 raw=a.elf.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 pins={
 0x317994:("add","x8, x8, x10, lsl #7"),
 0x317998:("mov","w11, #1"),
 0x3179a0:("ldr","w10, [x9, #0x40]!"),
 0x3179a4:("lsl","w11, w11, w10"),
 0x3179a8:("cmp","w10, #0xa"),
 0x3179ac:("mov","w10, #0x6a1"),
 0x3179b0:("and","w10, w11, w10"),
 0x3179b4:("ccmp","w10, #0, #4, ls"),
 0x3179b8:("b.eq","#0x3179e0"),
 0x3179bc:("mov","w11, #-0x40800000"),
 0x3179c4:("str","w11, [x8, #0x24]"),
 0x3179cc:("str","x10, [x8, #0x58]"),
 0x3179d0:("mov","w8, #6"),
 0x3179d8:("str","w8, [x9]"),
 0x3179dc:("str","w11, [sp, #0xc]"),
 }
 for pc,expected in pins.items():
  got=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected,(hex(pc),expected,got)
 cases=[case(raw,status) for status in STATUSES]
 report={"checkpoint":333,"original_elf_sha256":SHA,"original_inner_graph_record_writer_source_executed":True,
 "original_complete_graph_helper_executed":False,"original_input_vector_provenance_verified":False,
 "original_ceres_solve_executed":False,"original_device_executed":False,"opcode_pins":len(pins),
 "initial_native_mark_counter":BEFORE_MARKS,"eligible_old_statuses":sorted(MUTATED_STATUSES),
 "cases":cases}
 a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 for row in cases:
  print("CHECKPOINT333_SOURCE_STATUS",hex(row["source_old_status_u32"]),hex(row["source_new_status_u32"]),row["native_graph_pair_marked"],row["original_executed_instruction_count"])
 print("CHECKPOINT333_ORIGINAL_GRAPH_STATUS_PASS",len(cases),len(pins))

if __name__=="__main__":
 main()
