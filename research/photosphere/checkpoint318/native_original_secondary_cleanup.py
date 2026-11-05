#!/usr/bin/env python3
"""Checkpoint318 — source-execute original second-caller vector cleanup.

Executes unchanged GCam 8.8 ARM64 0x314340..0x314364, with a minimal
RET-only shim at its internal heap-release helper 0x3f1a98.
The real release implementation/allocator state are NOT executed.
"""
import argparse,hashlib,json,struct
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START,STOP,FREE=0x314340,0x314218,0x3f1a98
PINS={
 0x314340:("ldr","x8, [sp, #0x188]"),
 0x314344:("cbz","x8, #0x314358"),
 0x314348:("mov","x0, x8"),
 0x31434c:("str","x8, [sp, #0x190]"),
 0x314350:("bl","#0x3f1a98"),
 0x314354:("ldr","x0, [sp, #0x1a0]"),
 0x314358:("cbz","x0, #0x314218"),
 0x31435c:("str","x0, [sp, #0x1a8]"),
 0x314360:("bl","#0x3f1a98"),
 0x314364:("b","#0x314218"),
}
# Values are initial descriptor capacity and logical length
CASES=[
 ("both_null",0,0,0,0),
 ("mapped_only_empty",0,0,1,0),
 ("bin_only_empty",1,0,0,0),
 ("both_allocated_empty",1,0,1,0),
 ("both_one",1,1,1,1),
 ("both_four",4,4,4,4),
 ("different_capacities",8,2,3,2),
 ("mapped_spare_only",2,1,9,1),
 ("bin_spare_only",12,1,1,1),
 ("one_mapped_zero_bins",0,0,5,2),
 ("one_bin_zero_mapped",5,2,0,0),
]
def run_case(binary,case):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
 from unicorn.arm64_const import UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_LR
 name,bc,bl,mc,ml=case
 assert 0<=bl<=bc and 0<=ml<=mc
 binptr=0x210200 if bc else 0
 mappedptr=0x211200 if mc else 0
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0x314000,0x2000);vm.mem_write(0x314000,binary[0x314000:0x316000])
 vm.mem_map(0x3f1000,0x1000)
 vm.mem_write(FREE,b"\xc0\x03\x5f\xd6") # AArch64 RET; shim only
 vm.mem_map(0x210000,0x3000);vm.mem_map(0x250000,0x2000)
 sp=0x250800
 vm.reg_write(UC_ARM64_REG_SP,sp)
 # Source invariant: for nonempty original loop X0 is retained bin begin;
 # empty-loop path 0x31433c copies X8 (same begin) to X0.
 vm.reg_write(UC_ARM64_REG_X0,binptr)
 vm.mem_write(sp+0x188,struct.pack("<QQQ",mappedptr,mappedptr+ml*4 if mc else 0,mappedptr+mc*4 if mc else 0))
 vm.mem_write(sp+0x1a0,struct.pack("<QQQ",binptr,binptr+bl*4 if bc else 0,binptr+bc*4 if bc else 0))
 trace=[];releases=[]
 def hook(uc,pc,size,ignored):
  trace.append(pc)
  if pc==FREE:
   releases.append({"original_free_pc":hex(FREE),
                    "original_call_return_pc":hex(uc.reg_read(UC_ARM64_REG_LR)),
                    "original_x0_allocation_pointer":uc.reg_read(UC_ARM64_REG_X0)})
  if pc==STOP:uc.emu_stop()
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.emu_start(START,0x314400,timeout=1_000_000,count=35)
 assert trace and trace[-1]==STOP,(name,[hex(x) for x in trace])
 expected=([mappedptr] if mc else [])+([binptr] if bc else [])
 assert [f["original_x0_allocation_pointer"] for f in releases]==expected,(name,releases,expected)
 assert [f["original_call_return_pc"] for f in releases]==([hex(0x314354)] if mc else [])+([hex(0x314364)] if bc else []),(name,releases)
 mapped=struct.unpack("<QQQ",bytes(vm.mem_read(sp+0x188,24)))
 bins=struct.unpack("<QQQ",bytes(vm.mem_read(sp+0x1a0,24)))
 assert mapped==(mappedptr,mappedptr if mc else 0,mappedptr+mc*4 if mc else 0),(name,mapped)
 assert bins==(binptr,binptr if bc else 0,binptr+bc*4 if bc else 0),(name,bins)
 return {"name":name,"initial_bin_length":bl,"initial_bin_capacity":bc,
         "initial_mapped_length":ml,"initial_mapped_capacity":mc,
         "original_bin_pointer":binptr,"original_mapped_pointer":mappedptr,
         "original_release_calls":releases,
         "original_final_bin_descriptor":list(bins),
         "original_final_mapped_descriptor":list(mapped),
         "original_exit_pc":hex(trace[-1]),
         "original_trace_pcs":[hex(x) for x in trace]}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint318-original-cleanup.json"))
 args=p.parse_args()
 data=args.elf.read_bytes()
 assert hashlib.sha256(data).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,want in PINS.items():
  ins=list(cs.disasm(data[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==want,(hex(pc),ins,want)
 cases=[run_case(data,c) for c in CASES]
 report={"checkpoint":318,"original_elf_sha256":SHA,
         "original_secondary_caller_bl_pc":"0x314294",
         "original_cleanup_entry_pc":hex(START),
         "original_cleanup_exit_pc":hex(STOP),
         "original_internal_release_helper_pc":hex(FREE),
         "original_exact_opcode_pins":len(PINS),
         "original_fixture_count":len(cases),
         "original_release_calls":sum(len(x["original_release_calls"]) for x in cases),
         "original_unmodified_destructor_instructions_executed":True,
         "original_release_helper_ret_shimmed":True,
         "original_release_implementation_executed":False,
         "original_android_device_executed":False,
         "cases":cases}
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT318_NATIVE_SECONDARY_CLEANUP_PASS",len(cases),report["original_release_calls"],len(PINS))
if __name__=="__main__":
 main()
