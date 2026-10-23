#!/usr/bin/env python3
"""Hash-pin and execute the native indexed packed-coordinate accessor."""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parents[2]
ELF = ROOT / "native" / "liblightcycle.so"
SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY, STOP = 0x32A474, 0x700000
CODE_BASE, DATA_BASE, STACK_BASE = 0x300000, 0x500000, 0x600000


def load_binary() -> tuple[bytes, str, list[int], dict[int, tuple[str, str]]]:
    raw = ELF.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"wrong native ELF hash: {digest}")
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        segment = next(
            s for s in elf.iter_segments()
            if s["p_type"] == "PT_LOAD" and s["p_vaddr"] == 0
        )
        text = elf.get_section_by_name(".text")
        if text is None:
            raise SystemExit("missing .text section")
        section_code, section_base = text.data(), text["sh_addr"]
        code = segment.data()[CODE_BASE:CODE_BASE + 0x100000].ljust(0x100000, b"\0")
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    insns = {i.address: (i.mnemonic, i.op_str) for i in md.disasm(section_code, section_base)}
    callers = [
        address for address, (mnemonic, operands) in insns.items()
        if mnemonic == "bl" and operands == f"#{ENTRY:#x}"
    ]
    expected_callers = [0x3238B4, 0x323CC0, 0x324004, 0x324060, 0x329A14, 0x32D060, 0x32D250, 0x32D260]
    if callers != expected_callers:
        raise SystemExit(f"unexpected accessor callers: {[hex(x) for x in callers]}")
    selected = {
        0x32A480: ("sxtw", "x0, w1"),
        0x32A484: ("ldp", "x10, x9, [x8, #0x10]"),
        0x32A48C: ("asr", "x9, x9, #3"),
        0x32A490: ("cmp", "x9, x0"),
        0x32A494: ("b.ls", "#0x32a4c0"),
        0x32A498: ("cbz", "w1, #0x32a4a4"),
        0x32A49C: ("ldr", "x8, [x10, x0, lsl #3]"),
        0x32A4A8: ("add", "x8, x8, #8"),
        0x32A4B0: ("ldr", "x8, [x8]"),
        0x32A4B4: ("ldr", "x0, [x8, #8]"),
        0x32A4BC: ("ret", ""),
    }
    for address, expected in selected.items():
        if insns.get(address) != expected:
            raise SystemExit(f"{address:#x}: expected {expected}, got {insns.get(address)}")
    return code, digest, callers, insns


def pack_pair(x: int, y: int) -> int:
    return ((y & 0xFFFFFFFF) << 32) | (x & 0xFFFFFFFF)


def run_index(code: bytes, index: int, pairs: list[tuple[int, int]]) -> dict:
    mu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    mu.mem_map(CODE_BASE, 0x100000)
    mu.mem_write(CODE_BASE, code)
    mu.mem_map(DATA_BASE, 0x20000)
    mu.mem_map(STACK_BASE, 0x10000)
    mu.mem_map(STOP, 0x1000)

    owner, vector = DATA_BASE + 0x1000, DATA_BASE + 0x2000
    entries = [DATA_BASE + 0x4000 + i * 0x100 for i in range(3)]
    coordinate_nodes = [DATA_BASE + 0x8000 + i * 0x100 for i in range(4)]
    special_entry = DATA_BASE + 0x7000
    mu.mem_write(owner + 8, struct.pack("<Q", special_entry))
    mu.mem_write(owner + 0x10, struct.pack("<Q", vector))
    mu.mem_write(owner + 0x18, struct.pack("<Q", vector + 3 * 8))

    # Index zero comes from the dedicated owner field. Deliberately give the
    # vector's zero slot a different value so the branch is observable.
    all_pairs = [(999, -999), pairs[1], pairs[2], pairs[0]]
    for i, entry in enumerate(entries):
        mu.mem_write(vector + i * 8, struct.pack("<Q", entry))
        node = coordinate_nodes[i]
        mu.mem_write(entry + 8, struct.pack("<Q", node))
        mu.mem_write(node + 8, struct.pack("<Q", pack_pair(*all_pairs[i])))
    mu.mem_write(special_entry + 8, struct.pack("<Q", coordinate_nodes[3]))
    mu.mem_write(coordinate_nodes[3] + 8, struct.pack("<Q", pack_pair(*pairs[0])))

    visited: list[int] = []
    mu.hook_add(UC_HOOK_CODE, lambda _uc, address, _size, _user: visited.append(address))
    for register, value in (
        (UC_ARM64_REG_X0, owner),
        (UC_ARM64_REG_X1, index),
        (UC_ARM64_REG_SP, STACK_BASE + 0x10000),
        (UC_ARM64_REG_X30, STOP),
    ):
        mu.reg_write(register, value)
    mu.emu_start(ENTRY, STOP, count=1000)

    expected = pack_pair(*pairs[index])
    actual = mu.reg_read(UC_ARM64_REG_X0)
    if actual != expected or mu.reg_read(UC_ARM64_REG_PC) != STOP:
        raise AssertionError(f"index {index}: got {actual:#x}, expected {expected:#x}")
    if not visited or any(not ENTRY <= address < 0x32A4C0 for address in visited):
        raise AssertionError(f"index {index}: unexpected control flow {visited}")
    return {
        "index": index,
        "expected_signed_pair": list(pairs[index]),
        "returned_u64_hex": hex(actual),
        "return_pc": hex(mu.reg_read(UC_ARM64_REG_PC)),
        "instructions_executed": len(visited),
    }


def main() -> None:
    code, digest, callers, _insns = load_binary()
    pairs = [(7, -11), (-23, 41), (0x12345678, -2)]
    cases = [run_index(code, i, pairs) for i in range(3)]
    print(json.dumps({
        "native_elf_sha256": digest,
        "entry": hex(ENTRY),
        "direct_callers": [hex(address) for address in callers],
        "case_count": len(cases),
        "all_returned_and_matched": True,
        "observed_contract": "index zero reads the dedicated owner field at +8; a positive index reads the vector at +0x10 using that zero-based index. Each selected entry follows its +8 pointer chain and returns the 64-bit value at the final node +8.",
        "interpretation": "callers split the returned low/high 32-bit words and combine them with region bounds, so treating the pair as signed x/y coordinates is a strong inference; the probe confirms raw pair transport, not a captured Google object graph.",
        "cases": cases,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
