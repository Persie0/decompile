#!/usr/bin/env python3
"""Checkpoint252: source-executed pinned original ARM64 matcher ABI disassembly.

Read *original* liblightcycle.so instructions from the mapped pinned ELF and
capture control flow for multi-frame matching handoff. This checkpoint is
static ABI discovery, NOT evidence of successful native feature matching.
"""
import importlib.util
import json
import re
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

HERE=Path(__file__).resolve().parent
PROBE=HERE.parents[2]/"research/photosphere/checkpoint218/native_linear_clone_probe.py"
spec=importlib.util.spec_from_file_location("checkpoint218_native_linear", PROBE)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
assert mod.SHA=="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
vm=mod.VM()
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
md.detail=False

sections={
 "addimage_post_extractor":(0x11d9cc,0x11de10),
 "matcher_wrapper":(0x120600,0x120810),
 "multilevel_matcher":(0x1263f0,0x126614),
 "per_level_patch_matcher":(0x126614,0x126a80),
 "bin_lookup":(0x126020,0x126188),
 "native_feature_wrapper":(0x126188,0x126308),
}
out={}
for name,(start,end) in sections.items():
    assert end>start and (end-start)%4==0
    ins=list(md.disasm(bytes(vm.uc.mem_read(start,end-start)),start))
    assert ins and ins[0].address==start and all(p.size==4 for p in ins),(name,"invalid original ARM64 disassembly")
    calls=[{"pc":hex(p.address),"mnemonic":p.mnemonic,"target":p.op_str}
           for p in ins if p.mnemonic.startswith("bl")]
    out[name]={
      "start":hex(start),"end_exclusive":hex(end),
      "instructions":[{"pc":hex(p.address),"mnemonic":p.mnemonic,"operands":p.op_str} for p in ins],
      "calls":calls
    }
    print("CHECKPOINT252_REGION",name,"instructions",len(ins),"calls",len(calls),flush=True)
    for p in ins:
        if p.mnemonic.startswith("bl") or (
            name=="addimage_post_extractor" and p.address in
            [0x11d9cc,0x11db70,0x11db88,0x11db8c]):
            print("CHECKPOINT252_CALLSITE",name,hex(p.address),p.mnemonic,p.op_str,flush=True)

# Preserve native program instructions to inspect the true ABI for the
# original wrapper/low-level matcher. No guessed register arguments,
# injected matches, or reinterpretation of an empty first-image path.
data={
  "elf_sha256":mod.SHA,
  "source":"original liblightcycle.so, Google Camera 8.8.225.510547499.09",
  "scope":"Static original ARM64 AddImage->native matcher ABI and per-level scan; original execution/matcher output not yet asserted.",
  "sections":out
}
path=HERE/"native-matcher-abi.json"
path.write_text(json.dumps(data,indent=2)+"\n")
print("CHECKPOINT252_DISASSEMBLY_PASS",json.dumps({k:len(v["instructions"]) for k,v in out.items()}))
