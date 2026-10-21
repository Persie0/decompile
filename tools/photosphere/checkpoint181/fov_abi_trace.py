#!/usr/bin/env python3
"""Hash-guarded AArch64 ABI trace for the legacy reset-FOV path."""
from pathlib import Path
import hashlib

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile

ELF = Path("research/native/liblightcycle.so")
SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
assert hashlib.sha256(ELF.read_bytes()).hexdigest() == SHA256, "unexpected ELF"

with ELF.open("rb") as f:
    elf = ELFFile(f)
    text = elf.get_section_by_name(".text")
    data, base = text.data(), text["sh_addr"]

md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
md.detail = True

def disasm(start, end):
    return list(md.disasm(data[start - base:end - base], start))

def ins(address, mnemonic=None, op_str=None):
    matches = [i for i in disasm(address, address + 4) if i.address == address]
    assert len(matches) == 1, f"missing instruction at {address:#x}"
    i = matches[0]
    if mnemonic is not None:
        assert i.mnemonic == mnemonic, (hex(address), i.mnemonic)
    if op_str is not None:
        assert i.op_str == op_str, (hex(address), i.op_str)
    return i

# Reset JNI wrapper preserves its incoming float in callee-saved s8,
# then restores it into s0 at the call to the common helper.
ins(0xedbb4, "fmov", "s8, s0")
ins(0xedc50, "fmov", "s0, s8")
ins(0xedc60, "bl", "#0xed84c")

# Helper copies incoming s0 to s8, stores it through GOT slot 0x412018,
# then makes the builder vcall with receiver x0 and vtable slot +0x10.
ins(0xed888, "fmov", "s8, s0")
ins(0xed8a0, "str", "s8, [x8]")
ins(0xed8cc, "movi", "d0, #0000000000000000")
ins(0xed8dc, "fmov", "s1, w8")
ins(0xed920, "ldr", "x8, [x8, #0x10]")
ins(0xed924, "blr", "x8")

# Confirm no explicit s8 -> ABI argument-register copy or scalar stack spill
# occurs after the global store and before the indirect builder call.
between = disasm(0xed8a4, 0xed924)
assert not any(i.mnemonic == "fmov" and i.op_str in {f"s{n}, s8" for n in range(8)} for i in between)
assert not any(i.mnemonic in {"str", "stur", "stp"} and "s8" in i.op_str and "[sp" in i.op_str for i in between)

# Init takes/creates the singleton held at GOT 0x412010; reset's +0x10
# vcall loads its receiver from that same singleton slot.
ins(0xeda50, "ldr", "x21, [x21, #0x10]")
ins(0xeda84, "bl", "#0x10efd0")
ins(0xeda90, "str", "x8, [x21]")
ins(0xed874, "ldr", "x0, [x25]")
ins(0xed8fc, "ldr", "x0, [x25]")

print(f"ELF sha256 {SHA256}; size {ELF.stat().st_size}")
for start, end, title in [
    (0xedb8c, 0xedc64, "Reset wrapper: incoming S0 preserved as S8 and forwarded"),
    (0xed84c, 0xed938, "Common helper: BSS scalar store and virtual +0x10 call"),
    (0xeda48, 0xedaa4, "Init: singleton creation/replace path"),
]:
    print(f"\n{title} [{start:#x}..{end:#x})")
    for i in disasm(start, end):
        print(f"{i.address:08x}: {i.mnemonic:8} {i.op_str}")
