#!/usr/bin/env python3
"""Verify FinishCapture output-camera ownership and the mode-2 render branch."""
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


def require(ok: bool, message: str) -> None:
    if not ok:
        raise AssertionError(message)


def pick(rows, *addresses):
    by_address = camera_probe.instruction_map(rows)
    return [by_address[address] for address in addresses]


def main() -> None:
    raw, stream, elf, loads, relocs, digest = camera_probe.load_image()
    require(digest == EXPECTED_SHA256, f"unexpected ELF sha256: {digest}")

    # FinishCapture asks the current capture-mode object for a projection
    # selector, builds its output projection camera, and enqueues that object.
    finish = camera_probe.disassemble(raw, loads, 0x0EE3F4, 0x130)
    finish_map = camera_probe.instruction_map(finish)
    require(finish_map[0x0EE404]["operands"] == "x8, [x8, #0x98]" and
            finish_map[0x0EE408]["mnemonic"] == "blr" and
            finish_map[0x0EE410]["operands"] == "x8, [x8, #0x70]" and
            finish_map[0x0EE414]["mnemonic"] == "blr" and
            finish_map[0x0EE4B8]["operands"] == "#0x1189d8" and
            finish_map[0x0EE4BC]["operands"] == "x19, x0" and
            finish_map[0x0EE500]["operands"] == "x2, x19",
            "FinishCapture projection-factory/result/enqueue-arg2 chain changed")

    # The concrete session-manager +0x18 forwards argument 2 to queue +0x10;
    # the queue item constructor writes that same pointer to work-item +0x20.
    require(relocs.get(0x3FD408 + 0x18) == 0x10F270 and
            relocs.get(0x3FDA60 + 0x10) == 0x118D54,
            "manager/queue enqueue vtable slots changed")
    manager_enqueue = camera_probe.disassemble(raw, loads, 0x10F270, 0x70)
    mm = camera_probe.instruction_map(manager_enqueue)
    require(mm[0x10F294]["operands"] == "x20, x2" and
            mm[0x10F2A8]["operands"] == "x2, x20" and
            mm[0x10F2B4]["operands"] == "x8, [x8, #0x10]",
            "session manager no longer forwards enqueue arg2 to queue +0x10")
    queue_ctor = camera_probe.disassemble(raw, loads, 0x118D54, 0x180)
    qc = camera_probe.instruction_map(queue_ctor)
    require(qc[0x118D80]["operands"] == "x21, x2" and
            qc[0x118E28]["operands"] == "x21, [x23, #0x20]",
            "queue item no longer stores enqueue arg2 at work-item +0x20")

    # The worker loads work-item+0x20 as renderer arg3. The renderer's first
    # +0x10 is on that object; factory arg4 then takes a distinct +0x10 and +0x68.
    worker = camera_probe.disassemble(raw, loads, 0x11976C, 0x410)
    wm = camera_probe.instruction_map(worker)
    require(wm[0x119870]["operands"] == "x22, [x29, #0x20]" and
            wm[0x119B24]["operands"] == "x3, x22" and
            wm[0x119B10]["operands"] == "x2, x29, #0x80",
            "queue worker renderer args changed")
    renderer = camera_probe.disassemble(raw, loads, 0x11A0E8, 0x70)
    rm = camera_probe.instruction_map(renderer)
    require(rm[0x11A124]["operands"] == "x8, [x8, #0x10]" and
            rm[0x11A12C]["mnemonic"] == "blr" and
            rm[0x11A130]["operands"] == "x3, x0" and
            rm[0x11A140]["operands"] == "#0x31c614",
            "renderer arg3 first clone dispatch changed")

    factory = camera_probe.disassemble(raw, loads, 0x31C6C8, 0x80)
    fm = camera_probe.instruction_map(factory)
    require(fm[0x31C6C8]["operands"] == "w8, [x20, #0x34]" and
            fm[0x31C6D0]["operands"] == "#0x31c6ec" and
            fm[0x31C6F4]["operands"] == "x8, [x8, #0x10]" and
            fm[0x31C708]["operands"] == "x8, [x8, #0x68]" and
            fm[0x31C714]["operands"] == "x1, x22" and
            fm[0x31C718]["operands"] == "#0x33f3e0",
            "mode-2 config check or camera/rosette argument index changed")

    # Queue context is the inline object at work-item+0x80. Its +0x34 field is
    # work-item+0xb4; enqueue construction copies the parameter object's +0x88
    # 16-byte lane pair to item+0xb0. The historical checkpoint-180 verified
    # producer value for its second lane is 2 on the Photo Sphere queue path.
    require(qc[0x118E84]["operands"] == "q0, [x22, #0x88]" and
            qc[0x118E98]["operands"] == "q0, [x23, #0xb0]",
            "queue-context lane copy changed")
    queue_argument = camera_probe.instruction_map(camera_probe.disassemble(
        raw, loads, 0x0EE4B8, 0x58))
    builder = camera_probe.disassemble(raw, loads, 0x1188CC, 0x110)
    bm = camera_probe.instruction_map(builder)
    require(bm[0x1189A8]["operands"] == "q0, [x19, #0x88]" and
            queue_argument[0x0EE4B8]["mnemonic"] == "bl",
            "FinishCapture option builder no longer initializes the copied mode lanes")

    # The output-camera selector has its own switch, distinct from factory
    # config+0x34. Record the raw table dispatch; selector provenance from the
    # active capture object remains open.
    projection = camera_probe.disassemble(raw, loads, 0x1189D8, 0xE0)
    pm = camera_probe.instruction_map(projection)
    table = camera_probe.image_bytes(raw, loads, 0x62E27, 6)
    targets = [0x118A0C + byte * 4 for byte in table]
    require(table == bytes.fromhex("0000060c1e00") and
            targets == [0x118A0C, 0x118A0C, 0x118A24, 0x118A3C,
                        0x118A84, 0x118A0C],
            "output-camera selector jump table changed")
    require(pm[0x1189E8]["operands"] == "w8, [x0]" and
            pm[0x1189EC]["operands"] == "w8, #5" and
            pm[0x118A1C]["operands"] == "#0x3305bc" and
            pm[0x118A34]["operands"] == "#0x31b154" and
            pm[0x118A78]["operands"] == "#0x331344" and
            pm[0x118AA0]["operands"] == "#0x330978",
            "output-camera constructors changed")

    result = {
        "elf_sha256": digest,
        "finish_capture": {"entry": "0x0ee3f4", "evidence": pick(
            finish, 0x0EE404, 0x0EE408, 0x0EE410, 0x0EE414,
            0x0EE4B8, 0x0EE4BC, 0x0EE500)},
        "manager_enqueue": {"entry": "0x10f270", "evidence": pick(
            manager_enqueue, 0x10F294, 0x10F2A8, 0x10F2B4)},
        "queue_constructor": {"entry": "0x118d54", "evidence": pick(
            queue_ctor, 0x118D80, 0x118E28, 0x118E84, 0x118E98)},
        "worker": {"entry": "0x11976c", "evidence": pick(
            worker, 0x119870, 0x119B10, 0x119B24)},
        "renderer": {"entry": "0x11a0e8", "evidence": pick(
            renderer, 0x11A124, 0x11A12C, 0x11A130, 0x11A140)},
        "factory_mode2": {"entry": "0x31c6c8", "evidence": pick(
            factory, 0x31C6C8, 0x31C6D0, 0x31C6F4, 0x31C708,
            0x31C714, 0x31C718)},
        "projection_factory": {
            "entry": "0x1189d8", "selector_table_va": "0x62e27",
            "selector_table_bytes": table.hex(),
            "selector_to_case_targets": [hex(t) for t in targets],
            "evidence": pick(projection, 0x1189E8, 0x1189EC, 0x118A1C,
                               0x118A34, 0x118A78, 0x118AA0),
        },
        "mode2_reachability": {
            "config_owner": "work-item+0x80 inline render context",
            "config_plus_0x34_alias": "work-item+0xb4, second 32-bit lane copied from enqueue parameter+0x8c",
            "photosphere_value": 2,
            "evidence": "checkpoint180 mask-dispatch.md reports the Photo Sphere parameter builder seeds queue-entry+0xb4 with 2; this probe rechecks FinishCapture option construction and the queue lane copy",
            "distinction": "factory config mode 2 is not the output-camera selector passed to 0x1189d8",
        },
        "limits": [
            "The active selector returned by the FinishCapture global +0x98/+0x70 chain is not joined to ResetForPhotoSphereCapture's capture ID in this checkpoint.",
            "Therefore the output projection subtype for a specific ordinary Photo Sphere session is not asserted here, even though selector 0 maps to the equirectangular constructor in this factory.",
            "No runtime vptr, real capture context, or rendered pixel was sampled.",
        ],
    }
    output = HERE.with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(output), "elf_sha256": digest,
                      "queue_work_item_0x20": "FinishCapture projection-camera result",
                      "photosphere_factory_config_mode": 2,
                      "projection_selector_value": "not joined to active Photo Sphere session"}, indent=2))
    stream.close()


if __name__ == "__main__":
    main()
