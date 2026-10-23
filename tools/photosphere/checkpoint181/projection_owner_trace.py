#!/usr/bin/env python3
"""Print the bounded native ownership/projection trace for checkpoint 181."""
from pathlib import Path
import hashlib
import struct

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs

EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ELF = Path("research/native/liblightcycle.so")
BASE = 0x100000  # notes use Ghidra VA; ELF code VA is Ghidra VA - BASE
RANGES = {
    "Photo Sphere reset calls shared reset helper with id 0": (0x1EDC44, 0x1EDC64),
    "shared reset helper passes mode into builder": (0x1ED84C, 0x1ED938),
    "generic reset dispatch forwards mode": (0x20F0FC, 0x20F228),
    "builder factory mode arguments": (0x20F310, 0x20F3D0),
    "session object constructor stores mode/config fields": (0x21A204, 0x21A2F8),
    "candidate mode getter slot target": (0x21BE20, 0x21BE38),
    "FinishCapture global +0x98 then result +0x70": (0x1EE3F4, 0x1EE43C),
    "global current-object reset/clear nearby": (0x1EE51C, 0x1EE548),
}

def main():
    data = ELF.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"ELF pin mismatch: {digest}")
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    print(f"ELF sha256={digest} bytes={len(data)}")
    for name, (start, end) in RANGES.items():
        print(f"\n[{name}] Ghidra 0x{start:08x}..0x{end:08x}")
        for insn in md.disasm(data[start-BASE:end-BASE], start-BASE):
            print(f"  {insn.address+BASE:08x}: {insn.mnemonic:8s} {insn.op_str}")

if __name__ == "__main__":
    main()
