#!/usr/bin/env python3
"""Verify the finalizer -> SessionImpl render pair -> DirectPixelMapper camera path."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
HELPER = ROOT / "photosphere/checkpoint186/render-camera-intrinsics.py"
SPEC = importlib.util.spec_from_file_location("camera_probe", HELPER)
assert SPEC and SPEC.loader
camera_probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(camera_probe)

EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
SESSION_VTABLE = 0x3FDB10
SESSION_RENDER_PAIR = 0x11BC14
QUEUE_WORKER = 0x11976C
RENDERER = 0x11A0E8
FACTORY = 0x31C618
MAPPER_VTABLE = 0x40DA58
ROSETTE_VTABLE = 0x40DC10


def require(ok: bool, message: str) -> None:
    if not ok:
        raise AssertionError(message)


def insns(raw, loads, start, size):
    return camera_probe.disassemble(raw, loads, start, size)


def imap(rows):
    return camera_probe.instruction_map(rows)


def pick(rows, *addresses):
    by_address = imap(rows)
    return [by_address[address] for address in addresses]


def main() -> None:
    raw, stream, elf, loads, relocs, digest = camera_probe.load_image()
    require(digest == EXPECTED_SHA256, f"unexpected ELF sha256: {digest}")

    # The concrete SessionImpl vtable is installed by its constructor and its
    # +0x40 getter builds the two-pointer pair consumed by SessionRendererImpl.
    require(relocs.get(SESSION_VTABLE + 0x40) == SESSION_RENDER_PAIR,
            "SessionImpl +0x40 no longer resolves to its render-pair getter")
    require(any(i["mnemonic"] == "add" and i["operands"] == "x9, x9, #0xb10"
                for i in insns(raw, loads, 0x11A244, 0x40)),
            "SessionImpl constructor vtable address point changed")
    getter = insns(raw, loads, SESSION_RENDER_PAIR, 0xD0)
    gm = imap(getter)
    require(gm[0x11BC58]["operands"] == "x8, [x19, #0x60]" and
            gm[0x11BC70]["operands"] == "x8, [x20, #8]" and
            gm[0x11BC98]["operands"] == "x8, [x20]",
            "SessionImpl render pair no longer returns +0x60 and estimator-derived provider")
    require(gm[0x11BC78]["operands"] == "x9, [x9, #0x50]" and
            gm[0x11BC84]["operands"] == "x8, [x8, #0x10]",
            "first pair member is no longer obtained via estimator getter then clone")

    # Queue worker obtains the session pair from the queued session object and
    # passes it as renderer arg1. The renderer's two pair members become factory
    # arguments 1 and 2 without being swapped.
    queue = insns(raw, loads, QUEUE_WORKER, 0x410)
    qm = imap(queue)
    require(qm[0x119A34]["operands"] == "x0, [x29]" and
            qm[0x119A3C]["operands"] == "x8, [x8, #0x40]" and
            qm[0x119A40]["mnemonic"] == "blr" and
            qm[0x119B1C]["operands"] == "x1, x24",
            "queue worker no longer obtains/passes SessionImpl render pair")
    renderer = insns(raw, loads, RENDERER, 0xC0)
    rm = imap(renderer)
    require(rm[0x11A100]["operands"] == "x21, x26, [x1]" and
            rm[0x11A138]["operands"] == "x1, x21" and
            rm[0x11A13C]["operands"] == "x2, x26" and
            rm[0x11A140]["operands"] == "#0x31c614",
            "renderer no longer forwards pair members to factory args 1 and 2")

    # Mode 2 configures a separate camera-interface object from renderer arg3,
    # while the factory's second pair member is the rosette given to mapper.
    factory = insns(raw, loads, 0x31C6EC, 0x40)
    fm = imap(factory)
    require(fm[0x31C6F4]["operands"] == "x8, [x8, #0x10]" and
            fm[0x31C6F8]["mnemonic"] == "blr" and
            fm[0x31C704]["operands"] == "w1, [x20, #0x38]" and
            fm[0x31C708]["operands"] == "x8, [x8, #0x68]" and
            fm[0x31C710]["operands"] == "x0, x24" and
            fm[0x31C714]["operands"] == "x1, x22" and
            fm[0x31C718]["operands"] == "#0x33f3e0",
            "mode-2 camera interface acquisition/configuration changed")
    require(relocs.get(MAPPER_VTABLE - 8) == 0x40DAD8 and
            relocs.get(ROSETTE_VTABLE - 8) == 0x40DCD0,
            "mapper/rosette RTTI relocation changed")
    require(camera_probe.cstring(raw, loads, 0x8BC5A) ==
            "N9cityblock8portable12_GLOBAL__N_117DirectPixelMapperE" and
            camera_probe.cstring(raw, loads, 0x8BE52) ==
            "N9cityblock8portable12_GLOBAL__N_115StandardRosetteE" and
            relocs.get(MAPPER_VTABLE + 0x10) == 0x33F544 and
            relocs.get(ROSETTE_VTABLE + 0x98) == 0x345798,
            "mapper/rosette RTTI name or projection slot changed")
    mapper_ctor = insns(raw, loads, 0x33F3E0, 0x78)
    cm = imap(mapper_ctor)
    require(cm[0x33F414]["operands"] == "x19, [x0, #0x10]" and
            cm[0x33F41C]["operands"] == "x9, x20, [x0]",
            "DirectPixelMapper field ownership changed")
    forward = insns(raw, loads, 0x33F544, 0xC0)
    project = insns(raw, loads, 0x345798, 0xA0)
    require(any(i["operands"] == "x8, [x8, #0x88]" for i in forward) and
            any(i["operands"] == "x8, [x8, #0x98]" for i in forward),
            "mapper forward path no longer calls camera then rosette projection")
    require(any(i["operands"] == "x8, [x8, #0x80]" for i in project),
            "StandardRosette no longer projects through its indexed camera model")

    # Keep selected machine evidence alongside the narrative report.
    selected = {
        "elf_sha256": digest,
        "address_space": "ELF virtual addresses; AArch64 little-endian",
        "session_impl": {
            "vtable_address_point": hex(SESSION_VTABLE),
            "slot_0x40": hex(relocs[SESSION_VTABLE + 0x40]),
            "render_pair_getter_evidence": pick(
                getter, 0x11BC58, 0x11BC70, 0x11BC78, 0x11BC84, 0x11BC98),
            "pair_contract": {
                "+0x00": "clone returned by SessionImpl+0x48 virtual +0x50 (AlignmentEstimator aligned StandardRosette getter), then virtual +0x10",
                "+0x08": "current SessionImpl+0x60 preview_rosette_ pointer",
            },
        },
        "queue_worker": {"entry": hex(QUEUE_WORKER), "evidence": pick(
            queue, 0x119A34, 0x119A3C, 0x119A40, 0x119B1C)},
        "renderer": {"entry": hex(RENDERER), "evidence": pick(
            renderer, 0x11A100, 0x11A138, 0x11A13C, 0x11A140)},
        "factory_mode2": {"entry": "0x31c6ec", "evidence": pick(
            factory, 0x31C6F4, 0x31C6F8, 0x31C704, 0x31C708,
            0x31C710, 0x31C714, 0x31C718)},
        "direct_pixel_mapper": {
            "rtti": "cityblock::portable::{anonymous}::DirectPixelMapper",
            "vtable_address_point": hex(MAPPER_VTABLE),
            "constructor_evidence": pick(mapper_ctor, 0x33F414, 0x33F41C),
            "forward_projection_evidence_addresses": ["0x33f544 method body", "camera virtual +0x88", "rosette virtual +0x98"],
        },
        "standard_rosette_projection": {
            "rtti": "cityblock::portable::{anonymous}::StandardRosette",
            "vtable_address_point": hex(ROSETTE_VTABLE),
            "indexed_camera_projection_evidence_addresses": ["0x345798 method body", "selected camera virtual +0x80"],
        },
        "limits": [
            "Static AArch64 data-flow and RTTI evidence; no runtime vptr/sample was observed.",
            "The mode-2 camera-interface receiver from work-item+0x20 remains dynamically untyped.",
            "The finalizer's per-entry source camera subtype/FOV is not established by this join.",
        ],
    }
    output = HERE.with_suffix(".json")
    output.write_text(json.dumps(selected, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(output), "elf_sha256": digest,
                      "session_render_pair": hex(SESSION_RENDER_PAIR),
                      "preview_rosette_forwarded": True,
                      "source_camera_subtype": "unresolved"}, indent=2))
    stream.close()


if __name__ == "__main__":
    main()
