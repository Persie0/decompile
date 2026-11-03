#!/usr/bin/env python3
"""Checkpoint290: verify and catalog ORIGINAL remaining +0x70 ARM64 callsites.

This is not a vptr proof. Not every +0x70 slot-load is an indirect call. ABI argument shape, nearby instruction windows and
machine register definitions help prioritize follow-up work only. Never
promote a virtual +0x70 call to 0x11ef24 without receiver identity.
"""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRIAGE = HERE.parent / "checkpoint284" / "native-original-eligibility-abi-candidate-compact.json"
SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
EXCLUDED_ON_VERIFIED_PATHS = {
    "0xf1ebc", "0x11b950", "0x11bed0", "0x322280",
    "0x323bf8", "0x344ee4", "0x3450a8"
}
PRIORITY = [
    "0x11b8f4", "0x11ba24", "0x11d6f4",
    "0x333ee8", "0x333f00", "0x333fec", "0x334004",
    "0x334584", "0x3345c8", "0x344480",
    "0x349aa4", "0x349adc", "0x349b40",
]


def scan(data, candidates):
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    from capstone.arm64 import ARM64_REG_X0, ARM64_REG_W0, ARM64_REG_X1, ARM64_REG_W1
    dis = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    dis.detail = True
    report = []
    for name, pc in candidates:
        start = pc - 0x100
        end = pc + 0x80
        insns = list(dis.disasm(data[start:end], start))
        assert len(insns) == (end - start) // 4, (name, len(insns))
        rows = []
        for ins in insns:
            reads, writes = ins.regs_access()
            rows.append({
                "pc": hex(ins.address),
                "instruction": ins.mnemonic + (" " + ins.op_str if ins.op_str else ""),
                "writes_x0": (ARM64_REG_X0 in writes or ARM64_REG_W0 in writes),
                "writes_x1": (ARM64_REG_X1 in writes or ARM64_REG_W1 in writes),
            })
        bypc = {int(r["pc"],16): r for r in rows}
        site = bypc[pc]
        assert site["instruction"].startswith("ldr x") or site["instruction"].startswith("ldur x"), site
        assert "#0x70" in site["instruction"], site
        prior = [r for r in rows if int(r["pc"],16) < pc]
        after = [r for r in rows if int(r["pc"],16) >= pc]
        # An approximate last register write is not an object/type proof.
        x0_setters = [r for r in prior if r["writes_x0"]]
        x1_setters = [r for r in prior if r["writes_x1"]]
        calls = [r for r in prior if r["instruction"].startswith(("bl ", "blr "))]
        indirect_branches = [
            r for r in after[1:] if r["instruction"].startswith(("blr ", "br "))
        ]
        # A slot load followed by unrelated instructions may be non-call
        # vtable manipulation. Do not infer a virtual method dispatch from
        # the slot-load encoding alone.
        report.append({
            "load_pc": name,
            "category": ("near_indirect_branch_unverified_receiver"
                         if indirect_branches else "no_near_indirect_branch"),
            "following_indirect_branches_within_0x80": indirect_branches,
            "load_instruction": site["instruction"],
            "following_instructions": after[:8],
            "last_prior_x0_writes": x0_setters[-7:],
            "last_prior_x1_writes": x1_setters[-7:],
            "last_prior_calls": calls[-7:],
            "immediate_earlier_original_instructions": prior[-32:],
            "receiver_vptr_observed": False,
            "estimator_eligibility_target_proven": False,
        })
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original_so", type=Path)
    ap.add_argument("--output", type=Path, default=Path("checkpoint290-original-receiver-windows.json"))
    args = ap.parse_args()
    data = args.original_so.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA
    t = json.loads(TRIAGE.read_text())
    assert t["original_elf_sha256"] == SHA
    categories = t["heuristic_categories"]
    all_39 = [pc for row in categories.values() for pc in row]
    assert len(all_39) == 39 and len(set(all_39)) == 39
    assert EXCLUDED_ON_VERIFIED_PATHS <= set(all_39)
    remaining = sorted(set(all_39) - EXCLUDED_ON_VERIFIED_PATHS, key=lambda x: int(x, 16))
    assert len(remaining) == 32
    result = scan(data, [(pc, int(pc,16)) for pc in remaining])
    bypc = {r["load_pc"]: r for r in result}
    assert set(PRIORITY) <= set(bypc)
    output = {
        "checkpoint": 290,
        "original_elf_sha256": SHA,
        "candidate_source": "checkpoint284 original 39-load ABI triage",
        "verified_normal_path_exclusions_from_checkpoints_286_289": sorted(
            EXCLUDED_ON_VERIFIED_PATHS, key=lambda x: int(x,16)
        ),
        "remaining_32_slot_load_windows": result,
        "receiver_identity_inferred_by_vtable_offset_alone": False,
        "real_original_eligibility_production_caller_found": False,
    }
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    categories = {}
    for r in result:
        categories[r["category"]] = categories.get(r["category"], 0) + 1
    print("CHECKPOINT290_SLOT_LOAD_CATEGORIES", json.dumps(categories, sort_keys=True))
    for r in result:
        if r["category"] == "no_near_indirect_branch":
            print("CHECKPOINT290_NONBRANCH_SLOT_LOAD", r["load_pc"],
                  r["load_instruction"])
    for pc in PRIORITY:
        r = bypc[pc]
        print("CHECKPOINT290_CANDIDATE", pc, r["load_instruction"])
        for v in r["immediate_earlier_original_instructions"][-18:]:
            print("  ORIGINAL", v["pc"], v["instruction"])
        for v in r["following_instructions"][:5]:
            print("  AFTER", v["pc"], v["instruction"])
    print("CHECKPOINT290_ORIGINAL_32_SLOT_LOAD_WINDOWS_PASSED",len(result))


if __name__ == "__main__":
    main()
