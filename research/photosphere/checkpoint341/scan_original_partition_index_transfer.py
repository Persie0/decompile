#!/usr/bin/env python3
"""Checkpoint341: checksum-pinned ORIGINAL source graph candidate/index provenance.

Static original ARM64 disassembly ONLY; this does not execute the graph
partitioner. Records *all* instructions between 0x3172a4 and 0x317b28,
with a focused per-instruction trace for the missing 0x317574..0x3177c4
triangle-candidate -> pair-record selection boundary. This intentionally
does not invent a mapping or claim an original status transition.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
GRAPH_BEGIN = 0x3172a4
GRAPH_END = 0x317b28
TRANSFER_BEGIN = 0x317574
TRANSFER_END = 0x3177c4
RANGES = {
    "entry_and_graph_setup": (GRAPH_BEGIN, 0x3173c8),
    "numeric_triangle_candidates": (0x3173c8, TRANSFER_BEGIN),
    "unverified_index_transfer": (TRANSFER_BEGIN, TRANSFER_END),
    "maximum_degree_and_pair_winner": (TRANSFER_END, GRAPH_END),
}


def scan(raw: bytes) -> dict:
    decoder = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    rows = []
    calls = []
    for block, (start, stop) in RANGES.items():
        instructions = list(decoder.disasm(raw[start:stop], start))
        assert len(instructions) * 4 == stop - start, (block, len(instructions))
        for inst in instructions:
            row = {
                "pc": hex(inst.address),
                "block": block,
                "mnemonic": inst.mnemonic,
                "operands": inst.op_str,
                "original_opcode_hex": raw[inst.address:inst.address + 4].hex(),
            }
            rows.append(row)
            if inst.mnemonic in ("bl", "blr", "br"):
                calls.append(row)
    assert len(rows) == (GRAPH_END - GRAPH_BEGIN) // 4 == 545
    assert len([r for r in rows if r["block"] == "unverified_index_transfer"]) == (TRANSFER_END - TRANSFER_BEGIN) // 4
    assert rows[0]["pc"] == hex(GRAPH_BEGIN)
    assert rows[-1]["pc"] == hex(GRAPH_END - 4)
    return {
        "checkpoint": 341,
        "original_elf_sha256": SHA256,
        "original_asm_static_only": True,
        "source_original_graph_partition_executed": False,
        "source_original_triangle_to_pair_index_conversion_executed": False,
        "source_original_fov_zero_gate_provenance_verified": False,
        "range": [hex(GRAPH_BEGIN), hex(GRAPH_END)],
        "focus_range": [hex(TRANSFER_BEGIN), hex(TRANSFER_END)],
        "instruction_count": len(rows),
        "call_instructions": calls,
        "instructions": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path, default=Path("checkpoint341-original-source.json"))
    args = parser.parse_args()
    raw = args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA256, "Unexpected liblightcycle.so checksum"
    result = scan(raw)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("CHECKPOINT341_STATIC_SOURCE", result["instruction_count"], "instructions")
    for item in result["call_instructions"]:
        print("CHECKPOINT341_CALL", item["pc"], item["block"], item["mnemonic"], item["operands"])
    for item in result["instructions"]:
        if item["block"] == "unverified_index_transfer":
            print("CHECKPOINT341_TRANSFER", item["pc"], item["mnemonic"], item["operands"])
    print("CHECKPOINT341_STATIC_PASS 545", (TRANSFER_END - TRANSFER_BEGIN) // 4)


if __name__ == "__main__":
    main()
