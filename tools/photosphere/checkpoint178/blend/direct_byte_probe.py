"""Bounded direct probe for outer byte reconstruction FUN_0042b438 (research only)."""
from __future__ import annotations
import hashlib, os, random, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import *
from scalar_reference import full_plane_byte_reference

ELF = Path(os.environ.get("LIGHTCYCLE_ELF", str(Path(__file__).parents[1] / "native/liblightcycle.so")))
FUNC = 0x32B438
IMAGE1, IMAGE2 = 0x60000100, 0x60000200
WRAP1, WRAP2 = 0x60000500, 0x60000600
DATA1, DATA2 = 0x60001000, 0x60002000
STACK, HEAP, SENTINEL = 0x70000000, 0x90000000, 0x80000000
HOOKED_IMPORTS = set()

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
        HOOKED_IMPORTS.add(name)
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
            raise RuntimeError(f"unexpected imported call {name}, lr=0x{lr:x}, x0={x0}, x1={x1}, x2={x2}")
        else:
            raise RuntimeError(f"unhandled imported call {name} at 0x{addr:x}, lr=0x{lr:x}, args={x0,x1,x2}")
        machine.reg_write(UC_ARM64_REG_PC, lr)
    uc.hook_add(UC_HOOK_CODE, plt_hook)
    calls = []
    def trace(machine, addr, size, _):
        if addr in (FUNC, 0x325C40, 0x3121BC, 0x327BE0, 0x32D3D8, 0x3A32A0, 0x32BD38, 0x32BD58, 0x32BD90, 0x32BDC4, 0x32BDFC):
            regs = [machine.reg_read(r) for r in (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X4, UC_ARM64_REG_X5, UC_ARM64_REG_X30)]
            calls.append((addr, regs))
    uc.hook_add(UC_HOOK_CODE, trace)

    # The upper pyramid has int16 elements and a byte stride of ss*2. The base
    # plane has byte elements and a byte stride of ds.
    uc.mem_write(IMAGE1, struct.pack("<QII4xII4x", DATA1, sw, sh, ss*2, 0x80000010))
    uc.mem_write(IMAGE2, struct.pack("<QII4xII4x", DATA2, dst_w, dst_h, ds, 0x80000010))
    uc.mem_write(WRAP1 + 8, struct.pack("<Q", IMAGE1))
    uc.mem_write(WRAP2 + 8, struct.pack("<Q", IMAGE2))
    src_raw = bytearray(sh * ss * 2)
    for y, row in enumerate(src):
        for x, v in enumerate(row): struct.pack_into("<h", src_raw, (y*ss+x)*2, v)
        for x in range(sw, ss): struct.pack_into("<h", src_raw, (y*ss+x)*2, 0x2345)
    uc.mem_write(DATA1, bytes(src_raw))
    dst_raw = bytearray(dst_h * ds)
    if dst_initial is not None:
        for y, row in enumerate(dst_initial):
            for x, v in enumerate(row): dst_raw[y*ds+x] = v
    for y in range(dst_h):
        for x in range(dst_w, ds): dst_raw[y*ds+x] = 0x5a
    uc.mem_write(DATA2, bytes(dst_raw))
    uc.reg_write(UC_ARM64_REG_X0, 0x10)
    uc.reg_write(UC_ARM64_REG_X1, WRAP1)
    uc.reg_write(UC_ARM64_REG_X2, WRAP2)
    uc.reg_write(UC_ARM64_REG_SP, STACK + 0xFF000)
    uc.reg_write(UC_ARM64_REG_X30, SENTINEL)
    uc.reg_write(UC_ARM64_REG_PC, FUNC)
    try:
        uc.emu_start(FUNC, SENTINEL, timeout=1_000_000, count=4_000_000)
    except Exception as exc:
        print(f"native exception: {type(exc).__name__}: {exc}")
        print(f"pc=0x{uc.reg_read(UC_ARM64_REG_PC):x}; x0-x5={[hex(uc.reg_read(r)) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5)]}")
        print(f"src descriptor={uc.mem_read(IMAGE1,24).hex()} dst descriptor={uc.mem_read(IMAGE2,24).hex()}")
        print("trace:")
        for addr, regs in calls[-30:]:
            print(f"  0x{addr:x}: {[hex(v) for v in regs]}")
        raise
    raw = uc.mem_read(DATA2, dst_h * ds)
    for y in range(dst_h):
        for x in range(dst_w, ds):
            if raw[y*ds+x] != 0x5a:
                raise AssertionError(f"destination padding was modified at ({x},{y})")
    out = [[raw[y*ds+x] for x in range(dst_w)] for y in range(dst_h)]
    return out, sum(1 for addr, _ in calls if addr == 0x32D3D8)

def main():
    expected_hash = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    if digest != expected_hash: raise SystemExit(f"ELF SHA-256 mismatch: {digest}")
    cases = 0
    total_interior_calls = 0
    extremes_rng = random.Random(0x32BF50)
    edge_values = [-32768, -32767, -30000, -129, -128, -1, 0, 1, 127, 128, 255, 30000, 32766, 32767]
    base_values = [0, 1, 127, 128, 129, 254, 255]
    for sh in range(2, 6):
        for sw in range(2, 6):
            for dw in (2 * sw - 2, 2 * sw - 1):
                for dh in (2 * sh - 2, 2 * sh - 1):
                    scenarios = (
                        ([[((x * 7919 + y * 104729 + sw * 31 + sh * 17) % 65536) - 32768
                           for x in range(sw)] for y in range(sh)], None),
                        ([[extremes_rng.choice(edge_values) for _ in range(sw)] for _ in range(sh)],
                         [[extremes_rng.choice(base_values) for _ in range(dw)] for _ in range(dh)]),
                    )
                    for src, base in scenarios:
                        got, interior_calls = native(src, dw, dh, dst_initial=base)
                        total_interior_calls += interior_calls
                        want = full_plane_byte_reference(src, dw, dh, base=base)
                        if got != want:
                            for y, (grow, wrow) in enumerate(zip(got, want)):
                                for x, (g, w) in enumerate(zip(grow, wrow)):
                                    if g != w:
                                        raise AssertionError(
                                            f"mismatch src={sw}x{sh} dst={dw}x{dh} at ({x},{y}): "
                                            f"native={g} scalar={w}; interior_calls={interior_calls}; src={src}; base={base}; "
                                            f"native_plane={got}; scalar_plane={want}"
                                        )
                        cases += 1
    base_row = [0, 1, 127, 128, 255, 200, 129]
    boundary_rows = {
        0: [0, 1, 127, 0, 0, 0, 0],
        1: [1, 2, 128, 0, 0, 0, 0],
        -127: [0, 1, 127, 0, 0, 0, 0],
        -128: [0, 0, 126, 0, 0, 0, 0],
    }
    for coefficient in (0, 1, -127, -128):
        src = [[coefficient] * 4 for _ in range(3)]
        for dw in (6, 7):
            for dh in (4, 5):
                base = [[base_row[x] for x in range(dw)] for _ in range(dh)]
                got, inner_calls = native(src, dw, dh, dst_initial=base)
                total_interior_calls += inner_calls
                want = full_plane_byte_reference(src, dw, dh, base=base)
                if got != want:
                    raise AssertionError(
                        f"byte rounding/base boundary mismatch coeff={coefficient} dst={dw}x{dh}: "
                        f"native={got}; scalar={want}"
                    )
                if got[0] != boundary_rows[coefficient][:dw]:
                    raise AssertionError(
                        f"byte +0x7f/base-int8 boundary mismatch coeff={coefficient}: "
                        f"native={got[0]}; expected={boundary_rows[coefficient][:dw]}"
                    )
                cases += 1
    print(f"FUN_0042b438 matches full-plane byte scalar reference for {cases} padded-stride cases (dimensions 2..5, both valid extents, signed extremes, signed base bytes); inner byte segment calls observed={total_interior_calls}; sha256={digest}")
    print(f"hooked imports: {', '.join(sorted(HOOKED_IMPORTS))}")

if __name__ == "__main__": main()

