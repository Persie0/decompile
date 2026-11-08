#!/usr/bin/env python3
"""Checkpoint357: execute original ARM64 provider getter and BOTH real
LinearCamera child pair getters inside the original solver callback window.

Original Google Camera 8.8.225 liblightcycle.so must match SHA256.
Synthetic *fresh null-correction LinearCamera* memory records and pointer
arrays are test supplied, NOT created by original Init / clone constructors.
The original source 0x128b3c..0x128b90, provider getter 0x3448d0,
camera+0x30 method 0x330ebc and camera+0x28 method 0x330eb4 are
executed as actual unmodified ARM64; no model callback RET stubs.
The emulation stops before 0x128d84 and never executes Ceres/residuals.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from unicorn import UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID, Uc
from unicorn.arm64_const import (
    UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X21, UC_ARM64_REG_X22,
    UC_ARM64_REG_X23, UC_ARM64_REG_X24, UC_ARM64_REG_X26, UC_ARM64_REG_X20,
    UC_ARM64_REG_X30, UC_ARM64_REG_S0, UC_ARM64_REG_S1,
)

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
SOURCE = 0x128B3C
STOP = 0x128D84
PROVIDER_VPTR = 0x40DC10
LINEAR_VPTR = 0x40D540
GETTER = 0x3448D0
CENTER_GETTER = 0x330EBC
FOCAL_GETTER = 0x330EB4
PROVIDER_SLOT = PROVIDER_VPTR + 0x28
CENTER_SLOT = LINEAR_VPTR + 0x30
FOCAL_SLOT = LINEAR_VPTR + 0x28
DATA = 0x21600000
PROVIDER = DATA + 0x1000
CAMERAS = DATA + 0x4000
CAMERA_STRIDE = 0x80
CHILD_POINTERS = DATA + 0x9000
PAIR = DATA + 0xB000
SAMPLES = DATA + 0xD000
STACK = DATA + 0x18000
RETURN = DATA + 0x1D000

# From original source checkpoint350; pin the exact caller ABI and branch.
PINS = {
    0x128B3C: ("ldr", "x8, [x24]"),
    0x128B40: ("mov", "x0, x24"),
    0x128B44: ("add", "x19, x26, #0x50"),
    0x128B48: ("add", "x29, x26, #0x68"),
    0x128B4C: ("ldr", "x8, [x8, #0x28]"),
    0x128B50: ("mov", "w1, w23"),
    0x128B54: ("blr", "x8"),
    0x128B58: ("ldr", "x8, [sp, #0x4c8]"),
    0x128B5C: ("mov", "x27, x0"),
    0x128B60: ("ldr", "x9, [x0]"),
    0x128B64: ("add", "x23, x8, x23, lsl #5"),
    0x128B68: ("add", "x22, x8, x22, lsl #5"),
    0x128B6C: ("ldr", "x8, [x9, #0x30]"),
    0x128B70: ("blr", "x8"),
    0x128B74: ("ldr", "x8, [x27]"),
    0x128B78: ("mov", "x0, x27"),
    0x128B7C: ("ldr", "x8, [x8, #0x28]"),
    0x128B80: ("blr", "x8"),
    0x128B84: ("ldr", "w8, [x26, #0x40]"),
    0x128B88: ("add", "x21, x21, x20, lsl #7"),
    0x128B8C: ("cmp", "w8, #9"),
    0x128B90: ("b.ne", "#0x128d84"),
}

# Distinct test-supplied source camera bit patterns, no recomputation.
CAMERA_BITS = [
    {"focal": [0x44fa0000, 0x45004000], "center": [0x4447c000, 0x4415c000]},
    {"focal": [0x3f800000, 0x40000000], "center": [0x00000001, 0x80000000]},
    {"focal": [0x43c00000, 0x44160000], "center": [0x42f00000, 0x43000000]},
    {"focal": [0x42c80000, 0x43bb8000], "center": [0xbf000000, 0x3f000000]},
    {"focal": [0x45f00000, 0x46000000], "center": [0x44d48000, 0x44c38000]},
]
PAIRS = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 1)]

def unpack_q(vm: Uc, p: int) -> int:
    return struct.unpack("<Q", bytes(vm.mem_read(p, 8)))[0]

def original_relocations(path: Path) -> None:
    targets = {
        PROVIDER_SLOT: GETTER, CENTER_SLOT: CENTER_GETTER, FOCAL_SLOT: FOCAL_GETTER,
    }
    found = {}
    with path.open("rb") as f:
        elf = ELFFile(f)
        for s in elf.iter_sections():
            if not isinstance(s, RelocationSection):
                continue
            for r in s.iter_relocations():
                off = int(r["r_offset"])
                if off not in targets:
                    continue
                assert off not in found and r.is_RELA() and int(r["r_info_type"]) == 1027
                found[off] = int(r["r_addend"])
    assert found == targets, ("original source ELF RELATIVE vtable targets", found, targets)

def run(raw: bytes) -> dict:
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    for pc, (op, arg) in PINS.items():
        instructions = list(md.disasm(raw[pc:pc+4], pc))
        assert len(instructions) == 1, (hex(pc), "undecodable")
        actual = (instructions[0].mnemonic, instructions[0].op_str)
        assert actual == (op, arg), (hex(pc), actual, (op, arg))
    vm = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    mapped = ((len(raw) - 0x10000 + 0xFFF) // 0x1000) * 0x1000
    vm.mem_map(0x10000, mapped)
    vm.mem_write(0x10000, raw[0x10000:])
    vm.mem_map(DATA, 0x20000)
    # Original RELATIVE relocation implementation targets are copied
    # into the loaded original ELF's (otherwise unrelocated) vtable.
    for slot, target in (
        (PROVIDER_SLOT, GETTER),
        (CENTER_SLOT, CENTER_GETTER),
        (FOCAL_SLOT, FOCAL_GETTER),
    ):
        vm.mem_write(slot, struct.pack("<Q", target))
    vm.mem_write(PROVIDER, struct.pack("<Q", PROVIDER_VPTR))
    vm.mem_write(PROVIDER + 0x28,
        struct.pack("<QQQ", CHILD_POINTERS,
                    CHILD_POINTERS + len(CAMERA_BITS)*8,
                    CHILD_POINTERS + len(CAMERA_BITS)*8))
    for i, b in enumerate(CAMERA_BITS):
        p = CAMERAS + i*CAMERA_STRIDE
        cam = bytearray(56)
        struct.pack_into("<Q", cam, 0, LINEAR_VPTR)
        struct.pack_into("<I", cam, 8, 0x3f800000)  # test radians
        struct.pack_into("<II", cam, 0x0c, *b["focal"])
        struct.pack_into("<II", cam, 0x1c, *b["center"])
        struct.pack_into("<ii", cam, 0x24, 1600, 1200)
        struct.pack_into("<Q", cam, 0x30, 0)  # null correction
        vm.mem_write(p, bytes(cam))
        vm.mem_write(CHILD_POINTERS + i*8, struct.pack("<Q", p))
    vm.mem_write(SAMPLES, bytes((j*7+11)&255 for j in range(20*32)))
    vm.mem_write(RETURN, bytes.fromhex("c0035fd6"))
    vm.mem_write(STACK+0x4c8, struct.pack("<Q", SAMPLES))
    trace = []
    center_result = []
    focal_result = []
    invalid = []
    def on_code(u, pc, size, _):
        trace.append(pc)
        if pc == 0x128B74:
            center_result.append([u.reg_read(UC_ARM64_REG_S0) & 0xffffffff,
                                  u.reg_read(UC_ARM64_REG_S1) & 0xffffffff])
        if pc == 0x128B84:
            focal_result.append([u.reg_read(UC_ARM64_REG_S0) & 0xffffffff,
                                 u.reg_read(UC_ARM64_REG_S1) & 0xffffffff])
        if pc == STOP:
            u.emu_stop()
    def on_invalid(u,access,address,size,value,_):
        invalid.append([access,hex(address),size,hex(trace[-1] if trace else 0)])
        return False
    vm.hook_add(UC_HOOK_CODE, on_code)
    vm.hook_add(UC_HOOK_MEM_INVALID, on_invalid)
    results = []
    for case_id, (a,b) in enumerate(PAIRS):
        trace.clear()
        center_result.clear()
        focal_result.clear()
        pair = bytearray(128)
        struct.pack_into("<Iii", pair, 0x40, 5, a, b)
        vm.mem_write(PAIR, bytes(pair))
        before = bytes(vm.mem_read(PAIR, 128))
        camera_ptr = CAMERAS + CAMERA_STRIDE*a
        camera_before = bytes(vm.mem_read(camera_ptr, 56))
        provider_before = bytes(vm.mem_read(PROVIDER, 0x40))
        vm.reg_write(UC_ARM64_REG_SP, STACK)
        vm.reg_write(UC_ARM64_REG_X30, RETURN)
        vm.reg_write(UC_ARM64_REG_X24, PROVIDER)
        vm.reg_write(UC_ARM64_REG_X26, PAIR)
        vm.reg_write(UC_ARM64_REG_X21, PAIR)
        vm.reg_write(UC_ARM64_REG_X20, 0)
        vm.reg_write(UC_ARM64_REG_X23, a)
        vm.reg_write(UC_ARM64_REG_X22, b)
        try:
            vm.emu_start(SOURCE, STOP+4, timeout=2_000_000, count=400)
        except Exception:
            print("CHECKPOINT357_NATIVE_DIAGNOSTIC", case_id,
                  "last pcs", [hex(pc) for pc in trace[-36:]], invalid)
            raise
        assert trace[0] == SOURCE and trace[-1] == STOP, (case_id,trace)
        assert trace.count(GETTER)==1 and trace.count(CENTER_GETTER)==1 and trace.count(FOCAL_GETTER)==1, (
            case_id,"must run all THREE genuine original native bodies",trace)
        assert len(center_result) == len(focal_result) == 1
        assert center_result[0] == CAMERA_BITS[a]["center"], (case_id,center_result)
        assert focal_result[0] == CAMERA_BITS[a]["focal"], (case_id,focal_result)
        assert trace.count(0x128B54) == trace.count(0x128B70) == trace.count(0x128B80) == 1
        assert unpack_q(vm, CHILD_POINTERS + a*8) == camera_ptr
        assert bytes(vm.mem_read(PAIR,128)) == before
        assert bytes(vm.mem_read(camera_ptr,56)) == camera_before
        assert bytes(vm.mem_read(PROVIDER,0x40)) == provider_before
        assert not invalid, (case_id, invalid)
        assert vm.reg_read(UC_ARM64_REG_X23) == SAMPLES + a*32
        assert vm.reg_read(UC_ARM64_REG_X22) == SAMPLES + b*32
        results.append({
            "index":case_id,
            "first_image_index":a,
            "second_image_index":b,
            "source_original_provider_getter_pc":hex(GETTER),
            "source_original_child_center_getter_pc":hex(CENTER_GETTER),
            "source_original_child_focal_getter_pc":hex(FOCAL_GETTER),
            "source_original_center_bits":center_result[0],
            "source_original_focal_bits":focal_result[0],
            "source_original_camera_56_bytes_hex":camera_before.hex(),
            "source_original_child_pointer":hex(camera_ptr),
            "source_original_original_pc_hooks_including_stop":len(trace),
            "source_original_original_callback_call_sites_executed":3,
            "source_original_all_three_real_callback_bodies_executed":True,
            "source_original_test_callback_stubs_executed":False,
            "source_original_pair_and_child_bytes_unchanged":True,
        })
    return {
        "checkpoint":357,
        "original_elf_sha256":SHA,
        "original_caller_opcode_pins":len(PINS),
        "original_elf_vtable_relocations":3,
        "original_provenance_scope":"test-supplied null-correction LinearCamera objects and preallocated provider child pointers",
        "original_real_provider_and_two_child_getter_bodies_executed":True,
        "original_real_camera_constructors_or_clone_bodies_executed":False,
        "original_full_solver_or_ceres_executed":False,
        "original_status5_to_0_proven":False,
        "original_pixel_parity_proven":False,
        "cases":results,
    }

def main() -> None:
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    raw=a.elf.read_bytes()
    sha=hashlib.sha256(raw).hexdigest()
    assert sha==SHA, ("source original sha",sha)
    original_relocations(a.elf)
    out=run(raw)
    if a.output:
        a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    else:
        print(json.dumps(out,sort_keys=True,indent=2))
    print("CHECKPOINT357_REAL_NATIVE_PROVIDER_AND_CHILD_GETTERS_PASS",len(PINS),3,len(out["cases"]))

if __name__=="__main__":
    main()
