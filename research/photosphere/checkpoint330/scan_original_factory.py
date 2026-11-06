#!/usr/bin/env python3
"""Checkpoint330 original ELF factory and writer-dispatch provenance survey.

Prints exact original ARM64 of the FOV setup factory (called from
0xf1cfc), nearby direct implementation, and setter/dispatcher calls.
Disassembly only; does NOT assert discovery of the vtable identity.
"""
import argparse
import bisect
import hashlib
import json
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS = [
    ("model_instance_factory", 0x11c86c),
    ("model_postprocessing", 0x11c284),
    ("pair_payload_formatter", 0x347b0c),
    ("indirect_producer_setup", 0xf1cd0),
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("elf", type=Path)
    ap.add_argument("--output", type=Path, default=Path("checkpoint330-model-factory-scan.json"))
    a = ap.parse_args()
    data = a.elf.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA
    with a.elf.open("rb") as fp:
        elf = ELFFile(fp)
        frames = sorted(
            (int(f["initial_location"]), int(f["initial_location"]) + int(f["address_range"]))
            for f in elf.get_dwarf_info().EH_CFI_entries() if isinstance(f, FDE)
        )
    starts = [x[0] for x in frames]
    def owner(pc):
        idx = bisect.bisect_right(starts, pc) - 1
        return frames[idx] if idx >= 0 and pc < frames[idx][1] else None
    dis = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    report = {}
    for name, entry in TARGETS:
        span = owner(entry)
        assert span is not None and span[0] == entry and span[1] - span[0] < 0x4000, (name, span)
        begin, end = span
        original = list(dis.disasm(data[begin:end], begin))
        assert len(original) * 4 == end - begin
        calls = []
        instructions = []
        for i in original:
            item = {"pc": hex(i.address), "op": i.mnemonic, "arg": i.op_str}
            instructions.append(item)
            if i.mnemonic in ("bl", "blr"):
                target = int(i.op_str[1:], 16) if i.op_str.startswith("#0x") else None
                target_span = owner(target) if target is not None else None
                calls.append({
                    **item,
                    "target_fde": [hex(v) for v in target_span] if target_span else None,
                })
        report[name] = {
            "fde": [hex(begin), hex(end)],
            "instruction_count": len(instructions),
            "instructions": instructions,
            "calls": calls,
        }
        print("CHECKPOINT330_FACTORY", name, hex(begin), hex(end), len(instructions), "calls", len(calls))
        if name in ("model_instance_factory", "indirect_producer_setup"):
            for item in instructions:
                print("SOURCE", name, item["pc"], item["op"], item["arg"])
        else:
            for item in calls:
                print("CALL", name, item["pc"], item["op"], item["arg"], item["target_fde"])
    a.output.write_text(json.dumps({
        "checkpoint": 330, "elf_sha256": SHA,
        "original_factory_disassembled": True,
        "original_factory_executed": False,
        "functions": report,
    }, indent=2, sort_keys=True) + "\n")
    print("CHECKPOINT330_FACTORY_SCAN_PASS", len(report))

if __name__ == "__main__":
    main()
