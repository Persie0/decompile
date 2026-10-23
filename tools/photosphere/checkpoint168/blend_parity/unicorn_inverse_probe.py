"""Direct ARM64 differential probe for FUN_0042da60 (research only)."""
from __future__ import annotations
import hashlib, os, random, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import *
from scalar_reference import inverse_upsample_reference

ELF = Path(os.environ.get("LIGHTCYCLE_ELF", str(Path(__file__).parents[1] / "native/liblightcycle.so")))
FUNC = 0x32DA60
IMAGE1, IMAGE2 = 0x60000100, 0x60000200
WRAP1, WRAP2 = 0x60000500, 0x60000600
DATA1, DATA2 = 0x60001000, 0x60002000
STACK, HEAP, SENTINEL = 0x70000000, 0x90000000, 0x80000000

def native(src: list[list[int]], dst_w: int, dst_h: int, phase_last: int = 1, dst_initial=None):
    sh, sw = len(src), len(src[0])
    ss, ds = sw + 3, dst_w + 3
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    uc.mem_map(0, 0x500000)
    uc.mem_map(0x60000000, 0x4000)
    uc.mem_map(STACK, 0x100000)
    uc.mem_map(HEAP, 0x100000)
    uc.mem_map(SENTINEL, 0x1000)
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        for seg in elf.iter_segments():
            if seg["p_type"] == "PT_LOAD" and seg["p_filesz"]:
                uc.mem_write(seg["p_vaddr"], seg.data())
        for relsec in elf.iter_sections():
            if relsec.header["sh_type"] == "SHT_RELA":
                for r in relsec.iter_relocations():
                    if r.entry["r_info_type"] == 1027:  # R_AARCH64_RELATIVE, raw base = 0
                        uc.mem_write(r.entry["r_offset"], struct.pack("<Q", r.entry["r_addend"] & ((1<<64)-1)))
        rel = elf.get_section_by_name(".rela.plt")
        symtab = elf.get_section(rel["sh_link"])
        imports = [symtab.get_symbol(r.entry["r_info_sym"]).name for r in rel.iter_relocations()]

    heap_cursor = HEAP
    def plt_hook(machine, addr, size, _):
        nonlocal heap_cursor
        if not (0x3FBB20 <= addr < 0x3FBB20 + 16 * len(imports)) or (addr - 0x3FBB20) % 16:
            return
        name = imports[(addr - 0x3FBB20) // 16]
        x0, x1, x2 = (machine.reg_read(r) for r in (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2))
        lr = machine.reg_read(UC_ARM64_REG_X30)
        if name in ("malloc", "operator new", "_Znwm", "_Znam"):
            ptr = (heap_cursor + 15) & ~15
            heap_cursor = ptr + max(x0, 16)
            machine.mem_write(ptr, bytes(max(x0, 16)))
            machine.reg_write(UC_ARM64_REG_X0, ptr)
        elif name in ("calloc",):
            ptr = (heap_cursor + 15) & ~15
            n = x0 * x1
            heap_cursor = ptr + max(n, 16)
            machine.mem_write(ptr, bytes(max(n, 16)))
            machine.reg_write(UC_ARM64_REG_X0, ptr)
        elif name in ("free", "operator delete", "_ZdlPv", "_ZdaPv"):
            pass
        elif name == "memcpy":
            machine.mem_write(x0, machine.mem_read(x1, x2))
            machine.reg_write(UC_ARM64_REG_X0, x0)
        elif name == "memmove":
            machine.mem_write(x0, machine.mem_read(x1, x2))
            machine.reg_write(UC_ARM64_REG_X0, x0)
        elif name == "memset":
            machine.mem_write(x0, bytes([x1 & 255]) * x2)
            machine.reg_write(UC_ARM64_REG_X0, x0)
        elif name == "realloc":
            ptr = (heap_cursor + 15) & ~15
            old = machine.mem_read(x0, x1) if x0 and x1 < 0x100000 else b""
            heap_cursor = ptr + max(x1, 16)
            machine.mem_write(ptr, old + bytes(max(0, x1-len(old))))
            machine.reg_write(UC_ARM64_REG_X0, ptr)
        elif name in ("strlen",):
            b = machine.mem_read(x0, 8192)
            machine.reg_write(UC_ARM64_REG_X0, b.find(b"\0"))
        elif name in ("memcmp",):
            a, b = machine.mem_read(x0, x2), machine.mem_read(x1, x2)
            machine.reg_write(UC_ARM64_REG_X0, (a > b) - (a < b))
        elif name in ("abort", "__cxa_throw", "__cxa_rethrow"):
            raise RuntimeError(f"unexpected imported call {name}")
        else:
            # The tested arithmetic path only uses allocation/byte helpers.
            # A no-op import will be visible in the report if encountered.
            pass
        machine.reg_write(UC_ARM64_REG_PC, lr)
    uc.hook_add(UC_HOOK_CODE, plt_hook)

    def descriptor(addr, data, width, height, stride):
        uc.mem_write(addr, struct.pack("<QII4xI", data, width, height, stride*2))
    descriptor(IMAGE1, DATA1, sw, sh, ss)
    descriptor(IMAGE2, DATA2, dst_w, dst_h, ds)
    uc.mem_write(WRAP1 + 8, struct.pack("<Q", IMAGE1))
    uc.mem_write(WRAP2 + 8, struct.pack("<Q", IMAGE2))
    src_raw = bytearray(sh * ss * 2)
    for y, row in enumerate(src):
        for x, v in enumerate(row): struct.pack_into("<h", src_raw, (y*ss+x)*2, v)
    uc.mem_write(DATA1, bytes(src_raw))
    dst_raw = bytearray(dst_h * ds * 2)
    if dst_initial is not None:
        for y, row in enumerate(dst_initial):
            for x, v in enumerate(row): struct.pack_into("<h", dst_raw, (y*ds+x)*2, v)
    uc.mem_write(DATA2, bytes(dst_raw))
    uc.reg_write(UC_ARM64_REG_X0, phase_last)
    uc.reg_write(UC_ARM64_REG_X1, WRAP1)
    uc.reg_write(UC_ARM64_REG_X2, WRAP2)
    uc.reg_write(UC_ARM64_REG_SP, STACK + 0xFF000)
    uc.reg_write(UC_ARM64_REG_X30, SENTINEL)
    uc.reg_write(UC_ARM64_REG_PC, FUNC)
    uc.emu_start(FUNC, SENTINEL, timeout=1_000_000, count=4_000_000)
    raw = uc.mem_read(DATA2, dst_h * ds * 2)
    return [[struct.unpack_from("<h", raw, (y*ds+x)*2)[0] for x in range(dst_w)] for y in range(dst_h)]

def main():
    expected_hash = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    if digest != expected_hash:
        raise SystemExit(f"ELF SHA-256 mismatch: {digest}")
    moderate_rng = random.Random(0x42DA60)
    extreme_rng = random.Random(0x32DA60)
    cases = 0
    extremes = [-32768, -32767, -20000, -1, 0, 1, 20000, 32766, 32767]
    for src_h in range(3, 8):
        for src_w in range(3, 9):
            for values, rng in ((None, moderate_rng), (extremes, extreme_rng)):
                src = [
                    [rng.randint(-1000, 1000) if values is None else rng.choice(values)
                     for _ in range(src_w)]
                    for _ in range(src_h)
                ]
                for dst_w in (2 * src_w - 2, 2 * src_w - 1):
                    for last in (0, 1):
                        got = native(src, dst_w, 2 * src_h - 1, last)
                        want = inverse_upsample_reference(
                            src, dst_w, process_final_interior_row=bool(last)
                        )
                        if got != want:
                            for y, (g_row, w_row) in enumerate(zip(got, want)):
                                if g_row != w_row:
                                    x = next(
                                        x for x, (g, w) in enumerate(zip(g_row, w_row))
                                        if g != w
                                    )
                                    raise AssertionError(
                                        f"mismatch src={src_w}x{src_h} dst={dst_w}x{2*src_h-1} "
                                        f"last={last} at ({x},{y}): native={got[y][x]} scalar={want[y][x]}"
                                    )
                        cases += 1
    print(f"FUN_0042da60 matches independent scalar Q16 phase reference for {cases} cases; sha256={digest}")


if __name__ == "__main__":
    main()
