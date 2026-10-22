#!/usr/bin/env python3
"""Verify the checkpoint-187 mode-2 camera-interface dispatch chain."""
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
CAMERAS = {
    "LinearCamera": {
        "typeinfo": 0x40D5D0, "name": 0x8B7FB, "vtable": 0x40D540,
        "clone": 0x3315F8, "configure": 0x331690,
    },
    "FisheyeCamera": {
        "typeinfo": 0x40D518, "name": 0x8B7D6, "vtable": 0x40D480,
        "clone": 0x330ACC, "configure": 0x330B40,
    },
    "EquirectCamera": {
        "typeinfo": 0x40D458, "name": 0x8B7B0, "vtable": 0x40D3C8,
        "clone": 0x330638, "configure": 0x330668,
    },
    "RotatedVerticalEquirectCamera": {
        "typeinfo": 0x40CE58, "name": 0x8B37B, "vtable": 0x40CDB8,
        "clone": 0x31B25C, "configure": 0x31B28C,
    },
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    raw, stream, elf, loads, relocs, digest = camera_probe.load_image()
    require(digest == EXPECTED_SHA256, f"unexpected ELF hash {digest}")

    # Queue worker passes its work-item +0x20 as renderer method arg3. The
    # renderer method invokes that object's +0x10 and forwards the result as
    # factory arg4. The first receiver may be a provider/adapter; this probe
    # does not identify its vtable.
    queue = camera_probe.disassemble(raw, loads, 0x11986C, 0x2CC)
    renderer = camera_probe.disassemble(raw, loads, 0x11A0E8, 0x64)
    factory = camera_probe.disassemble(raw, loads, 0x31C6EC, 0x34)
    qmap = camera_probe.instruction_map(queue)
    rmap = camera_probe.instruction_map(renderer)
    fmap = camera_probe.instruction_map(factory)
    require(qmap[0x119870]["operands"] == "x22, [x29, #0x20]" and
            qmap[0x119B24]["operands"] == "x3, x22" and
            qmap[0x119B30]["operands"] == "x8, [x8, #0x10]" and
            qmap[0x119B34]["mnemonic"] == "blr",
            "queue work-item to renderer dispatch changed")
    require(rmap[0x11A108]["operands"] == "x0, x3" and
            rmap[0x11A124]["operands"] == "x8, [x8, #0x10]" and
            rmap[0x11A12C]["mnemonic"] == "blr" and
            rmap[0x11A100]["operands"] == "x21, x26, [x1]" and
            rmap[0x11A130]["operands"] == "x3, x0" and
            rmap[0x11A138]["operands"] == "x1, x21" and
            rmap[0x11A13C]["operands"] == "x2, x26" and
            rmap[0x11A140]["operands"] == "#0x31c614",
            "renderer input +0x10 / factory argument forwarding changed")
    require(fmap[0x31C6F4]["operands"] == "x8, [x8, #0x10]" and
            fmap[0x31C6F8]["mnemonic"] == "blr" and
            fmap[0x31C704]["operands"] == "w1, [x20, #0x38]" and
            fmap[0x31C708]["operands"] == "x8, [x8, #0x68]" and
            fmap[0x31C70C]["mnemonic"] == "blr",
            "mode-2 camera +0x10/configuration dispatch changed")

    camera_evidence = {}
    for name, info in CAMERAS.items():
        require(relocs.get(info["vtable"] - 8) == info["typeinfo"],
                f"{name} vtable RTTI reference changed")
        require(camera_probe.cstring(raw, loads, info["name"]) ==
                f"N9cityblock8portable{len(name)}{name}E",
                f"{name} RTTI string changed")
        require(relocs.get(info["vtable"] + 0x10) == info["clone"],
                f"{name} virtual +0x10 changed")
        require(relocs.get(info["vtable"] + 0x68) == info["configure"],
                f"{name} virtual +0x68 changed")
        clone = camera_probe.disassemble(raw, loads, info["clone"], 0x70)
        configure = camera_probe.disassemble(raw, loads, info["configure"], 0x80)
        # Clone body writes an address point from the same class's table.
        require(any(i["mnemonic"] == "str" and
                    i["operands"].endswith(", [x0]") or
                    i["mnemonic"] == "str" and i["operands"].endswith(", [x19]")
                    for i in clone), f"{name} clone no longer stores an object vptr")
        camera_evidence[name] = {
            "rtti_name": name,
            "vtable_address_point": hex(info["vtable"]),
            "clone_virtual_plus_0x10": hex(info["clone"]),
            "configure_virtual_plus_0x68": hex(info["configure"]),
            "clone_disassembly": clone,
            "configure_disassembly": configure,
        }

    result = {
        "elf_sha256": digest,
        "address_space": "ELF virtual addresses; AArch64 little-endian",
        "queue_to_factory_join": {
            "queue_worker": "0x11976c",
            "work_item_field": "+0x20",
            "renderer_virtual_slot": "+0x10",
            "renderer_method": "0x11a0e8",
            "factory": "0x31c618",
            "separate_pair_from_renderer_arg1": ["factory arg1 (x21)", "factory arg2 (x26)"],
            "factory_mode2_camera_branch": "0x31c6ec",
            "factory_fourth_argument": "renderer arg3's virtual +0x10 result",
            "factory_arg4_dynamic_type": "unresolved by this static work-item/provider chain",
            "configured_width_source": "factory config +0x38",
            "configuration_dispatch": "returned camera object's virtual +0x68",
            "queue_disassembly": queue,
            "renderer_disassembly": renderer,
            "factory_disassembly": factory,
        },
        "verified_camera_model_candidates": camera_evidence,
        "finding": "The queue work-item +0x20 object is renderer arg3. Its virtual +0x10 result becomes render-factory arg4. In mode 2, factory arg4's own virtual +0x10 result is configured through +0x68 and passed to DirectPixelMapper. The first receiver may be an adapter/provider, and its dynamic type is not resolved here. The listed CameraModel classes each implement +0x10 as a same-class heap clone and +0x68 as a model-specific width/configuration operation; these are candidate behaviors for the factory's second dispatch, but this static chain does not identify the exact vtable used at runtime.",
        "scope_limit": "Static AArch64 disassembly and relocation/RTTI checks only. No runtime object sample or complete upstream work-item/provider constructor/type join was established by this probe.",
    }
    output = HERE.with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(output), "sha256": digest,
                      "camera_model_candidates": list(camera_evidence)}, indent=2))
    stream.close()


if __name__ == "__main__":
    main()
