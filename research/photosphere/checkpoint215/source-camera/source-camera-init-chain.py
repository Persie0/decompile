#!/usr/bin/env python3
"""Verify the ordinary live source-camera constructor/calibration chain."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve()
CURRENT_REPO = HERE.parents[4]
WORKSPACE = HERE.parents[5]


def resolve_research_input(relative: str) -> Path:
    """Prefer the current checkout; use decompile189 only as local recovery."""
    current = CURRENT_REPO / relative
    if current.is_file():
        return current
    restored = WORKSPACE / "decompile189" / relative
    if restored.is_file():
        return restored
    raise FileNotFoundError(
        f"Required research input {relative!r} not found under current repo "
        f"{CURRENT_REPO} or local recovery tree {WORKSPACE / 'decompile189'}"
    )


ELF_PATH = resolve_research_input("research/native/liblightcycle.so")
HELPER = resolve_research_input(
    "research/photosphere/checkpoint186/render-camera-intrinsics.py"
)
SPEC = importlib.util.spec_from_file_location("camera_probe", HELPER)
assert SPEC and SPEC.loader
camera_probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(camera_probe)
# The helper's default is relative to its own checkout. Point it at the ELF
# selected above so current-tree evidence takes precedence over local recovery.
camera_probe.ELF_PATH = ELF_PATH

EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
LINEAR_VTABLE = 0x40D540
LINEAR_TYPEINFO = 0x40D5D0


def require(ok: bool, message: str) -> None:
    if not ok:
        raise AssertionError(message)


def pick(rows, *addresses):
    by_address = camera_probe.instruction_map(rows)
    return [by_address[address] for address in addresses]


def run_native_constructor_oracle() -> dict:
    """Execute the original AArch64 constructor in Unicorn, hooking tanf only."""
    import math
    import struct
    from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, UC_PROT_ALL, Uc
    from unicorn.arm64_const import (
        UC_ARM64_REG_PC, UC_ARM64_REG_Q0, UC_ARM64_REG_SP,
        UC_ARM64_REG_W0, UC_ARM64_REG_W1, UC_ARM64_REG_W2, UC_ARM64_REG_X0,
        UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X30,
    )
    from elftools.elf.elffile import ELFFile

    raw = ELF_PATH.read_bytes()
    elf = ELFFile(ELF_PATH.open("rb"))
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for segment in elf.iter_segments():
        if segment["p_type"] != "PT_LOAD" or segment["p_memsz"] == 0:
            continue
        start = segment["p_vaddr"] & ~0xFFF
        end = (segment["p_vaddr"] + segment["p_memsz"] + 0xFFF) & ~0xFFF
        uc.mem_map(start, end - start, UC_PROT_ALL)
        uc.mem_write(segment["p_vaddr"],
                     raw[segment["p_offset"]:segment["p_offset"] + segment["p_filesz"]])
    uc.mem_map(0x500000, 0x1000, UC_PROT_ALL)
    uc.mem_map(0x600000, 0x1000, UC_PROT_ALL)
    uc.mem_map(0x700000, 0x10000, UC_PROT_ALL)
    # 0x415188 is the verified tanf JUMP_SLOT. Point it at a one-call stub.
    uc.mem_write(0x415188, (0x500000).to_bytes(8, "little"))

    def f32_from_q0() -> float:
        bits = uc.reg_read(UC_ARM64_REG_Q0) & 0xFFFFFFFF
        return struct.unpack("<f", bits.to_bytes(4, "little"))[0]

    def hook(machine, address, size, user_data):
        if address == 0x500000:
            result = math.tan(f32_from_q0())
            q0 = int.from_bytes(struct.pack("<f", result) + b"\0" * 12, "little")
            machine.reg_write(UC_ARM64_REG_Q0, q0)
            machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_X30))

    uc.hook_add(UC_HOOK_CODE, hook)
    object_address = 0x600000
    fov_degrees = 62.0
    uc.mem_write(object_address, b"\0" * 0x38)
    uc.reg_write(UC_ARM64_REG_X0, object_address)
    uc.reg_write(UC_ARM64_REG_W1, 1600)
    uc.reg_write(UC_ARM64_REG_W2, 1200)
    uc.reg_write(UC_ARM64_REG_SP, 0x70FFF0)
    uc.reg_write(UC_ARM64_REG_Q0,
                 int.from_bytes(struct.pack("<f", fov_degrees) + b"\0" * 12, "little"))
    uc.reg_write(UC_ARM64_REG_X30, 0x500100)
    uc.emu_start(0x331344, 0x500100, count=300)

    def read_f32(offset: int) -> float:
        return struct.unpack("<f", uc.mem_read(object_address + offset, 4))[0]

    values = {
        "vptr": hex(int.from_bytes(uc.mem_read(object_address, 8), "little")),
        "fov_radians": read_f32(8),
        "fx_fy": [read_f32(0xC), read_f32(0x10)],
        "inverse_focal_xy": [read_f32(0x14), read_f32(0x18)],
        "principal_point": [read_f32(0x1C), read_f32(0x20)],
        "dimensions": list(struct.unpack("<II", uc.mem_read(object_address + 0x24, 8))),
    }
    require(values["vptr"] == hex(LINEAR_VTABLE) and
            values["dimensions"] == [1600, 1200] and
            abs(values["principal_point"][0] - 799.5) < 1e-6 and
            abs(values["principal_point"][1] - 599.5) < 1e-6 and
            abs(values["fx_fy"][0] - values["fx_fy"][1]) < 1e-6,
            f"native constructor oracle returned unexpected object fields: {values}")
    initial_bytes = bytes(uc.mem_read(object_address, 0x38))
    # Vtable entries are RELA placeholders in this file and normally relocated
    # by Android's loader. Patch only the already-verified LinearCamera +0x68
    # entry needed by the native +0x70 resize routine.
    uc.mem_write(LINEAR_VTABLE + 0x68, (0x331690).to_bytes(8, "little"))
    resize_results = []
    for width, height in [(320, 240), (3000, 4000)]:
        uc.mem_write(object_address, initial_bytes)
        uc.reg_write(UC_ARM64_REG_X0, object_address)
        uc.reg_write(UC_ARM64_REG_W1, width)
        uc.reg_write(UC_ARM64_REG_W2, height)
        uc.reg_write(UC_ARM64_REG_SP, 0x70FFF0)
        uc.reg_write(UC_ARM64_REG_X30, 0x500100)
        uc.emu_start(0x3317BC, 0x500100, count=500)
        output_dims = list(struct.unpack("<II", uc.mem_read(object_address + 0x24, 8)))
        output = {
            "requested_dimensions": [width, height],
            "native_dimensions": output_dims,
            "fx_fy": [read_f32(0xC), read_f32(0x10)],
            "principal_point": [read_f32(0x1C), read_f32(0x20)],
        }
        require(output_dims == [width, height] and
                abs(output["principal_point"][0] - (width - 1) * 0.5) < 1e-4 and
                abs(output["principal_point"][1] - (height - 1) * 0.5) < 1e-4,
                f"native dimension-resize oracle returned unexpected fields: {output}")
        ray_address, pixel_address = 0x600100, 0x600200
        uc.mem_write(ray_address, struct.pack("<fff", 0.25, -0.125, -1.0))
        uc.mem_write(pixel_address, b"\0" * 12)
        uc.reg_write(UC_ARM64_REG_X0, object_address)
        uc.reg_write(UC_ARM64_REG_X1, ray_address)
        uc.reg_write(UC_ARM64_REG_X2, pixel_address)
        uc.reg_write(UC_ARM64_REG_SP, 0x70FFF0)
        uc.reg_write(UC_ARM64_REG_X30, 0x500100)
        uc.emu_start(0x331B54, 0x500100, count=300)
        projected_pixel = list(struct.unpack("<ff", uc.mem_read(pixel_address, 8)))
        require(uc.reg_read(UC_ARM64_REG_W0) == 1 and
                abs(projected_pixel[0] - (output["principal_point"][0] + output["fx_fy"][0] * 0.25)) < 1e-3 and
                abs(projected_pixel[1] - (output["principal_point"][1] + output["fx_fy"][1] * 0.125)) < 1e-3,
                f"native off-axis projection oracle changed: {projected_pixel}")
        output["off_axis_ray"] = [0.25, -0.125, -1.0]
        output["native_projected_pixel"] = projected_pixel
        resize_results.append(output)
    return {
        "emulator": "Unicorn AArch64; original instructions 0x331344 -> 0x331118 -> 0x331954, 0x3317bc -> virtual +0x68, and LinearCamera projection 0x331b54 executed",
        "tanf_hook": "only PLT JUMP_SLOT 0x415188 (symbol tanf) replaced with Python math.tan for deterministic execution",
        "inputs": {"fov_degrees": fov_degrees, "width": 1600, "height": 1200},
        "native_object_fields": values,
        "native_per_jpeg_resize_results": resize_results,
        "resize_interpretation": "The per-record AddImage worker passes decoded width and height to camera virtual +0x70. That method configures width through virtual +0x68, scales both focal axes by width ratio, and then sets the requested height and rescales cy by height ratio; therefore arbitrary JPEG aspect ratios are supported.",
        "scope": "Bounded constructor/resize oracle; does not sample a device's actual FOV, lens correction coefficients, or projection pixels.",
    }


def main() -> None:
    raw, stream, elf, loads, relocs, digest = camera_probe.load_image()
    require(digest == EXPECTED_SHA256, f"unexpected ELF sha256: {digest}")

    # Init's live-session builder allocates a LinearCamera, explicitly passes
    # 1600x1200 and the caller FOV, then retains it in builder field +0x10.
    builder = camera_probe.disassemble(raw, loads, 0x10EFD0, 0x90)
    bm = camera_probe.instruction_map(builder)
    require(bm[0x10F014]["operands"] == "s0, s9" and
            bm[0x10F018]["operands"] == "w1, #0x640" and
            bm[0x10F01C]["operands"] == "w2, #0x4b0" and
            bm[0x10F024]["operands"] == "#0x331344" and
            bm[0x10F028]["operands"] == "x22, [x21, #0x10]",
            "live-session builder no longer installs the 1600x1200 FOV camera")

    # Constructor vptr is LinearCamera's RTTI-backed address point; dimensions
    # and focal fields are initialized by the shared linear initializer.
    require(relocs.get(LINEAR_VTABLE - 8) == LINEAR_TYPEINFO and
            relocs.get(LINEAR_VTABLE + 0x10) == 0x3315F8 and
            relocs.get(LINEAR_VTABLE + 0x68) == 0x331690 and
            relocs.get(LINEAR_VTABLE + 0x70) == 0x3317BC and
            relocs.get(LINEAR_VTABLE + 0x80) == 0x331B54 and
            camera_probe.cstring(raw, loads, 0x8B7FB) ==
            "N9cityblock8portable12LinearCameraE",
            "LinearCamera RTTI/vtable contract changed")
    ctor = camera_probe.disassemble(raw, loads, 0x331344, 0x24)
    ctor_map = camera_probe.instruction_map(ctor)
    require(ctor_map[0x331358]["operands"] == "x8, x8, #0x10" and
            ctor_map[0x331360]["operands"] == "x8, [x0]" and
            ctor_map[0x33134C]["operands"] == "xzr, [x0, #0x30]" and
            ctor_map[0x331364]["operands"] == "#0x331118",
            "LinearCamera constructor no longer installs its class vptr and initializer")
    init = camera_probe.disassemble(raw, loads, 0x331118, 0xF0)
    im = camera_probe.instruction_map(init)
    require(im[0x3311DC]["operands"] == "d3, [x8, #0xae0]" and
            im[0x3311E0]["mnemonic"] == "stp" and
            im[0x3311E0]["operands"] == "w21, w20, [x19, #0x24]" and
            im[0x3311FC]["operands"] == "d1, [x22, #0x1c]!" and
            im[0x331200]["operands"] == "s0, [x19, #8]" and
            im[0x331204]["operands"] == "#0x331954",
            "linear initializer FOV/center/focal setup changed")
    focal = camera_probe.disassemble(raw, loads, 0x331954, 0x80)
    fm = camera_probe.instruction_map(focal)
    require(fm[0x331994]["operands"] == "s0, [x19, #0x24]" and
            fm[0x3319A4]["mnemonic"] == "fmul" and
            fm[0x3319A8]["operands"] == "#0x3fbfe0" and
            fm[0x3319AC]["operands"] == "s0, s9, s0" and
            fm[0x3319BC]["mnemonic"] == "stp" and
            fm[0x3319BC]["operands"] == "s0, s0, [x19, #0xc]" and
            fm[0x3319C0]["mnemonic"] == "stp" and
            fm[0x3319C0]["operands"] == "s1, s1, [x19, #0x14]",
            "linear focal computation changed")

    # The other 0x331344 call in restoration uses dimensions parsed from JPEG
    # index 0 plus an explicit saved FOV, a distinct path and not live Init.
    restore = camera_probe.disassemble(raw, loads, 0x11A3CC, 0x30)
    rm = camera_probe.instruction_map(restore)
    require(rm[0x11A3CC]["operands"] == "w1, wzr" and
            rm[0x11A3F0]["operands"] == "#0x331344",
            "restoration baseline no longer selects JPEG source 0")

    result = {
        "elf_sha256": digest,
        "input_paths": {
            "original_elf": str(ELF_PATH),
            "checkpoint186_helper": str(HELPER),
            "selection_policy": "prefer current repository research paths; use sibling decompile189 only for local recovery",
        },
        "address_space": "ELF virtual addresses; AArch64 little-endian",
        "live_builder": {
            "entry": "0x10efd0",
            "meaning": "native live-session builder allocation path reached by the Init JNI setup when the global builder is absent",
            "camera_ctor": "0x331344",
            "dimensions": [1600, 1200],
            "fov_source": "builder constructor input in s0; stored as builder field +0x18",
            "camera_owner_field": "builder +0x10",
            "evidence": pick(builder, 0x10EFF0, 0x10F004, 0x10F014,
                             0x10F018, 0x10F01C, 0x10F024, 0x10F028),
        },
        "camera_type": {
            "rtti": "cityblock::portable::LinearCamera",
            "vtable_address_point": hex(LINEAR_VTABLE),
            "clone_slot_0x10": hex(relocs[LINEAR_VTABLE + 0x10]),
            "width_config_slot_0x68": hex(relocs[LINEAR_VTABLE + 0x68]),
            "dimension_resize_slot_0x70": hex(relocs[LINEAR_VTABLE + 0x70]),
            "project_slot_0x80": hex(relocs[LINEAR_VTABLE + 0x80]),
            "constructor_evidence": pick(ctor, 0x331358, 0x331360, 0x331364),
        },
        "calibration": {
            "fov_units": "degrees at constructor input; converted to radians with a double-precision pi/180 constant then stored as f32",
            "principal_point": "cx=(width-1)/2, cy=(height-1)/2",
            "focal": "fx=fy=(width/2)/tan(fov_radians/2)",
            "inverse_focal_fields": "both are 1/focal",
            "correction_pointer": "null from constructor initialization; correction object is not populated by this init call",
            "initializer_evidence": pick(init, 0x3311DC, 0x3311E0, 0x3311F4,
                                          0x3311FC, 0x331200, 0x331204),
            "focal_evidence": pick(focal, 0x331994, 0x3319A4, 0x3319A8,
                                   0x3319AC, 0x3319B0, 0x3319B8,
                                   0x3319BC, 0x3319C0),
        },
        "distinct_restoration_path": {
            "finding": "AddExistingSession separately asks JPEG accessor dimensions for image index 0 and constructs a linear camera from those dimensions plus saved FOV",
            "evidence": pick(restore, 0x11A3CC, 0x11A3D4, 0x11A3F0),
            "report": "decompile189/research/photosphere/checkpoint186/render-camera-intrinsics.md",
        },
        "port_comparison": {
            "repository": "Persie0/PhotosphereCleanroom",
            "commit": "a8293331434263fc12ce80cb34a62ea6bfc28b54",
            "host_files": [
                "src/projection.rs::google_linear_intrinsics_from_fov",
                "src/camera_models.rs::LinearCamera::resized",
            ],
            "result": "same model, axis focal, center convention, and degree/radian conversion; current host API intentionally requires explicit calibrated FOV",
            "actionable_mismatch_found": False,
            "constraint": "Do not infer a device-specific FOV from JPEG dimensions or from the output-camera factory selector. The live builder supplies FOV; JPEG dimensions only resize the source camera later.",
        },
        "bounded_native_constructor_oracle": run_native_constructor_oracle(),
        "scope_limit": "Static ELF data-flow plus a bounded Unicorn execution of the pinned constructor; no actual device FOV, lens coefficients, runtime capture pointer, or projection pixel comparison. The source path does not prove that every device uses this builder branch or that any capture-specific correction model stays null after initialization.",
    }
    output = HERE.with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(output), "elf_sha256": digest,
                      "live_source_camera": "LinearCamera 1600x1200 + supplied FOV",
                      "actionable_host_mismatch_found": False}, indent=2))
    stream.close()


if __name__ == "__main__":
    main()
