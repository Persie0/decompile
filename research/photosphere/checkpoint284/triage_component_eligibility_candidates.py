#!/usr/bin/env python3
"""Checkpoint284: ABI triage of original +0x70 virtual-call candidates.

Consumes the original SHA-pinned checkpoint283 disassembly artifact.
Classifications are deliberately conservative: nearby writes to W1/X1
indicate possible argument shape; they DO NOT prove object vptr identity,
actual reachability, or that the original function is 0x11ef24.
"""
import json
import re
import sys
from pathlib import Path

EXPECTED_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"

def classify(item):
    context=item["context"]
    pc=int(item["original_load_pc"],16)
    before=[i for i in context if int(i["pc"],16)<pc
            and int(i["pc"],16)>=pc-0x24]
    # Calls clobber ABI argument registers, so only consider writes
    # since the last nearby call as an explicit argument-setter clue.
    barrier=next((k for k in range(len(before)-1,-1,-1)
                  if re.match(r"^(bl|blr|ret)\b|^b\s+#",before[k]["instruction"])), -1)
    writes=[]
    for i in before[barrier+1:]:
        ins=i["instruction"]
        # Direct write to either 32-bit or 64-bit register 1.
        m=re.match(r"^([a-z0-9.]+)\s+([wx]1)(?:,|\s|$)",ins)
        # ldp w2,w1 writes W1 as its second destination.
        ldp=re.match(r"^ldp\s+[wx]\d+,\s*([wx]1),\s",ins)
        if m or ldp:
            writes.append({
                "pc":i["pc"],
                "instruction":ins,
                "dest":m.group(2) if m else ldp.group(1)
            })
    loaded=item.get("loaded_registers",[])
    call=item.get("call","")
    # If x1 is the indirect branch target, it is not the ABI image index.
    target=re.search(r"\b(?:br|blr)\s+(x\d+)\b",call)
    if target and target.group(1)=="x1":
        category="indirect_branch_target_is_x1"
    elif not writes:
        category="no_recent_explicit_w1_or_x1_write"
    else:
        last=writes[-1]
        ins=last["instruction"]
        if last["dest"]=="w1":
            category="recent_integer_w1_write_possible_index"
        elif (re.search(r"\bsp\b",ins)
              or re.search(r"\b(?:sub|add)\s+x1,",ins)
              or re.match(r"^(mov|ldr)\s+x1,",ins)):
            category="recent_x1_pointer_or_word_write_not_proven_index"
        else:
            category="recent_x1_write_unknown_semantics"
    near=[v["instruction"] for v in before[-7:]]
    return {
        "original_load_pc":item["original_load_pc"],
        "original_indirect_call_pc":item["original_indirect_call_pc"],
        "original_load":item["original_load"],
        "original_call":item["call"],
        "source_vptr_register":item["base_register"],
        "apparent_argument1_category":category,
        "recent_argument1_writes":writes,
        "last_seven_original_instructions_before_load":near,
        "verified_original_estimator_vptr_at_receiver":False,
        "verified_call_target_0x11ef24":False
    }

def main():
    path=Path(sys.argv[1])
    d=json.loads(path.read_text())
    assert d["original_elf_sha256"]==EXPECTED_SHA
    assert d["positive_control_found"]
    assert d["vtable_method_offsets"]["0x20"]["original_candidate_indirect_call_count"]>=1
    candidates=d["vtable_method_offsets"]["0x70"]["candidate_indirect_call_contexts"]
    assert len(candidates)==39,("source checkpoint283 changed",len(candidates))
    results=[classify(c) for c in candidates]
    assert len({x["original_load_pc"] for x in results})==39
    categories={}
    for x in results:
        categories.setdefault(x["apparent_argument1_category"],[]).append(
            x["original_load_pc"])
    # Confirm the script catches a genuine image-index-looking argument
    # and rejects three known non-index shapes from the original bytes.
    bypc={x["original_load_pc"]:x for x in results}
    assert bypc["0x322280"]["apparent_argument1_category"]==(
        "recent_integer_w1_write_possible_index")
    assert bypc["0x323bf8"]["apparent_argument1_category"]==(
        "recent_integer_w1_write_possible_index")
    assert bypc["0x11b8f4"]["apparent_argument1_category"]==(
        "recent_x1_pointer_or_word_write_not_proven_index")
    assert bypc["0x11d6f4"]["apparent_argument1_category"]==(
        "recent_x1_pointer_or_word_write_not_proven_index")
    assert bypc["0x17cc24"]["apparent_argument1_category"]==(
        "no_recent_explicit_w1_or_x1_write")
    assert bypc["0xefd24"]["apparent_argument1_category"]==(
        "indirect_branch_target_is_x1")
    result={
        "original_elf_sha256":EXPECTED_SHA,
        "input_original_public_run":"https://github.com/Persie0/Playground/actions/runs/41562370692",
        "original_estimator_vptr":"0x3fdca0",
        "original_estimator_component_virtual_offset":"0x70",
        "original_component_native_target":"0x11ef24",
        "original_candidate_load_count":len(candidates),
        "arg1_shape_categories":categories,
        "candidate_callsite_triage":results,
        "heuristic_only_not_receiver_vptr_proof":True,
        "identified_real_component_eligibility_caller":False,
    }
    Path("checkpoint284-candidate-triage.json").write_text(
        json.dumps(result,indent=2)+"\n")
    for label,pcs in categories.items():
        print("CHECKPOINT284_ABI_CATEGORY",label,len(pcs),
              ",".join(pcs),flush=True)
    assert sum(len(v) for v in categories.values())==39
    print("CHECKPOINT284_ORIGINAL_CANDIDATE_TRIAGE_PASSED",flush=True)

if __name__=="__main__":
    main()
