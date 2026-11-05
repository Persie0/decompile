#!/usr/bin/env python3
"""Checkpoint319: original ARM64 unaccumulate loop with returning log-call stubs.

Original GCam 8.8 source instructions 0x314298..0x31433c execute on
controlled bin pairs and counter grid. Four diagnostic function
*entries* are replaced with RET-only test shims. This establishes the
original conditional continuation edge IF the logger returns, NOT
whether the real logging call chain returns on Android.
"""
import argparse,hashlib,json,struct
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY,CLEANUP,DIAG,RESUME=0x314298,0x314340,0x3142f0,0x3142dc
SHIMS=(0x3b69a4,0x3b6e30,0x3148b8,0x3b6b58)
PINS={
 0x3142d4:("b.lt","#0x3142f0"),
 0x3142f0:("adrp","x1, #0x55000"),
 0x314300:("mov","w3, #1"),
 0x314304:("bl","#0x3b69a4"),
 0x31431c:("bl","#0x3b6e30"),
 0x314328:("bl","#0x3148b8"),
 0x314330:("bl","#0x3b6b58"),
 0x314334:("ldp","x0, x8, [sp, #0x1a0]"),
 0x314338:("b","#0x3142dc"),
 0x3142dc:("sub","x9, x8, x0"),
 0x3142e8:("b.lo","#0x3142a8"),
 0x3142ec:("b","#0x314340"),
}
CASES=[
 ("empty",[],[],[]),
 ("first_zero_then_valid",[0,1],[1,2],[[0,1,0],[1,2,5]]),
 ("first_negative_then_valid",[0,1],[1,2],[[0,1,-2],[1,2,1]]),
 ("two_failed_pairs",[0,1],[1,2],[[0,1,0],[1,2,0]]),
 ("valid_fail_valid",[0,1,2],[1,2,3],[[0,1,2],[1,2,0],[2,3,4]]),
 ("duplicate_after_one",[0,0,0],[1,1,1],[[0,1,1]]),
 ("all_valid",[0,1],[1,2],[[0,1,1],[1,2,2]]),
 ("all_failed_three",[0,1,2],[0,1,2],[[0,0,0],[1,1,-1],[2,2,0]]),
 ("min_int_then_valid",[0,1],[0,1],[[0,0,-2147483648],[1,1,3]]),
]
def signed(value):
 v=value&0xffffffff
 return v if v<0x80000000 else v-0x100000000
def run_case(blob,case):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
 from unicorn.arm64_const import UC_ARM64_REG_SP,UC_ARM64_REG_X22,UC_ARM64_REG_W11,UC_ARM64_REG_X30
 name,bins,mapped,cells=case
 assert len(bins)==len(mapped)<=8
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0x314000,0x2000)
 vm.mem_write(0x314000,blob[0x314000:0x316000])
 vm.mem_map(0x3b6000,0x2000)
 vm.mem_write(0x3b6000,blob[0x3b6000:0x3b8000])
 # Only subroutine entries are overwritten, not one byte of caller
 # original machine code or its 0x3142f0..0x314338 diagnostic body.
 ret=b"\xc0\x03\x5f\xd6"
 for pc in SHIMS:vm.mem_write(pc,ret)
 vm.mem_map(0x210000,0x5000);vm.mem_map(0x240000,0x9000);vm.mem_map(0x250000,0x2000)
 sp=0x250800;vm.reg_write(UC_ARM64_REG_SP,sp)
 bp=0x210100 if bins else 0;mp=0x211100 if bins else 0
 if bins:
  vm.mem_write(bp,struct.pack("<"+"i"*len(bins),*bins))
  vm.mem_write(mp,struct.pack("<"+"i"*len(mapped),*mapped))
 for offset,ptr in ((0x1a0,bp),(0x188,mp)):
  vm.mem_write(sp+offset,struct.pack("<QQQ",ptr,ptr+len(bins)*4 if ptr else 0,ptr+max(len(bins),1)*4 if ptr else 0))
 descriptor=0x240100;data=0x241000;stride=32
 buf=bytearray(4*stride)
 for row,col,val in cells:
  assert 0<=row<4 and 0<=col<5
  struct.pack_into("<i",buf,row*stride+4*col,val)
 vm.mem_write(data,bytes(buf))
 desc=bytearray(0x20)
 struct.pack_into("<Q",desc,0,data);struct.pack_into("<i",desc,0x14,stride)
 vm.mem_write(descriptor,bytes(desc))
 vm.mem_write(sp+0x148,struct.pack("<Q",descriptor))
 vm.mem_map(0x230000,0x1000)
 vm.reg_write(UC_ARM64_REG_X30,0x230100)
 pcs=[];diagnostics=[];resumed=[];shim_calls=[];written=[];attempts=[]
 def hook(uc,pc,size,_):
  pcs.append(pc)
  if pc==0x3142d0:
   attempts.append({"at_pair":uc.reg_read(UC_ARM64_REG_X22),
                    "old_value":signed(uc.reg_read(UC_ARM64_REG_W11))})
  elif pc==0x3142d8:
   written.append(uc.reg_read(UC_ARM64_REG_X22))
  elif pc==DIAG:
   diagnostics.append(uc.reg_read(UC_ARM64_REG_X22))
  elif pc==RESUME:
   resumed.append(uc.reg_read(UC_ARM64_REG_X22))
  elif pc in SHIMS:
   shim_calls.append({"pc":hex(pc),"return_to":hex(uc.reg_read(UC_ARM64_REG_X30))})
  elif pc==CLEANUP:uc.emu_stop()
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.emu_start(ENTRY,0x314400,timeout=1000000,count=1000)
 assert pcs and pcs[-1]==CLEANUP,(name,pcs[-25:])
 before=[[struct.unpack_from("<i",buf,r*stride+c*4)[0] for c in range(5)] for r in range(4)]
 afterbuf=bytes(vm.mem_read(data,len(buf)))
 after=[[struct.unpack_from("<i",afterbuf,r*stride+c*4)[0] for c in range(5)] for r in range(4)]
 expected=[r[:] for r in before];expected_fails=[];expected_writes=[]
 for index,(row,col) in enumerate(zip(bins,mapped)):
  if expected[row][col]<=0:expected_fails.append(index)
  else:
   expected[row][col]-=1;expected_writes.append(index)
 assert after==expected,(name,before,after,expected)
 assert diagnostics==expected_fails,(name,diagnostics,expected_fails)
 assert written==expected_writes,(name,written,expected_writes)
 assert len(attempts)==len(bins),(name,attempts)
 assert [x["pc"] for x in shim_calls]==[hex(pc) for _ in diagnostics for pc in SHIMS],(name,shim_calls)
 assert all(x["return_to"] in ("0x314308","0x314320","0x31432c","0x314334") for x in shim_calls)
 assert len(resumed)==len(bins),(name,resumed,bins)
 for index,record in enumerate(attempts):
  assert record["at_pair"]==index,(name,record)
 return {"name":name,"bins":bins,"mapped_indices":mapped,"initial_table":before,"final_table":after,
         "original_diag_indices":diagnostics,"original_committed_indices":written,
         "original_counter_attempts":attempts,"original_resumed_pair_indices":resumed,
         "original_source_log_shim_calls":shim_calls,
         "original_exit_pc":hex(pcs[-1]),
         "original_trace_pcs":[hex(x) for x in pcs],
         "original_wrapper_and_counter_instructions_executed":True}
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument("elf",type=Path)
 parser.add_argument("--output",type=Path,default=Path("checkpoint319-original-returning-diagnostic.json"))
 args=parser.parse_args()
 blob=args.elf.read_bytes();assert hashlib.sha256(blob).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,want in PINS.items():
  d=list(decoder.disasm(blob[pc:pc+4],pc))
  assert len(d)==1 and (d[0].mnemonic,d[0].op_str)==want,(hex(pc),d,want)
 rows=[run_case(blob,c) for c in CASES]
 report={"checkpoint":319,"original_elf_sha256":SHA,
         "original_counter_entry_pc":hex(ENTRY),"original_diagnostic_pc":hex(DIAG),
         "original_diag_resume_pc":hex(RESUME),"original_cleanup_pc":hex(CLEANUP),
         "original_diag_stubbed_callees":[hex(x) for x in SHIMS],
         "original_exact_opcode_pins":len(PINS),
         "original_fixture_count":len(rows),
         "original_diagnostic_count":sum(len(x["original_diag_indices"]) for x in rows),
         "original_decrement_count":sum(len(x["original_committed_indices"]) for x in rows),
         "original_outer_ARM64_diagnostic_and_counter_instructions_executed":True,
         "original_logger_calls_stubbed_with_ret":True,
         "original_real_logger_return_proven":False,
         "original_android_device_executed":False,"cases":rows}
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT319_ORIGINAL_CONDITIONAL_RESUME_PASS",len(rows),report["original_diagnostic_count"],report["original_decrement_count"],len(PINS))
if __name__=="__main__":main()
