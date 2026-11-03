#!/usr/bin/env python3
"""Checkpoint281: original estimator vptr -> function relocation slots -> BLR candidates.

Use only genuine GCam 8.8.225 ARM64 ELF. Source-backed vptr store
0x11c8d0/0x11c8d4/0x11c8e0 is checked, actual R_AARCH64_RELATIVE
relocations map vtable+0x30 to removal and vtable+0x70 to largest-
component eligibility. Search original executable instructions for
potential indirect dispatch. Candidate BLRs are NOT automatically
established as calls on the estimator instance.
"""
import json
import re
import struct
import sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

ELF=Path(sys.argv[1] if len(sys.argv)>1 else "original.so")
EXPECTED_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
VPTR=0x3fdca0
METHODS={"0x30":0x11e3e4,"0x70":0x11ef24}
CONSTRUCTOR_PCS=(0x11c8d0,0x11c8d4,0x11c8e0)

def main():
    import hashlib
    raw=ELF.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==EXPECTED_SHA
    dis=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    with ELF.open("rb") as f:
        elf=ELFFile(f)
        sections=list(elf.iter_sections())
        relocs={}
        for sec in sections:
            if sec["sh_type"]!="SHT_RELA":continue
            for item in sec.iter_relocations():
                va=int(item["r_offset"])
                if item["r_info_type"]==1027:
                    relocs[va]=int(item["r_addend"])
        assert relocs[VPTR+0x30]==METHODS["0x30"],"removal vtable slot changed"
        assert relocs[VPTR+0x70]==METHODS["0x70"],"eligibility vtable slot changed"
        table=[]
        for i in range(-2,25):
            va=VPTR+i*8
            table.append({
                "vtable_slot_index":i,
                "vtable_byte_offset_from_object_vptr":i*8,
                "destination_va":hex(va),
                "relocated_target_va":hex(relocs[va]) if va in relocs else None,
                "original_file_qword_hex":(
                    hex(struct.unpack_from("<Q",raw,va)[0])
                    if va+8<=len(raw) else None
                )
            })
        # Source-backed original constructor from previous disassembly.
        insns=list(dis.disasm(raw[0x11c8d0:0x11c8e4],0x11c8d0))
        record={ins.address:ins for ins in insns}
        assert all(pc in record for pc in CONSTRUCTOR_PCS)
        assert record[0x11c8d0].mnemonic=="adrp" and "#0x3fd000" in record[0x11c8d0].op_str
        assert record[0x11c8d4].mnemonic=="add" and "#0xca0" in record[0x11c8d4].op_str
        assert record[0x11c8e0].mnemonic=="str" and "[x0]" in record[0x11c8e0].op_str
        constructor=[{
            "pc":hex(pc),"instruction":record[pc].mnemonic+" "+record[pc].op_str
        } for pc in CONSTRUCTOR_PCS]
        print("CHECKPOINT281_ORIGINAL_ESTIMATOR_VPTR",hex(VPTR),
              "constructor",constructor,flush=True)
        print("CHECKPOINT281_ORIGINAL_VTABLE_METHODS",
              "remove",hex(relocs[VPTR+0x30]),"eligibility",hex(relocs[VPTR+0x70]),
              flush=True)
        for record in table:
            if record["relocated_target_va"] is not None:
                print("CHECKPOINT281_ORIGINAL_VTABLE_SLOT",
                    record["vtable_slot_index"],record["destination_va"],
                    record["relocated_target_va"],flush=True)

        # Static BLR candidates: original ELF executable segment code
        # where an explicit vtable displacement is followed by blr of
        # the loaded function register (within 8 instructions).
        # This is a deliberately overinclusive set; exact target-object
        # identity and caller are a separate dynamic proof obligation.
        candidates=[]
        for segment in elf.iter_segments():
            if segment["p_type"]!="PT_LOAD" or not (segment["p_flags"] & 1):
                continue
            offset=int(segment["p_offset"])
            va=int(segment["p_vaddr"])
            count=int(segment["p_filesz"])
            decoded=list(dis.disasm(raw[offset:offset+count],va))
            for idx,ins in enumerate(decoded):
                if ins.mnemonic not in ("ldr","ldur"):continue
                m=re.fullmatch(
                    r"(x\d+), \[(x\d+), #(0x[0-9a-f]+|\d+)\]",
                    ins.op_str.strip()
                )
                if not m:continue
                dest,owner,immediate=m.groups()
                displacement=int(immediate,0)
                if displacement not in (0x30,0x70):continue
                next_ins=decoded[idx+1:idx+10]
                valid=[]
                for later in next_ins:
                    if later.mnemonic=="blr" and later.op_str.strip()==dest:
                        valid.append(later)
                        break
                    if later.mnemonic in ("br","ret","b"):break
                if not valid:continue
                call=valid[0]
                context=decoded[max(0,idx-7):min(len(decoded),idx+12)]
                candidates.append({
                    "original_vtable_slot_displacement":hex(displacement),
                    "loaded_function_register":dest,
                    "source_object_or_vptr_register":owner,
                    "original_load_pc":hex(ins.address),
                    "original_call_pc":hex(call.address),
                    "separation_instructions":(call.address-ins.address)//4,
                    "context":[
                        {"pc":hex(x.address),
                         "instruction":x.mnemonic+" "+x.op_str}
                        for x in context
                    ]
                })
        found70=[x for x in candidates if x["original_vtable_slot_displacement"]=="0x70"]
        found30=[x for x in candidates if x["original_vtable_slot_displacement"]=="0x30"]
        print("CHECKPOINT281_ORIGINAL_INDIRECT_DISPATCH_CANDIDATE_COUNTS",
              "eligibility_offset70",len(found70),
              "removal_offset30",len(found30),flush=True)
        for candidate in candidates[:250]:
            print("CHECKPOINT281_ORIGINAL_INDIRECT_CANDIDATE",
                  candidate["original_vtable_slot_displacement"],
                  candidate["original_load_pc"],candidate["original_call_pc"],
                  "register",candidate["loaded_function_register"],flush=True)
        result={
            "original_elf_sha256":EXPECTED_SHA,
            "original_cxx_estimator_constructor_vptr":hex(VPTR),
            "original_constructor_vptr_store":constructor,
            "original_vtable_entries":table,
            "original_vtable_methods":{
                "removal":{"offset_from_vptr":0x30,"original_function":"0x11e3e4",
                           "relocated_slot":hex(VPTR+0x30)},
                "component_eligibility":{"offset_from_vptr":0x70,
                     "original_function":"0x11ef24","relocated_slot":hex(VPTR+0x70)}
            },
            "candidate_indirect_dispatches":candidates,
            "candidate_eligibility_load_count":len(found70),
            "candidate_removal_load_count":len(found30),
            "candidate_scan_is_overinclusive":True,
            "verified_actual_caller_of_eligibility":False,
            "eligibility_runtime_session_stage_established":False
        }
        Path("checkpoint281-vtable-dispatch.json").write_text(json.dumps(result,indent=2)+"\n")
        print("CHECKPOINT281_ORIGINAL_VTABLE_DISPATCH_SCAN_PASSED",flush=True)

if __name__=="__main__":
    main()
