#!/usr/bin/env python3
"""Re-run original Q30 downsizer core spans from hash-verified liblightcycle."""
import hashlib
import json
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE, UC_ARCH_ARM64, UC_MODE_ARM, UC_PROT_ALL, Uc
from unicorn.arm64_const import *

ELF_PATH = Path(__file__).parents[2] / "native/liblightcycle.so"
ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
EXPECTED_OUTPUT_SHA256 = {
    "gray_equal_2x2": "1e1c7d274fb94108402560406a5afa7920be805253ba84796715494306b1d1bb",
    "gray_9x3_to_8x2": "29d18b9cd76bce38cfabe0b9c96f878dcc93c9e8e1501d966151010b681aa46c",
    "rgb3_9x3_to_8x2": "127afe0475ff470f1389e2efecd27cd4dbf969ef4d31a080df45aad4b4835b8d",
}
STOP = 0x02FFF000
ALLOC_BASE = 0x03000000
NATIVE_BASE = 0x01000000
STACK_BASE = 0x02000000


def check_elf():
    raw = ELF_PATH.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != ELF_SHA256:
        raise RuntimeError(f"wrong native ELF: {digest}")
    with ELF_PATH.open("rb") as stream:
        elf = ELFFile(stream)
        relocs = {
            relocation.entry["r_offset"]: relocation.entry["r_addend"]
            for section in elf.iter_sections()
            if section["sh_type"] == "SHT_RELA"
            for relocation in section.iter_relocations()
        }
    expected = {0x4148F0: 0x8EF74, 0x4148F8: 0x8EB74}
    if any(relocs.get(address) != value for address, value in expected.items()):
        raise RuntimeError("the expected native forward/inverse gamma LUT relocations changed")
    return raw


def native_machine(raw):
    with ELF_PATH.open("rb") as stream:
        elf = ELFFile(stream)
        segments = [
            {
                "type": segment["p_type"],
                "vaddr": segment["p_vaddr"],
                "memsz": segment["p_memsz"],
                "offset": segment["p_offset"],
                "filesz": segment["p_filesz"],
            }
            for segment in elf.iter_segments()
        ]
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for segment in segments:
        if segment["type"] != "PT_LOAD" or not segment["memsz"]:
            continue
        start = segment["vaddr"] & ~0xFFF
        end = (segment["vaddr"] + segment["memsz"] + 0xFFF) & ~0xFFF
        uc.mem_map(start, end - start, UC_PROT_ALL)
        uc.mem_write(
            segment["vaddr"],
            raw[segment["offset"] : segment["offset"] + segment["filesz"]],
        )
    uc.mem_map(NATIVE_BASE, 0x100000, UC_PROT_ALL)
    uc.mem_map(STACK_BASE, 0x10000, UC_PROT_ALL)
    uc.mem_map(ALLOC_BASE, 0x1000000, UC_PROT_ALL)
    uc.mem_map(STOP, 0x1000, UC_PROT_ALL)
    uc.mem_write(0x4148F0, struct.pack("<Q", 0x8EF74))
    uc.mem_write(0x4148F8, struct.pack("<Q", 0x8EB74))
    allocation = [ALLOC_BASE]
    events = {"malloc": 0, "free": 0, "memset": 0}

    def code_hook(machine, address, _size, _user_data):
        if address == 0x3F1A90:  # native allocator boundary
            size = machine.reg_read(UC_ARM64_REG_X0)
            result = (allocation[0] + 15) & ~15
            allocation[0] = result + size + 16
            machine.reg_write(UC_ARM64_REG_X0, result)
            events["malloc"] += 1
            machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_X30))
        elif address == 0x3F1AA0:  # native deallocator boundary
            events["free"] += 1
            machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_X30))
        elif address == 0x3FBBA0:  # native zero-fill boundary
            destination = machine.reg_read(UC_ARM64_REG_X0)
            value = machine.reg_read(UC_ARM64_REG_X1) & 0xFF
            size = machine.reg_read(UC_ARM64_REG_X2)
            machine.mem_write(destination, bytes([value]) * size)
            machine.reg_write(UC_ARM64_REG_X0, destination)
            events["memset"] += 1
            machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_X30))
        elif address == STOP:
            machine.emu_stop()

    uc.hook_add(UC_HOOK_CODE, code_hook)
    return uc, allocation, events


def set_reg(uc, register, value):
    uc.reg_write(register, value & 0xFFFFFFFFFFFFFFFF)


def run_resize(src_width, src_height, dst_width, dst_height, channels, source):
    raw = check_elf()
    uc, allocation, events = native_machine(raw)
    src_stride = src_width * channels
    dst_stride = dst_width * channels
    source_address = NATIVE_BASE
    destination_address = NATIVE_BASE + 0x20000
    state_address = NATIVE_BASE + 0x40000
    uc.mem_write(source_address, source)
    uc.mem_write(destination_address, bytes([0xA5]) * (dst_stride * dst_height))
    uc.mem_write(state_address, bytes(0x100))

    # Direct call to original state initializer. x0..x7 carry eight arguments;
    # channel count is argument nine, passed in its own 8-byte stack slot.
    sp = STACK_BASE + 0x8000
    set_reg(uc, UC_ARM64_REG_SP, sp)
    uc.mem_write(sp, struct.pack("<I", channels))
    for register, value in (
        (UC_ARM64_REG_X0, state_address),
        (UC_ARM64_REG_X1, src_width),
        (UC_ARM64_REG_X2, src_height),
        (UC_ARM64_REG_X3, src_stride),
        (UC_ARM64_REG_X4, destination_address),
        (UC_ARM64_REG_X5, dst_width),
        (UC_ARM64_REG_X6, dst_height),
        (UC_ARM64_REG_X7, dst_stride),
        (UC_ARM64_REG_X30, STOP),
    ):
        set_reg(uc, register, value)
    uc.emu_start(0x39E5C8, STOP, count=1_000_000)
    state = struct.unpack("<20I", uc.mem_read(state_address, 80))
    if state[0] != src_width or state[1] != src_height or state[7] != channels:
        raise AssertionError(f"native state initialization mismatch: {state!r}")

    # Execute the original per-source-row routine called by FUN_0039e91c.
    for row in range(src_height):
        set_reg(uc, UC_ARM64_REG_SP, sp)
        set_reg(uc, UC_ARM64_REG_X0, state_address)
        set_reg(uc, UC_ARM64_REG_X1, source_address + row * src_stride)
        set_reg(uc, UC_ARM64_REG_X30, STOP)
        uc.emu_start(0x39E718, STOP, count=1_000_000)
    return bytes(uc.mem_read(destination_address, dst_stride * dst_height)), state, events, allocation[0]


def run_wrapper_resize(src_width, src_height, dst_width, dst_height, channels, source):
    raw = check_elf()
    uc, allocation, events = native_machine(raw)
    src_stride = src_width * channels
    dst_stride = dst_width * channels
    source_address = NATIVE_BASE
    destination_address = NATIVE_BASE + 0x20000
    state_address = NATIVE_BASE + 0x40000
    uc.mem_write(source_address, source)
    uc.mem_write(destination_address, bytes([0xA5]) * (dst_stride * dst_height))
    uc.mem_write(state_address, bytes(0x100))

    # Wrapper args 1-8 use x0..x7. Args 9 (destination stride) and 10
    # (channel count) each occupy an 8-byte stack slot under AAPCS64.
    sp = STACK_BASE + 0x8000
    set_reg(uc, UC_ARM64_REG_SP, sp)
    uc.mem_write(sp, struct.pack("<Q", dst_stride) + struct.pack("<Q", channels))
    for register, value in (
        (UC_ARM64_REG_X0, state_address),
        (UC_ARM64_REG_X1, source_address),
        (UC_ARM64_REG_X2, src_width),
        (UC_ARM64_REG_X3, src_height),
        (UC_ARM64_REG_X4, src_stride),
        (UC_ARM64_REG_X5, destination_address),
        (UC_ARM64_REG_X6, dst_width),
        (UC_ARM64_REG_X7, dst_height),
        (UC_ARM64_REG_X30, STOP),
    ):
        set_reg(uc, register, value)
    uc.emu_start(0x39E91C, STOP, count=1_000_000)
    state = struct.unpack("<20I", uc.mem_read(state_address, 80))
    if state[0] != src_width or state[1] != src_height or state[7] != channels:
        raise AssertionError(f"native wrapper state initialization mismatch: {state!r}")
    return bytes(uc.mem_read(destination_address, dst_stride * dst_height)), state, events


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    gray_small = bytes([1, 2, 3, 4])
    gray_small_out, _, _, _ = run_resize(2, 2, 2, 2, 1, gray_small)
    if digest(gray_small_out) != EXPECTED_OUTPUT_SHA256["gray_equal_2x2"]:
        raise AssertionError("native equal-size gray output changed")

    gray_9x3 = bytes((index * 17 + 3) & 0xFF for index in range(9 * 3))
    gray_out, gray_state, gray_events, _ = run_resize(9, 3, 8, 2, 1, gray_9x3)
    if digest(gray_out) != EXPECTED_OUTPUT_SHA256["gray_9x3_to_8x2"]:
        raise AssertionError("native gray resize output changed")

    rgb_9x3 = bytes((index * 17 + 3) & 0xFF for index in range(9 * 3 * 3))
    rgb_out, rgb_state, rgb_events, _ = run_resize(9, 3, 8, 2, 3, rgb_9x3)
    if digest(rgb_out) != EXPECTED_OUTPUT_SHA256["rgb3_9x3_to_8x2"]:
        raise AssertionError("native RGB3 resize output changed")
    separated = []
    for channel in range(3):
        plane = bytes(rgb_9x3[index * 3 + channel] for index in range(9 * 3))
        plane_out, _, _, _ = run_resize(9, 3, 8, 2, 1, plane)
        separated.append(plane_out)
    split_joined = bytes(separated[channel][pixel] for pixel in range(16) for channel in range(3))
    if rgb_out != split_joined:
        raise AssertionError("native 3-channel output differs from three native 1-channel runs")
    rgb_wrapper_out, rgb_wrapper_state, rgb_wrapper_events = run_wrapper_resize(9, 3, 8, 2, 3, rgb_9x3)
    if rgb_wrapper_out != rgb_out:
        raise AssertionError("native 0x39e91c wrapper output differs from direct initializer/row-core path")

    print(
        json.dumps(
            {
                "elf_sha256": ELF_SHA256,
                "execution_boundary": "native wrapper 0x39e91c verified against direct initializer 0x39e5c8 + row routine 0x39e718",
                "gray_equal_2x2": {
                    "source_hex": gray_small.hex(),
                    "output_hex": gray_small_out.hex(),
                    "output_sha256": digest(gray_small_out),
                },
                "gray_9x3_to_8x2": {
                    "source_rule": "source[i] = (i*17+3)&255, row-major, one byte per pixel",
                    "source_hex": gray_9x3.hex(),
                    "output_hex": gray_out.hex(),
                    "output_sha256": digest(gray_out),
                    "state_words": [hex(word) for word in gray_state],
                    "intercepted_boundaries": gray_events,
                },
                "rgb3_9x3_to_8x2": {
                    "source_rule": "source[i] = (i*17+3)&255, row-major interleaved RGB bytes",
                    "source_hex": rgb_9x3.hex(),
                    "output_hex": rgb_out.hex(),
                    "output_sha256": digest(rgb_out),
                    "state_words": [hex(word) for word in rgb_state],
                    "intercepted_boundaries": rgb_events,
                    "split_one_channel_oracle_sha256": digest(split_joined),
                    "matches_three_separate_native_one_channel_runs": True,
                    "wrapper_0x39e91c_output_sha256": digest(rgb_wrapper_out),
                    "wrapper_matches_direct_initializer_and_row_core": True,
                    "wrapper_state_words": [hex(word) for word in rgb_wrapper_state],
                    "wrapper_intercepted_boundaries": rgb_wrapper_events,
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
