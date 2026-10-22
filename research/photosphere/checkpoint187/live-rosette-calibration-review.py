#!/usr/bin/env python3
"""Review camera-type and prototype dataflow in checkpoint 187 traces."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
HELPER = ROOT / "photosphere/checkpoint186/render-camera-intrinsics.py"
spec = importlib.util.spec_from_file_location("camera_probe", HELPER)
camera_probe = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(camera_probe)

EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ROSETTE_VTABLE = 0x40DC10


def require(ok: bool, message: str) -> None:
    if not ok:
        raise AssertionError(message)


def main() -> None:
    raw, stream, elf, loads, relocs, digest = camera_probe.load_image()
    require(digest == EXPECTED_SHA256, f"unexpected ELF hash {digest}")
    require(relocs.get(ROSETTE_VTABLE - 8) == 0x40DCD0,
            "StandardRosette RTTI relocation changed")
    require(camera_probe.cstring(raw, loads, 0x8BE52) ==
            "N9cityblock8portable12_GLOBAL__N_115StandardRosetteE",
            "StandardRosette RTTI string changed")
    require(relocs.get(ROSETTE_VTABLE + 0x18) == 0x344818 and
            relocs.get(ROSETTE_VTABLE + 0x28) == 0x3448D0 and
            relocs.get(ROSETTE_VTABLE + 0x60) == 0x3450DC,
            "StandardRosette count/index/add slots changed")

    # Renderer arg1 is a pair, independent from x3. The queue worker supplies
    # x3 from work-item +0x20; renderer invokes exactly x3's +0x10.
    queue = camera_probe.disassemble(raw, loads, 0x11986C, 0x2CC)
    renderer = camera_probe.disassemble(raw, loads, 0x11A0E8, 0x64)
    factory = camera_probe.disassemble(raw, loads, 0x31C6EC, 0x34)
    qm = camera_probe.instruction_map(queue)
    rm = camera_probe.instruction_map(renderer)
    fm = camera_probe.instruction_map(factory)
    require(qm[0x119870]["operands"] == "x22, [x29, #0x20]" and
            qm[0x119B24]["operands"] == "x3, x22" and
            qm[0x119B30]["operands"] == "x8, [x8, #0x10]" and
            qm[0x119B34]["mnemonic"] == "blr",
            "queue work-item+0x20 -> renderer arg3 edge changed")
    require(rm[0x11A100]["operands"] == "x21, x26, [x1]" and
            rm[0x11A108]["operands"] == "x0, x3" and
            rm[0x11A124]["operands"] == "x8, [x8, #0x10]" and
            rm[0x11A12C]["mnemonic"] == "blr" and
            rm[0x11A130]["operands"] == "x3, x0" and
            rm[0x11A138]["operands"] == "x1, x21" and
            rm[0x11A13C]["operands"] == "x2, x26",
            "renderer pair/x3/factory argument flow changed")
    require(fm[0x31C6F4]["operands"] == "x8, [x8, #0x10]" and
            fm[0x31C6F8]["mnemonic"] == "blr" and
            fm[0x31C708]["operands"] == "x8, [x8, #0x68]" and
            fm[0x31C70C]["mnemonic"] == "blr",
            "factory arg4 +0x10 then returned-object +0x68 changed")

    # AlignmentEstimator creates its +0x70 child by cloning +0x80. Copy
    # constructor 0x343e74 writes the StandardRosette vptr.
    estimator_ctor = camera_probe.disassemble(raw, loads, 0x11C86C, 0x268)
    copy_ctor = camera_probe.disassemble(raw, loads, 0x343D24, 0x150)
    rosette_ctor = camera_probe.disassemble(raw, loads, 0x343E74, 0x150)
    em = camera_probe.instruction_map(estimator_ctor)
    cpm = camera_probe.instruction_map(copy_ctor)
    rcm = camera_probe.instruction_map(rosette_ctor)
    require(em[0x11CAB0]["operands"] == "x0, [x19, #0x80]" and
            em[0x11CAB4]["operands"] == "#0x343d24" and
            em[0x11CABC]["operands"] == "x0, [x19, #0x70]" and
            em[0x11CAC0]["operands"] == "x8, [x19, #0x70]" and
            cpm[0x343E2C]["operands"] == "#0x343e74" and
            rcm[0x343EA8]["operands"] == "x8, [x0]",
            "estimator child construction/copy join changed")
    require(relocs.get(0x3FDCA0 + 0x50) == 0x11EEF4,
            "AlignmentEstimator +0x50 getter slot changed")
    getter = camera_probe.disassemble(raw, loads, 0x11EEF4, 8)
    require(getter[0]["operands"] == "x0, [x0, #0x70]",
            "getter no longer returns estimator+0x70")

    # AddImage clones the configured input camera and calls StandardRosette
    # +0x60. That method clones the passed camera and appends it to +0x28.
    add_image = camera_probe.disassemble(raw, loads, 0x11D570, 0x260)
    rosette_add = camera_probe.disassemble(raw, loads, 0x3450DC, 0x130)
    aim = camera_probe.instruction_map(add_image)
    ram = camera_probe.instruction_map(rosette_add)
    require(aim[0x11D59C]["operands"] == "x19, x3" and
            aim[0x11D5C0]["operands"] == "x8, [x8, #0x10]" and
            aim[0x11D5C4]["mnemonic"] == "blr" and
            aim[0x11D794]["operands"] == "x0, [x20, #0x70]" and
            aim[0x11D798]["operands"] == "x1, x28" and
            aim[0x11D7A8]["mnemonic"] == "blr",
            "AlignmentEstimator camera-clone insertion changed")
    require(ram[0x345104]["operands"] == "x8, [x8, #0x10]" and
            ram[0x345108]["mnemonic"] == "blr" and
            ram[0x345110]["operands"] == "x21, x0" and
            ram[0x34511C]["operands"] == "x21, [x25], #8" and
            ram[0x3451BC]["operands"] == "x21, [x25, #-8]",
            "StandardRosette +0x60 no longer clones/stores camera argument")

    # Finalizer retrieves entry 0, clones it, and applies image-0 dimensions.
    # Helper then clones that one prototype N times; it does not index the
    # estimator's StandardRosette inside this loop.
    finalizer = camera_probe.disassemble(raw, loads, 0x11B890, 0xE0)
    helper = camera_probe.disassemble(raw, loads, 0x3440EC, 0xC4)
    hm = camera_probe.instruction_map(helper)
    require(relocs.get(ROSETTE_VTABLE + 0x28) == 0x3448D0,
            "StandardRosette index getter slot changed")
    require(hm[0x344114]["operands"] == "x8, [x8, #0x20]" and
            hm[0x344104]["operands"] == "x21, x0" and
            hm[0x344168]["operands"] == "x8, [x21]" and
            hm[0x344170]["operands"] == "x8, [x8, #0x10]" and
            hm[0x344174]["mnemonic"] == "blr" and
            hm[0x344178]["operands"] == "x0, [x22, x23]" and
            hm[0x344184]["operands"] == "x24, x23" and
            hm[0x344188]["mnemonic"] == "b.ne" and
            hm[0x3441AC]["operands"] == "#0x343e74",
            "preview-rosette helper no longer clones one prototype per image")

    result = {
        "elf_sha256": digest,
        "rosette_type": {
            "rtti": "cityblock::portable::{anonymous}::StandardRosette",
            "vtable_address_point": hex(ROSETTE_VTABLE),
            "alignment_estimator_child": "estimator+0x70 is built through copy constructor 0x343d24 -> StandardRosette constructor 0x343e74; getter +0x50 at 0x11eef4 returns that field",
            "add_image": "AlignmentEstimator +0x60 calls StandardRosette method 0x3450dc, which clones arg1 via camera virtual +0x10 and appends it to the vector at rosette+0x28",
        },
        "renderer_camera_argument": {
            "queue_source": "work-item+0x20 -> renderer arg3",
            "renderer_arg1_pair": "x21/x26 loaded separately from [x1] and forwarded as factory args1/2",
            "first_virtual_plus_0x10": "called on x3 at 0x11a108–0x11a12c; result becomes factory arg4",
            "second_virtual_plus_0x10": "factory arg4 call at 0x31c6ec–0x31c6f8; its result gets +0x68(width)",
            "exact_dynamic_subtype": "unresolved; no candidate vtable identifies either receiver in this chain",
        },
        "finalizer_prototype_semantics": {
            "standard_rosette_child_count": "AlignmentEstimator +0x50 -> +0x70 then StandardRosette +0x18",
            "prototype_selection": "StandardRosette +0x28(index 0) -> camera-model virtual +0x10 clone -> +0x70 dimensions update using image accessor index-0 dimensions",
            "preview_helper": "0x3440ec queries image count, calls the same configured prototype's virtual +0x10 once per item, stores each clone, then constructs another StandardRosette",
            "implication": "this finalizer helper does not fetch estimator-child model i for each image; it repeats clones of one configured index-0 prototype",
        },
        "selected_disassembly": {
            "queue": queue, "renderer": renderer, "factory": factory,
            "estimator_constructor": estimator_ctor, "copy_constructor": copy_ctor,
            "standard_rosette_constructor": rosette_ctor, "add_image": add_image,
            "standard_rosette_add": rosette_add, "finalizer": finalizer, "preview_helper": helper,
        },
    }
    output = HERE.with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(output), "elf_sha256": digest,
                      "standard_rosette_child": "verified by constructor vptr",
                      "mode2_exact_type": "unresolved",
                      "finalizer_helper": "one configured prototype cloned per source item"}, indent=2))
    stream.close()


if __name__ == "__main__":
    main()
