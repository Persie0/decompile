#!/usr/bin/env python3
"""Checkpoint 301: bounded original ELF seed-thunk caller and w0 provenance.

This is a disassembly/audit, NOT a claim about runtime seed values. The
original Android process-global libc state or callers outside this ELF
are not observable from a static control-flow inventory.
"""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
SITES = {
    "seed_caller_tail": 0x2cbb90,
    "seed_precursor_branch": 0x2d70b0,
    "seed_entry": 0x2d70a4,
    "seed_tail_thunk": 0x2d80d8,
    "srand_plt": 0x3fbf20,
    "other_rng_wrapper": 0x2d80dc,
    "rand_plt": 0x3fbf30,
}
SEED_CONTEXT = (0x2cb980, 0x2cbdf0)
THUNK_CONTEXT = (0x2d8070, 0x2d8130)
PRECURSOR_CONTEXT = (0x2d6f70, 0x2d71c0)

def scan(elf: bytes, start: int, end: int, disasm):
    assert start % 4 == 0 and end % 4 == 0
    return [
        {"pc": hex(i.address), "mnemonic": i.mnemonic, "operands": i.op_str}
        for i in disasm.disasm(elf[start:end], start)
    ]

def branch_target(row):
    if row["mnemonic"] not in ("b", "bl", "cbz", "cbnz", "tbz", "tbnz"):
        return None
    try:
        return int(row["operands"].split(",")[-1].strip().lstrip("#"), 16)
    except ValueError:
        return None

def main():
    p = argparse.ArgumentParser()
    p.add_argument("elf", type=Path)
    p.add_argument("--output", type=Path, default=Path("checkpoint301-seed-caller-audit.json"))
    a = p.parse_args()
    elf = a.elf.read_bytes()
    assert hashlib.sha256(elf).hexdigest() == ELF_SHA256, "original ELF changed"
    from elftools.elf.elffile import ELFFile
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    from elftools.elf.relocation import RelocationSection
    with a.elf.open("rb") as f:
        image = ELFFile(f)
        text = image.get_section_by_name(".text")
        assert text is not None and int(text["sh_addr"]) == 0xed630
        text_start = int(text["sh_addr"])
        text_end = text_start + int(text["sh_size"])
        seed_pointer_relocations = []
        seed_entry_relocations = []
        seed_exports = []
        for sec in image.iter_sections():
            if isinstance(sec, RelocationSection):
                for reloc in sec.iter_relocations():
                    if reloc.is_RELA():
                        row = {"section":sec.name,"offset":hex(int(reloc["r_offset"])),"type":int(reloc["r_info_type"])}
                        if int(reloc["r_addend"]) == SITES["seed_caller_tail"]:
                            seed_pointer_relocations.append(row)
                        if int(reloc["r_addend"]) == SITES["seed_entry"]:
                            seed_entry_relocations.append(row)
            elif sec["sh_type"] in ("SHT_SYMTAB", "SHT_DYNSYM"):
                for symbol in sec.iter_symbols():
                    if int(symbol["st_value"]) == SITES["seed_caller_tail"]:
                        seed_exports.append({"table":sec.name,"name":symbol.name,"binding":str(symbol["st_info"]["bind"])})
    dec = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    caller = scan(elf, *SEED_CONTEXT, dec)
    thunk = scan(elf, *THUNK_CONTEXT, dec)
    precursor = scan(elf, *PRECURSOR_CONTEXT, dec)
    lookup = {int(row["pc"],16): row for row in caller + thunk + precursor}
    for name in ("seed_caller_tail", "seed_tail_thunk"):
        assert lookup[SITES[name]]["mnemonic"] == "b", lookup[SITES[name]]
    assert branch_target(lookup[SITES["seed_caller_tail"]]) == SITES["seed_tail_thunk"]
    assert lookup[SITES["seed_precursor_branch"]]["mnemonic"] == "b"
    assert branch_target(lookup[SITES["seed_precursor_branch"]]) == SITES["seed_caller_tail"]
    assert [(lookup[i]["mnemonic"],lookup[i]["operands"]) for i in range(0x2d70a4,0x2d70b4,4)] == [
        ("mov","w8, #0x10e1"), ("cmn","x0, #1"), ("csel","x0, x8, x0, eq"), ("b","#0x2cbb90")
    ], "native -1 sentinel maps to 0x10e1 before srand"
    assert branch_target(lookup[SITES["seed_tail_thunk"]]) == SITES["srand_plt"]

    calls = defaultdict(list)
    tails = defaultdict(list)
    all_text = scan(elf, text_start, text_end, dec)
    for row in all_text:
        t = branch_target(row)
        if row["mnemonic"] == "bl":
            calls[t].append(row["pc"])
        elif row["mnemonic"] == "b":
            tails[t].append(row["pc"])
    assert lookup[SITES["seed_caller_tail"]]["mnemonic"] == "b"
    assert hex(SITES["seed_caller_tail"]) in tails[SITES["seed_tail_thunk"]]
    for pc in (0x2cbc50, 0x2cbc5c, 0x2cbc9c, 0x2cbca8):
        assert hex(pc) in calls[SITES["other_rng_wrapper"]], (hex(pc), calls[SITES["other_rng_wrapper"]])

    # The seed argument to srand is in w0 under the AArch64 ABI. Preserve
    # the complete bounded caller window; do not infer a seed just because
    # the last visible w0 write is near the branch (control flow may merge).
    inbound = []
    for target, pcs in calls.items():
        if target is not None and SEED_CONTEXT[0] <= target < SEED_CONTEXT[1]:
            inbound.append({"destination":hex(target),"callers":pcs})
    inbound.sort(key=lambda entry: int(entry["destination"],16))
    result = {
        "checkpoint":301,
        "original_elf_sha256":ELF_SHA256,
        "original_seed_argument_register":"w0",
        "original_seed_call_chain":[
            {"site":hex(SITES["seed_precursor_branch"]),"target":hex(SITES["seed_caller_tail"]),"kind":"b"},
            {"site":hex(SITES["seed_caller_tail"]),"target":hex(SITES["seed_tail_thunk"]),"kind":"b"},
            {"site":hex(SITES["seed_tail_thunk"]),"target":hex(SITES["srand_plt"]),"kind":"b"},
        ],
        "seed_entry_incoming_direct_bl":calls[SITES["seed_entry"]],
        "seed_entry_incoming_direct_b":tails[SITES["seed_entry"]],
        "seed_entry_exact_addend_relocations":seed_entry_relocations,
        "seed_default_if_x0_equals_minus_one":0x10e1,
        "seed_precedence":"compare full x0 against -1 before truncation to w0",
        "seed_precursor_incoming_direct_bl":calls[SITES["seed_precursor_branch"]],
        "seed_precursor_incoming_direct_b":tails[SITES["seed_precursor_branch"]],
        "seed_wrapper_incoming_direct_bl":calls[SITES["seed_caller_tail"]],
        "seed_wrapper_incoming_direct_b":tails[SITES["seed_caller_tail"]],
        "seed_wrapper_exact_addend_relocations":seed_pointer_relocations,
        "seed_wrapper_symbol_names":seed_exports,
        "seed_tail_thunk_incoming_direct_bl":calls[SITES["seed_tail_thunk"]],
        "seed_tail_thunk_incoming_direct_b":tails[SITES["seed_tail_thunk"]],
        "other_rng_wrapper_incoming_direct_bl":calls[SITES["other_rng_wrapper"]],
        "possible_caller_function_entrypoints":inbound,
        "bounded_seed_precursor_disassembly":precursor,
        "bounded_seed_caller_disassembly":caller,
        "bounded_rng_thunk_disassembly":thunk,
        "runtime_seed_value_observed":False,
        "original_android_process_global_rand_state_replayed":False,
        "inference_limit":"Control-flow only; seed source and JNI/native interleaving require typed dynamic evidence",
    }
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print("CHECKPOINT301_SEED_CHAIN",json.dumps(result["original_seed_call_chain"]))
    print("CHECKPOINT301_SEED_ENTRY_REFERENCES",json.dumps({
        "bl":calls[SITES["seed_entry"]],
        "b":tails[SITES["seed_entry"]],
        "relocations":seed_entry_relocations
    }))
    print("CHECKPOINT301_SEED_PRECURSOR_REFERENCES",json.dumps({
        "bl":calls[SITES["seed_precursor_branch"]],
        "b":tails[SITES["seed_precursor_branch"]]
    }))
    print("CHECKPOINT301_SEED_WRAPPER_REFERENCES",json.dumps({
        "bl":calls[SITES["seed_caller_tail"]],
        "b":tails[SITES["seed_caller_tail"]],
        "relocations":seed_pointer_relocations,
        "symbols":seed_exports
    }))
    print("CHECKPOINT301_INBOUND_SEED_REGION",json.dumps(inbound))
    print("CHECKPOINT301_ORIGINAL_CALLER_START")
    for row in caller:
        print(row["pc"],row["mnemonic"],row["operands"])
    print("CHECKPOINT301_ORIGINAL_CALLER_END")
    print("CHECKPOINT301_ORIGINAL_PRECURSOR_START")
    for row in precursor:
        print(row["pc"],row["mnemonic"],row["operands"])
    print("CHECKPOINT301_ORIGINAL_PRECURSOR_END")
    print("CHECKPOINT301_ORIGINAL_THUNK_START")
    for row in thunk:
        print(row["pc"],row["mnemonic"],row["operands"])
    print("CHECKPOINT301_ORIGINAL_THUNK_END")
    print("CHECKPOINT301_ORIGINAL_SEED_CALLER_AUDIT_PASSED",len(caller),len(thunk))

if __name__ == "__main__":
    main()
