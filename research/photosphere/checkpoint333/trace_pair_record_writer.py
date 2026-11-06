#!/usr/bin/env python3
"""Checkpoint333: Identify original FOV config+0x68 128-byte record producer.

Original SHA-locked ARM64 unwind FDE, direct stores and call edges.
Disassembly only: never claim registration or real record production.
"""
import argparse,bisect,hashlib,json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={
 "fov_config_initializer":0xf213c,
 "fov_session_builder":0x340560,
 "registration_setup":0xf1cd0,
 "registration":0xf1d48,
 "alignment_finalizer":0x11e87c,
 "alignment_camera_update":0x11ec84,
 "original_pose_string_helper":0x347b0c,
 "rosette_factory":0x3441e0,
}
def main():
 p=argparse.ArgumentParser();p.add_argument("elf",type=Path);p.add_argument("--output",type=Path,default=Path("checkpoint333-producer-ownership.json"));args=p.parse_args()
 data=args.elf.read_bytes();assert hashlib.sha256(data).hexdigest()==SHA
 with args.elf.open("rb") as fp:
  elf=ELFFile(fp)
  frames=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"])) for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
 starts=[v[0] for v in frames]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return frames[i] if i>=0 and pc<frames[i][1] else None
 dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 funcs={}
 for name,pc in TARGETS.items():
  span=owner(pc)
  assert span and span[0]==pc and span[1]-span[0]<0x10000,(name,span)
  a,b=span
  ins=list(dis.disasm(data[a:b],a))
  assert len(ins)*4==b-a
  calls=[]
  stores=[]
  for i in ins:
   if i.mnemonic in ("bl","blr"):
    target=int(i.op_str[1:],16) if i.op_str.startswith("#0x") else None
    calls.append({"pc":hex(i.address),"op":i.mnemonic+" "+i.op_str,"target_fde":list(map(hex,owner(target))) if target and owner(target) else None})
   if i.mnemonic.startswith(("str","stur","stp","stnp")):
    stores.append({"pc":hex(i.address),"op":i.mnemonic+" "+i.op_str})
  funcs[name]={"fde":[hex(a),hex(b)],"instructions":len(ins),"calls":calls,"stores":stores,"all":[{"pc":hex(i.address),"op":i.mnemonic+" "+i.op_str} for i in ins]}
  print("CHECKPOINT333_FUNC",name,hex(a),hex(b),len(ins),"stores",len(stores),"calls",len(calls))
  for i in ins:
   if name in ("fov_config_initializer","fov_session_builder","registration_setup") or (
    name in ("alignment_finalizer","alignment_camera_update","original_pose_string_helper") and (
      "#0x68" in i.op_str or "#0x40" in i.op_str or " #0x80" in i.op_str
      or i.mnemonic in ("bl","blr")
    )
   ):
    print("CHECKPOINT333_ORIGINAL",name,hex(i.address),i.mnemonic,i.op_str)
  for c in calls:
   if name in ("fov_config_initializer","registration_setup","fov_session_builder"):
    print("CHECKPOINT333_CALL",name,c)
 result={"checkpoint":333,"sha256":SHA,"static_disassembly_only":True,"original_pair_writer_located":False,"functions":funcs}
 args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT333_STATIC_OWNER_SCAN_PASS",len(funcs))
if __name__=="__main__":main()
