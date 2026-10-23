#!/usr/bin/env python3
"""Verify ordinary Photo Sphere reset through its output selector factory."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HELPER = HERE.parent / "checkpoint186/render-camera-intrinsics.py"
SPEC = importlib.util.spec_from_file_location("camera_probe", HELPER)
assert SPEC and SPEC.loader
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)

EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"


def require(ok: bool, message: str) -> None:
    if not ok:
        raise AssertionError(message)


def selected(raw, loads, start: int, size: int, addresses: list[int]) -> list[dict]:
    rows = probe.instruction_map(probe.disassemble(raw, loads, start, size))
    return [rows[address] for address in addresses]


def type_name(raw, loads, relocs, address_point: int) -> str:
    typeinfo = relocs.get(address_point - 8)
    require(typeinfo is not None, f"no RTTI relocation before vtable 0x{address_point:x}")
    name_va = relocs.get(typeinfo + 8)
    require(name_va is not None, f"no RTTI name relocation for vtable 0x{address_point:x}")
    return probe.cstring(raw, loads, name_va)


def main() -> None:
    raw, stream, elf, loads, relocs, digest = probe.load_image()
    require(digest == EXPECTED_SHA256, f"unexpected ELF sha256: {digest}")
    require(relocs.get(0x412030) == 0x4170D0,
            "active-selector GOT slot no longer relocates to 0x4170d0")
    require(relocs.get(0x412010) == 0x4170C8,
            "selector-provider GOT slot no longer relocates to 0x4170c8")

    # Ordinary ResetForPhotoSphereCapture reaches common reset with mode 0.
    reset_site = probe.instruction_map(probe.disassemble(raw, loads, 0xEDC54, 0x10))
    require(reset_site[0xEDC58]["operands"] == "w0, wzr" and
            reset_site[0xEDC60]["operands"] == "#0xed84c",
            "Photo Sphere reset mode-0 call into common reset changed")

    # Provider global 0x4170c8 is lazily populated by 0xeda20 -> 0x10efd0.
    # That factory writes the SessionManagerImpl vptr before returning it.
    init = selected(raw, loads, 0xEDA4C, 0x70,
                    [0xEDA50, 0xEDA54, 0xEDA58, 0xEDA70, 0xEDA84, 0xEDA88,
                     0xEDA8C, 0xEDA90])
    im = probe.instruction_map(probe.disassemble(raw, loads, 0xEDA4C, 0x70))
    require(im[0xEDA50]["operands"] == "x21, [x21, #0x10]" and
            im[0xEDA54]["operands"] == "x0, [x21]" and
            im[0xEDA58]["operands"] == "x0, #0xeda70" and
            im[0xEDA84]["operands"] == "#0x10efd0" and
            im[0xEDA90]["operands"] == "x8, [x21]",
            "provider global lazy initialization changed")
    provider_ctor = selected(raw, loads, 0x10EFD0, 0x90,
                             [0x10EFF4, 0x10EFF8, 0x10F000, 0x10F008,
                              0x10F020, 0x10F024, 0x10F028, 0x10F038, 0x10F048])
    cm = probe.instruction_map(probe.disassemble(raw, loads, 0x10EFD0, 0x90))
    require(cm[0x10EFF8]["operands"] == "x8, #0x3fd000" and
            cm[0x10F000]["operands"] == "x8, x8, #0x408" and
            cm[0x10F008]["operands"] == "x8, [x0]" and
            cm[0x10F024]["operands"] == "#0x331344" and
            cm[0x10F028]["operands"] == "x22, [x21, #0x10]" and
            cm[0x10F048]["operands"] == "x8, [x21, #8]",
            "SessionManagerImpl provider construction changed")
    provider_name = type_name(raw, loads, relocs, 0x3FD408)
    require(provider_name == "N9cityblock8portable12_GLOBAL__N_118SessionManagerImplE" and
            relocs.get(0x3FD408 + 0x10) == 0x10F0FC,
            "provider vtable RTTI or +0x10 method changed")

    # Common reset's provider +0x10 call returns the object stored at 0x4170d0.
    producer = selected(raw, loads, 0xED864, 0x110,
                        [0xED86C, 0xED874, 0xED88C, 0xED890, 0xED8FC,
                         0xED914, 0xED920, 0xED924, 0xED930, 0xED934, 0xED938])
    pm = probe.instruction_map(probe.disassemble(raw, loads, 0xED864, 0x110))
    require(pm[0xED86C]["operands"] == "x25, [x25, #0x10]" and
            pm[0xED874]["operands"] == "x0, [x25]" and
            pm[0xED88C]["operands"] == "x8, [x8, #0x30]" and
            pm[0xED890]["mnemonic"] == "blr" and
            pm[0xED8FC]["operands"] == "x0, [x25]" and
            pm[0xED920]["operands"] == "x8, [x8, #0x10]" and
            pm[0xED924]["mnemonic"] == "blr" and
            pm[0xED930]["operands"] == "x9, [x9, #0x30]" and
            pm[0xED934]["operands"] == "x0, [x9]" and
            pm[0xED938]["operands"] == "x8, [x9]",
            "provider dispatch or active-selector pointer store changed")

    # SessionManagerImpl::+0x10 branches on the low word of packed mode/width.
    manager = probe.instruction_map(probe.disassemble(raw, loads, 0x10F0FC, 0x150))
    mode_switch = probe.image_bytes(raw, loads, 0x62908, 6)
    require(manager[0x10F134]["operands"] == "x23, x2" and
            manager[0x10F154]["operands"] == "x9, x9, #0x908" and
            manager[0x10F15C]["operands"] == "x10, #0x10f16c" and
            manager[0x10F168]["operands"] == "x10" and
            mode_switch == bytes.fromhex("000a10161a24"),
            "SessionManagerImpl mode switch changed")
    # Mode 0 takes case 0 at 0x10f16c and joins the common builder constructor.
    require(manager[0x10F16C]["mnemonic"] == "mov" and
            manager[0x10F18C]["operands"] == "#0x1109d8" and
            manager[0x10F200]["operands"] == "x5, x0" and
            manager[0x10F210]["operands"] == "x1, x23" and
            manager[0x10F224]["operands"] == "#0x10f310",
            "mode-0 session-builder path changed")

    # CaptureSessionBuilderImpl is constructed with vptr 0x3fd478; its +0x98
    # returns the SessionImpl stored at +0x38.
    builder_factory = selected(raw, loads, 0x10F310, 0x140,
                               [0x10F32C, 0x10F360, 0x10F374, 0x10F36C,
                                0x10F3B8, 0x10F3CC, 0x10F3D0, 0x10F3D8])
    bf = probe.instruction_map(probe.disassemble(raw, loads, 0x10F310, 0x140))
    require(bf[0x10F32C]["operands"] == "w27, w0" and
            bf[0x10F360]["operands"] == "x8, x8, #0x478" and
            bf[0x10F374]["operands"] == "x8, [x19]" and
            bf[0x10F36C]["operands"] == "x26, [sp, #0x30]" and
            bf[0x10F3B8]["operands"] == "x2, sp, #0x30" and
            bf[0x10F3CC]["operands"] == "#0x11a204" and
            bf[0x10F3D8]["operands"] == "x8, [x19, #0x38]",
            "builder vptr/session child construction changed")
    builder_name = type_name(raw, loads, relocs, 0x3FD478)
    require(builder_name == "N9cityblock8portable12_GLOBAL__N_125CaptureSessionBuilderImplE" and
            relocs.get(0x3FD478 + 0x98) == 0x1100FC,
            "builder RTTI or +0x98 child getter changed")
    builder_getter = selected(raw, loads, 0x1100FC, 8, [0x1100FC, 0x110100])
    require(builder_getter[0]["operands"] == "x0, [x0, #0x38]" and
            builder_getter[1]["mnemonic"] == "ret",
            "builder +0x98 no longer returns its SessionImpl child")

    # SessionImpl copies the packed argument through constructor arg x2 into
    # its +8 field. Its verified vtable +0x70 getter returns the low word there.
    session_ctor = selected(raw, loads, 0x11A204, 0x80,
                            [0x11A22C, 0x11A250, 0x11A24C, 0x11A26C])
    sm = probe.instruction_map(probe.disassemble(raw, loads, 0x11A204, 0x80))
    require(sm[0x11A22C]["operands"] == "x19, x2" and
            sm[0x11A250]["operands"] == "x8, [x19]" and
            sm[0x11A26C]["operands"] == "x9, x8, [x0]" and
            relocs.get(0x3FDB10 + 0x70) == 0x11BE20 and
            type_name(raw, loads, relocs, 0x3FDB10) ==
            "N9cityblock8portable12_GLOBAL__N_111SessionImplE",
            "SessionImpl constructor/vtable type changed")
    selector_getter = selected(raw, loads, 0x11BE20, 8, [0x11BE20, 0x11BE24])
    require(selector_getter[0]["operands"] == "w0, [x0, #8]" and
            selector_getter[1]["mnemonic"] == "ret",
            "SessionImpl +0x70 selector getter changed")

    # Reset's helper packs the original capture mode into low 32 bits and 320
    # into the high word. Mode 0 remains 0 when SessionImpl +0x70 reads [x0+8].
    pack = selected(raw, loads, 0x1188B8, 0x14, [0x1188B8, 0x1188BC, 0x1188C0, 0x1188C4, 0x1188C8])
    require(pack[0]["operands"] == "w8, [x0]" and
            pack[1]["operands"] == "x9, #0x14000000000" and
            pack[3]["operands"] == "x0, x8, x9" and
            pack[2]["operands"] == "w1, #1",
            "mode/320 packed argument helper changed")

    finish = selected(raw, loads, 0xEE3F4, 0x130,
                      [0xEE3FC, 0xEE404, 0xEE408, 0xEE40C,
                       0xEE410, 0xEE414, 0xEE428, 0xEE48C, 0xEE4B8])
    fm = probe.instruction_map(probe.disassemble(raw, loads, 0xEE3F4, 0x130))
    require(fm[0xEE404]["operands"] == "x8, [x8, #0x98]" and
            fm[0xEE408]["mnemonic"] == "blr" and
            fm[0xEE410]["operands"] == "x8, [x8, #0x70]" and
            fm[0xEE414]["mnemonic"] == "blr" and
            fm[0xEE428]["operands"] == "w0, [sp, #0xec]" and
            fm[0xEE48C]["operands"] == "x0, sp, #0xec" and
            fm[0xEE4B8]["operands"] == "#0x1189d8",
            "FinishCapture active-selector getter/factory path changed")
    projection_factory = selected(raw, loads, 0x1189D8, 0xE0,
                                  [0x1189E8, 0x118A00, 0x118A08, 0x118A1C])
    proj_map = probe.instruction_map(probe.disassemble(raw, loads, 0x1189D8, 0xE0))
    projection_table = probe.image_bytes(raw, loads, 0x62E27, 6)
    require(proj_map[0x1189E8]["operands"] == "w8, [x0]" and
            proj_map[0x118A00]["operands"] == "w11, [x9, x8]" and
            proj_map[0x118A08]["operands"] == "x10" and
            proj_map[0x118A1C]["operands"] == "#0x3305bc" and
            projection_table[0] == 0,
            "selector-0 output-camera factory branch changed")

    bss = next(section for section in elf.iter_sections() if section.name == ".bss")
    require(bss["sh_addr"] <= 0x4170D0 < bss["sh_addr"] + bss["sh_size"] and
            0x4170D0 not in relocs,
            "active-selector global is no longer zero-initialized BSS")
    session_plus_98 = relocs.get(0x3FDB10 + 0x98)
    session_plus_98_is_executable = any(
        segment["p_type"] == "PT_LOAD" and segment["p_flags"] & 1 and
        segment["p_vaddr"] <= session_plus_98 < segment["p_vaddr"] + segment["p_memsz"]
        for segment in elf.iter_segments())
    require(session_plus_98 == 0x4118B8 and not session_plus_98_is_executable,
            "SessionImpl +0x98 negative candidate unexpectedly became executable")

    result = {
        "elf_sha256": digest,
        "ordinary_reset": {
            "native_entry": "0xedb8c (ResetForPhotoSphereCapture JNI)",
            "common_reset": "0xed84c",
            "mode_argument": 0,
            "evidence": [reset_site[0xEDC58], reset_site[0xEDC60]],
        },
        "provider_global_initialization": {
            "provider_global": "0x4170c8",
            "got_slot": "0x412010",
            "initializer_path": "0xeda20 null-check -> 0x10efd0 construction -> 0xeda90 store",
            "constructed_type": provider_name,
            "vtable_address_point": "0x3fd408",
            "vtable_plus_0x10": "0x10f0fc",
            "evidence": init + provider_ctor,
        },
        "active_selector_producer": {
            "global": "0x4170d0",
            "got_slot": "0x412030",
            "store_site": "0xed938; stores result of provider vcall +0x10 at 0xed924",
            "stored_type": builder_name,
            "builder_vtable_address_point": "0x3fd478",
            "builder_plus_0x98": "0x1100fc -> [builder+0x38] SessionImpl",
            "session_type": "N9cityblock8portable12_GLOBAL__N_111SessionImplE",
            "session_plus_0x70": "0x11be20 -> uint32([session+8])",
            "mode_pack": "0x1188b8 packs mode in low word and 320 in high word; reset mode 0 yields selector value 0",
            "mode0_branch_table_va": "0x62908",
            "mode0_branch_table_bytes": mode_switch.hex(),
            "mode0_branch_target": "0x10f16c",
            "evidence": producer + builder_factory + builder_getter + session_ctor + selector_getter + pack,
        },
        "finish_capture_consumer": {
            "selector_factory": "0x1189d8",
            "selector_argument": "SessionImpl+0x70 result, captured at stack+0xec and passed by address as arg0",
            "selector_value_for_ordinary_reset_path": 0,
            "factory_selector_0_target": "0x118a0c -> LinearCamera constructor 0x3305bc (equirectangular)",
            "factory_table_va": "0x62e27",
            "factory_table_bytes": projection_table.hex(),
            "evidence": finish + projection_factory,
        },
        "conclusion": "The ordinary ResetForPhotoSphereCapture mode-0 path constructs a SessionManagerImpl-backed CaptureSessionBuilderImpl and SessionImpl. FinishCapture's +0x98/+0x70 chain therefore yields selector 0 from SessionImpl+8; projection factory selector 0 enters constructor 0x3305bc (equirectangular).",
        "limits": [
            "This is a static constructor/vtable/data-flow proof for the mode-0 path; no runtime vptr or rendered capture was sampled.",
            "The active receiver is process-global and has observed alternate mode-5 producer input; this does not prove per-capture temporal identity if another path overwrites it before FinishCapture.",
            "SessionImpl+0x98 remains non-executable RTTI/data; it is not part of this chain. The actual +0x98 dispatch is on CaptureSessionBuilderImpl and is backed by its vtable relocation to 0x1100fc.",
            "0xed9c8 is an unrelated string-construction helper and is not used as the provider initializer or active-selector producer.",
        ],
        "negative_checks": {
            "session_impl_plus_0x98": hex(session_plus_98),
            "session_impl_plus_0x98_executable": session_plus_98_is_executable,
            "ed9c8_used_as_provider_factory": False,
        },
    }
    output = HERE / "selector-runtime-provider-join.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "elf_sha256": digest,
                      "provider_type": "SessionManagerImpl",
                      "active_receiver_type": "CaptureSessionBuilderImpl",
                      "ordinary_reset_output_selector": 0,
                      "factory_branch": "0x3305bc equirectangular"}, indent=2))
    stream.close()


if __name__ == "__main__":
    main()
