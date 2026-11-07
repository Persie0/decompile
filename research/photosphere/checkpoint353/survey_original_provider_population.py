#!/usr/bin/env python3
"""Checkpoint353: source-original provider child-pointer population survey.

Important correction to checkpoint352:
original 0x343d24 factory allocates a temporary 8-byte-per-image
pointer vector, MEMSETs it to zero, THEN 0x343e74 copies its
entries into provider+0x28. Consequently a copied pointer
proves no real child-model allocation at construction time.

Inspect all concrete provider vtable methods for subsequent
population, allocation, calls, and child-pointer ownership.
Do not label an arbitrary +0x28 store as same receiver without
exact dataflow. No real child virtual method is executed here.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
VTABLE_METHODS={
 "plus_0x00":0x344520, "plus_0x08":0x3445cc,
 "plus_0x10":0x344678, "plus_0x18":0x344818,
 "plus_0x20":0x344828, "plus_0x28_getter":0x3448d0,
 "plus_0x30":0x344978, "plus_0x38":0x344a4c,
 "plus_0x40":0x344c84, "plus_0x48":0x344d54,
 "plus_0x50":0x344f18, "plus_0x58":0x330598,
 "plus_0x60":0x3450dc, "plus_0x68":0x3453c4,
 "plus_0x70":0x3454ec, "plus_0x78":0x34550c,
 "plus_0x80":0x345514, "plus_0x88":0x34565c,
}
PINS={
 0x343d38:("mov","w0, #0x40"),
 0x343d64:("tbnz","w8, #0x1f, #0x343e64"),
 0x343d68:("lsl","x22, x8, #3"),
 0x343d70:("bl","#0x3f19f4"),
 0x343d78:("mov","w1, wzr"),
 0x343d7c:("mov","x2, x22"),
 0x343d84:("str","x0, [sp, #0x18]"),
 0x343d8c:("bl","#0x3fbba0"),
 0x343d90:("str","x23, [sp, #0x20]"),
 0x343e1c:("add","x1, sp, #0x18"),
 0x343e2c:("bl","#0x343e74"),
 0x343eb4:("str","q0, [x21, #0x28]!"),
 0x343ecc:("mov","x19, x1"),
 0x343f7c:("ldr","x10, [x8]"),
 0x343f8c:("str","x10, [x11]"),
 0x343fac:("ldr","x11, [x11, x10]"),
 0x343fb0:("str","x11, [x12, x10]"),
 0x3448dc:("ldp","x8, x9, [x0, #0x28]"),
 0x3448f4:("ldr","x0, [x8, x0, lsl #3]"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint353-original-provider-methods.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,pin in PINS.items():
  ins=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(hex(pc),pin,ins)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  sec=elf.get_section_by_name(".text")
  assert sec is not None
  lo=int(sec["sh_addr"]);hi=lo+int(sec["sh_size"])
  code=sec.data()
  fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"]))
     for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
 starts=[f[0] for f in fdes]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return fdes[i] if i>=0 and fdes[i][0]<=pc<fdes[i][1] else None
 methods=[]
 for name,entry in VTABLE_METHODS.items():
  fn=owner(entry)
  assert fn is not None and lo<=fn[0]<fn[1]<=hi,(name,entry,fn)
  start,end=fn
  instructions=list(cs.disasm(code[start-lo:end-lo],start))
  assert len(instructions)==(end-start)//4,(name,start,end)
  rows=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str} for i in instructions]
  interesting=[]
  for row in rows:
   mnemonic=row["op"]
   operands=row["args"]
   if mnemonic in ("bl","blr","br","ret") or mnemonic.startswith(("str","stur","stp","stnp")) or \
       (("0x28" in operands or "0x30" in operands or "0x38" in operands) and mnemonic in ("ldr","ldp","add")):
    interesting.append(row)
  mallocs=[row for row in rows if row["op"]=="bl" and row["args"]=="#0x3f19f4"]
  stores=[row for row in rows if row["op"].startswith(("str","stur","stp","stnp"))]
  vptrs=[row for row in rows if row["op"]=="adrp" and ("#0x40" in row["args"] or "#0x41" in row["args"])]
  bcls=[row for row in rows if row["op"] in ("bl","blr")]
  print("CHECKPOINT353_PROVIDER_METHOD",name,hex(start),hex(end),
        "insn",len(rows),"stores",len(stores),"allocs",len(mallocs),
        "calls",len(bcls),"vtable_candidates",len(vptrs))
  for row in interesting:
   print("CHECKPOINT353_METHOD_EVIDENCE",name,row["pc"],row["op"],row["args"])
  methods.append({
    "name":name,"source_original_vtable_method_va":hex(entry),
    "original_function_fde":[hex(start),hex(end)],
    "source_original_instruction_count":len(rows),
    "source_original_calls":[r for r in rows if r["op"] in ("bl","blr","br")],
    "source_original_stores":stores,
    "source_original_all_instructions":rows,
    "native_original_child_pointer_populated_proven":False
  })
 # Specific direct BL sites for provider/config factory, including all
 # source caller FDEs; a direct call alone does not prove child class.
 targets={0x343d24,0x343e74,0x345b14,0x3471d8,0x3448d0}
 direct=[]
 for i in cs.disasm(code,lo):
  if i.mnemonic=="bl" and i.op_str.startswith("#0x"):
   dst=int(i.op_str[1:],16)
   if dst in targets:
    fn=owner(i.address)
    direct.append({
     "caller_pc":hex(i.address),"callee_pc":hex(dst),
     "caller_fde":[hex(fn[0]),hex(fn[1])] if fn else None
    })
 print("CHECKPOINT353_DIRECT_PROVIDER_CALLERS",len(direct),direct[:80])
 out={
  "checkpoint":353,"original_elf_sha256":SHA,
  "source_original_opcode_pins":len(PINS),
  "source_original_provider_factory_initializes_child_pointer_array_with_memset_zero":True,
  "source_original_zero_child_pointer_buffer_size_is_count_times_eight":True,
  "source_original_provider_constructor_copies_initial_pointer_slots":True,
  "source_original_real_child_object_constructed_at_factory_not_proven":True,
  "source_original_provider_vtable_method_count":len(methods),
  "source_original_factory_direct_callers":direct,
  "source_original_provider_vtable_methods":methods,
  "source_original_actual_child_vtable_resolved":False,
  "source_original_child_virtual_callbacks_executed":False,
 }
 args.output.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT353_PROVIDER_POPULATION_SURVEY_PASS",
       len(PINS),len(methods),len(direct))
if __name__=="__main__":main()
