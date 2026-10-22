#!/usr/bin/env python3
"""Verify the pinned JPEG-dimensions to restored-camera static join."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).parents[2]
ELF_PATH = ROOT / "native/liblightcycle.so"
EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
JPEG_VTABLE_ADDRESS = 0x40DCF8
JPEG_VTABLE = {
    0x00: 0x346C50,
    0x08: 0x346CD0,
    0x10: 0x345B48,
    0x18: 0x345B98,
    0x20: 0x345FF4,
    0x28: 0x346044,
    0x30: 0x345D60,
    0x38: 0x346010,
    0x40: 0x345ECC,
    0x48: 0x345FB0,
}
CAMERA_CTOR = 0x331344
DIMENSIONS_QUERY = 0x346044
JPEG_HEADER_READER = 0x34753C
RESTORE_SETUP = 0x11A34C


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def load_image():
    raw = ELF_PATH.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == EXPECTED_SHA256, f"unexpected ELF sha256: {digest}")
    stream = ELF_PATH.open("rb")
    elf = ELFFile(stream)
    loads = [
        {"vaddr": s["p_vaddr"], "memsz": s["p_memsz"], "offset": s["p_offset"],
         "filesz": s["p_filesz"], "type": s["p_type"]}
        for s in elf.iter_segments()
    ]
    relocs = {
        r.entry["r_offset"]: r.entry["r_addend"]
        for section in elf.iter_sections()
        if section["sh_type"] == "SHT_RELA"
        for r in section.iter_relocations()
    }
    return raw, stream, elf, loads, relocs, digest


def image_bytes(raw: bytes, loads: list[dict], address: int, size: int) -> bytes:
    for segment in loads:
        if (segment["type"] == "PT_LOAD" and segment["vaddr"] <= address
                and address + size <= segment["vaddr"] + segment["filesz"]):
            offset = segment["offset"] + address - segment["vaddr"]
            return raw[offset:offset + size]
    raise AssertionError(f"unmapped ELF address 0x{address:x}")


def disassemble(raw: bytes, loads: list[dict], start: int, size: int) -> list[dict]:
    engine = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    code = image_bytes(raw, loads, start, size)
    return [
        {"address": f"0x{i.address:x}", "mnemonic": i.mnemonic, "operands": i.op_str}
        for i in engine.disasm(code, start)
    ]


def instruction_map(instructions: list[dict]) -> dict[int, dict]:
    return {int(i["address"], 16): i for i in instructions}


def cstring(raw: bytes, loads: list[dict], address: int) -> str:
    segment = next(s for s in loads if s["type"] == "PT_LOAD" and s["vaddr"] <= address < s["vaddr"] + s["filesz"])
    offset = segment["offset"] + address - segment["vaddr"]
    return raw[offset:raw.find(b"\0", offset)].decode("ascii")


def main() -> None:
    raw, stream, elf, loads, relocs, digest = load_image()
    # RTTI and the complete verified vtable slice identify the accessor class
    # and the two dimension/path slots used in the restore chain.
    require(relocs.get(JPEG_VTABLE_ADDRESS - 8) == 0x40DDB0,
            "JPEG accessor vtable RTTI pointer changed")
    require(cstring(raw, loads, 0x8BEA5) == "N9cityblock8portable21JpegFileImageAccessorE",
            "unexpected RTTI name")
    actual_vtable = {offset: relocs.get(JPEG_VTABLE_ADDRESS + offset) for offset in JPEG_VTABLE}
    require(actual_vtable == JPEG_VTABLE, f"JPEG accessor vtable changed: {actual_vtable}")

    dim_method = disassemble(raw, loads, DIMENSIONS_QUERY, 0x80)
    dim_map = instruction_map(dim_method)
    require(dim_map[0x346044]["mnemonic"] == "sub", "dimension slot entry changed")
    require(any(i["mnemonic"] == "bl" and i["operands"] == "#0x34753c" for i in dim_method),
            "JPEG accessor no longer calls the header dimensions reader")

    path_method = disassemble(raw, loads, 0x345ECC, 0xE4)
    require(any(i["mnemonic"] == "b" and i["operands"] == "#0x3f1e70" for i in path_method),
            "JPEG accessor path-string copy changed")

    header = disassemble(raw, loads, JPEG_HEADER_READER, 0x110)
    header_map = instruction_map(header)
    require(header_map[0x3475f0]["mnemonic"] == "ldr", "JPEG width load moved")
    require(header_map[0x3475fc]["mnemonic"] == "str", "JPEG dimension output store moved")
    require(cstring(raw, loads, 0x4F063) == "cityblock/portable/imaging/portable_jpeg_dimensions.cc",
            "JPEG dimension reader source marker changed")

    restore = disassemble(raw, loads, RESTORE_SETUP, 0x300)
    restore_map = instruction_map(restore)
    require(restore_map[0x11A3CC]["mnemonic"] == "mov" and
            restore_map[0x11A3CC]["operands"] == "w1, wzr",
            "restoration no longer queries source image index 0")
    require(restore_map[0x11A3D4]["mnemonic"] == "ldr" and
            restore_map[0x11A3D4]["operands"] == "x8, [x8, #0x28]",
            "restoration accessor slot changed")
    require(restore_map[0x11A3F0]["mnemonic"] == "bl" and
            restore_map[0x11A3F0]["operands"] == "#0x331344",
            "restoration camera constructor call changed")

    attachment_loop = disassemble(raw, loads, 0x11A420, 0x84)
    loop_calls = [i for i in attachment_loop if i["mnemonic"] == "bl" and i["operands"] == "#0x331344"]
    require(not loop_calls, "camera constructor now occurs in the inspected source-record loop")
    require(any(i["mnemonic"] == "blr" and i["operands"] == "x9" for i in attachment_loop),
            "source-record virtual calls changed")

    render_factory_entry = disassemble(raw, loads, 0x31C618, 0x64)
    render_factory_map = instruction_map(render_factory_entry)
    count_calls = [i for i in render_factory_entry if i["mnemonic"] == "ldr" and
                   i["operands"] == "x8, [x8, #0x18]"]
    require(len(count_calls) == 2, "render factory no longer reads both accessor count slots")
    require(any(i["mnemonic"] == "cmp" and i["operands"] == "w23, w0" for i in render_factory_entry),
            "render factory no longer compares accessor counts")
    require(not any(i["mnemonic"] == "ldr" and i["operands"] == "x8, [x8, #0x28]"
                    for i in render_factory_entry),
            "render factory entry now directly queries accessor dimensions")
    render_camera_branch = disassemble(raw, loads, 0x31C6EC, 0x30)

    # AddExistingSession reaches the restore helper directly.
    jni = disassemble(raw, loads, 0xEE5D4, 0x300)
    require(any(i["mnemonic"] == "bl" and i["operands"] == "#0x11a34c" for i in jni),
            "AddExistingSession no longer reaches the inspected restore helper")

    result = {
        "elf_sha256": digest,
        "elf_size_bytes": len(raw),
        "address_space": "ELF virtual addresses; AArch64 little-endian",
        "jpeg_accessor": {
            "rtti_name_va": "0x8bea5",
            "vtable_address_point": f"0x{JPEG_VTABLE_ADDRESS:x}",
            "slots": {f"+0x{k:x}": f"0x{v:x}" for k, v in actual_vtable.items()},
            "dimensions_query": f"0x{DIMENSIONS_QUERY:x} -> 0x{JPEG_HEADER_READER:x}",
            "path_accessor": f"0x{actual_vtable[0x40]:x}",
            "path_accessor_disassembly": path_method,
        },
        "jpeg_dimensions_reader": {
            "address": f"0x{JPEG_HEADER_READER:x}",
            "source_marker_va": "0x4f063",
            "source_marker": cstring(raw, loads, 0x4F063),
            "selected_disassembly": header,
        },
        "restored_camera_join": {
            "add_existing_session_jni": "0xee5d4",
            "native_restore_setup": f"0x{RESTORE_SETUP:x}",
            "queried_source_index": 0,
            "dimension_query_slot": "+0x28",
            "linear_camera_constructor": f"0x{CAMERA_CTOR:x}",
            "constructor_count_before_path_loop": 1,
            "per_record_camera_constructor_calls": 0,
            "source_record_loop_disassembly": attachment_loop,
            "restore_disassembly": restore,
        },
        "render_factory_entry": {
            "address": "0x31c618",
            "accessor_slots_read": ["+0x18", "+0x18"],
            "behavior": "compares two image-accessor counts before graph construction",
            "jpeg_dimensions_slot_read_in_entry": False,
            "selected_disassembly": render_factory_entry,
            "camera_adapter_branch": render_camera_branch,
        },
        "asserted_scope": "Restoration join verified; ordinary live-render camera replacement remains unresolved.",
    }
    output = Path(__file__).with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(output), "sha256": digest,
                      "jpeg_vtable": result["jpeg_accessor"]["slots"],
                      "camera_join": result["restored_camera_join"]["linear_camera_constructor"]}, indent=2))
    stream.close()


if __name__ == "__main__":
    main()
