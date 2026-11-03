#!/usr/bin/env python3
"""Checkpoint283: exhaustive executable-section scan for original ARM64 vtable calls.

Unlike checkpoint281's executable PT_LOAD linear scan, restrict disassembly to
ELF sections marked SHF_EXECINSTR, use Capstone skipdata, and confirm the
scanner detects the KNOWN original 0x11e414 -> 0x11e418 virtual +0x20
load/BLR. Only then interpret +0x30 and +0x70 candidate counts.
A matching displacement is NOT proof the receiver has estimator vptr.
"""
import hashlib
import json
import re
import sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM

ORIGINAL_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ELF=Path(sys.argv[1] if len(sys.argv)>1 else "original.so")
OFFSETS={0x20:"positive_control_native_vcall",0x30:"estimator_remove_candidate",0x70:"estimator_eligibility_candidate"}

def main():
    raw=ELF.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ORIGINAL_SHA
    d=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    d.skipdata=True
    with ELF.open("rb") as handle:
        elf=ELFFile(handle)
        decoded=[]
        scans=[]
        for section in elf.iter_sections():
            if not (section["sh_flags"]&4) or section["sh_type"]!="SHT_PROGBITS":
                continue
            off=int(section["sh_offset"])
            start=int(section["sh_addr"])
            size=int(section["sh_size"])
            insns=list(d.disasm(raw[off:off+size],start))
            decoded.extend(insns)
            scans.append({
                "name":section.name,
                "original_virtual_address":hex(start),
                "original_byte_size":size,
                "decoded_instructions_or_skipdata_entries":len(insns),
                "includes_original_positive_control_pc":
                    start<=0x11e414<start+size
            })
        # No cross-section adjacency. We still scan the original selected
        # sections in ascending virtual address for relevant load sites.
        decoded.sort(key=lambda ins:ins.address)
        bypc={x.address:x for x in decoded}
        assert 0x11e414 in bypc and 0x11e418 in bypc,(
            "original decoder did not cover known virtual callsite",scans)
        control_load=bypc[0x11e414]
        control_call=bypc[0x11e418]
        assert control_load.mnemonic=="ldr"
        assert "#0x20" in control_load.op_str
        assert control_call.mnemonic=="blr"
        assert control_call.op_str.strip()=="x8"
        candidates=[]
        all_displacement_loads=[]
        for idx,ins in enumerate(decoded):
            if ins.mnemonic not in ("ldr","ldur","ldp"):
                continue
            op=ins.op_str.strip()
            one=re.fullmatch(
                r"(x\d+), \[(x\d+), #(0x[0-9a-f]+|\d+)\]",op
            )
            two=re.fullmatch(
                r"(x\d+), (x\d+), \[(x\d+), #(0x[0-9a-f]+|\d+)\]",op
            )
            if one:
                dsts=[one.group(1)]
                base=one.group(2)
                immediate=int(one.group(3),0)
            elif two:
                dsts=[two.group(1),two.group(2)]
                base=two.group(3)
                immediate=int(two.group(4),0)
            else:
                continue
            if immediate not in OFFSETS:continue
            record={
                "original_load_pc":hex(ins.address),
                "original_load":ins.mnemonic+" "+op,
                "offset":hex(immediate),
                "offset_role":OFFSETS[immediate],
                "loaded_registers":dsts,
                "base_register":base,
            }
            all_displacement_loads.append(record)
            follows=decoded[idx+1:idx+17]
            # A linear backward-static heuristic. No SSA, alias or control-
            # flow guarantees: even a matched +0x70 and BLR remains only
            # a potential call on the estimator type.
            matching=[]
            for j in follows:
                if j.address-ins.address>0x40:break
                if j.mnemonic in ("blr","br") and j.op_str.strip() in dsts:
                    matching.append(j)
                    break
                if j.mnemonic=="ret" or (j.mnemonic=="b" and j.op_str.startswith("#")):
                    break
            if matching:
                call=matching[0]
                context=[
                    {"pc":hex(v.address),"instruction":v.mnemonic+" "+v.op_str}
                    for v in decoded[max(0,idx-8):idx+17]
                    if ins.address-0x20<=v.address<=ins.address+0x40
                ]
                candidates.append({**record,"original_indirect_call_pc":hex(call.address),
                                   "call":call.mnemonic+" "+call.op_str,
                                   "context":context})
        ctrl=[x for x in candidates if x["original_load_pc"]=="0x11e414"
              and x["original_indirect_call_pc"]=="0x11e418"]
        assert len(ctrl)==1,("positive control was not detected",ctrl)
        grouped={}
        for off,label in OFFSETS.items():
            key=hex(off)
            matching_loads=[x for x in all_displacement_loads if x["offset"]==key]
            matching_calls=[x for x in candidates if x["offset"]==key]
            grouped[key]={
                "label":label,
                "total_original_displacement_loads":len(matching_loads),
                "original_candidate_indirect_call_count":len(matching_calls),
                "all_original_displacement_loads":matching_loads,
                "candidate_indirect_call_contexts":matching_calls
            }
            print("CHECKPOINT283_ORIGINAL_OFFSET_RESULTS",key,label,
                  "loads",len(matching_loads),
                  "candidate_calls",len(matching_calls),flush=True)
            for x in matching_calls[:80]:
                print("CHECKPOINT283_ORIGINAL_INDIRECT_CALL_CANDIDATE",
                      key,x["original_load_pc"],x["original_indirect_call_pc"],
                      x["original_load"],flush=True)
        report={
            "original_elf_sha256":ORIGINAL_SHA,
            "executable_sections_scanned":scans,
            "positive_control_original_load_pc":"0x11e414",
            "positive_control_original_blr_pc":"0x11e418",
            "positive_control_found":True,
            "vtable_method_offsets":grouped,
            "scanner_does_not_prove_original_estimator_receiver_identity":True,
            "actual_eligibility_session_caller_verified":False
        }
        Path("checkpoint283-callers.json").write_text(json.dumps(report,indent=2)+"\n")
        print("CHECKPOINT283_ORIGINAL_ELF_CALLSITE_SCAN_PASSED",flush=True)
if __name__=="__main__":
    main()
