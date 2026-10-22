#!/usr/bin/env python3
"""Verify the ordinary live per-image camera -> rosette source-entry join."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
PROBE = ROOT / "photosphere/checkpoint186/render-camera-intrinsics.py"
spec = importlib.util.spec_from_file_location("camera_probe", PROBE)
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)

EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"


def require(ok: bool, message: str) -> None:
    if not ok:
        raise AssertionError(message)


def main() -> None:
    raw, stream, elf, loads, relocs, digest = module.load_image()
    require(digest == EXPECTED_SHA256, f"unexpected ELF hash {digest}")

    # Successful file processing: decoded image dimensions configure the
    # session's source camera, which is then supplied to AlignmentEstimator.
    record = module.disassemble(raw, loads, 0x11BE38, 0xC4)
    rm = module.instruction_map(record)
    require(rm[0x11BEC0]["operands"] == "x0, [x20, #0x58]", "source camera field changed")
    require(rm[0x11BECC]["operands"] == "w1, w2, [x8, #8]", "decoded dimensions load changed")
    require(rm[0x11BED4]["mnemonic"] == "blr", "source-camera dimension vcall changed")
    require(rm[0x11BED8]["operands"] == "x0, [x20, #0x48]", "estimator field changed")
    require(rm[0x11BEF4]["mnemonic"] == "blr", "estimator AddImage vcall changed")

    # AlignmentEstimator AddImage clones the incoming source camera through
    # its virtual +0x10 and forwards that clone to the per-image child stored
    # at estimator+0x70.
    add_image = module.disassemble(raw, loads, 0x11D570, 0x2A0)
    am = module.instruction_map(add_image)
    require(am[0x11D59C]["operands"] == "x19, x3", "AddImage camera argument changed")
    require(am[0x11D5C0]["operands"] == "x8, [x8, #0x10]", "camera clone slot changed")
    require(am[0x11D5C4]["mnemonic"] == "blr", "camera clone call changed")
    require(am[0x11D5C8]["operands"] == "w8, [x20, #0x88]", "match-width field changed")
    require(am[0x11D794]["operands"] == "x0, [x20, #0x70]", "per-image camera child changed")
    require(am[0x11D798]["operands"] == "x1, x28", "cloned camera no longer passed to child")
    require(am[0x11D7A4]["operands"] == "x8, [x8, #0x60]", "child camera-insert slot changed")

    # The estimator's finalizer +0x50 returns exactly the child at +0x70.
    estimator_vtable = 0x3FDCA0
    require(relocs.get(estimator_vtable + 0x28) == 0x11D570,
            "AlignmentEstimator AddImage vtable slot changed")
    require(relocs.get(estimator_vtable + 0x50) == 0x11EEF4,
            "AlignmentEstimator camera-provider getter slot changed")
    rosette_vtable = 0x40DC10
    require(relocs.get(rosette_vtable + 0x28) == 0x3448D0 and
            relocs.get(rosette_vtable + 0x60) == 0x3450DC,
            "StandardRosette indexed-camera/add slots changed")
    provider_getter = module.disassemble(raw, loads, 0x11EEF4, 8)
    pgm = module.instruction_map(provider_getter)
    require(pgm[0x11EEF4]["operands"] == "x0, [x0, #0x70]",
            "finalizer no longer returns estimator+0x70")

    # Session finalizer uses the per-image child for count/index-zero lookup,
    # configures the index-zero camera as a prototype, then asks the helper
    # to clone that one prototype once per image.
    finalizer = module.disassemble(raw, loads, 0x11B890, 0xE0)
    fm = module.instruction_map(finalizer)
    require(fm[0x11B890]["operands"] == "x0, [x21, #0x48]", "session estimator field changed")
    require(fm[0x11B898]["operands"] == "x8, [x8, #0x50]", "provider getter call changed")
    require(fm[0x11B90C]["operands"] == "w1, wzr", "source image-size index is no longer zero")
    require(fm[0x11B910]["operands"] == "x8, [x8, #0x28]", "thumbnail dimension slot changed")
    require(fm[0x11B94C]["operands"] == "w2, w1, [sp, #0x4c]", "source dimensions changed")
    require(fm[0x11B950]["operands"] == "x8, [x8, #0x70]", "camera dimension-configuration slot changed")
    require(fm[0x11B918]["operands"] == "x0, [x21, #0x48]", "estimator field for prototype lookup changed")
    require(fm[0x11B930]["operands"] == "x8, [x8, #0x28]", "index-zero camera holder lookup changed")
    require(fm[0x11B92C]["operands"] == "w1, wzr", "prototype camera index changed from zero")
    require(fm[0x11B93C]["operands"] == "x8, [x8, #0x10]", "index-zero camera clone slot changed")
    require(fm[0x11B948]["operands"] == "x25, x0", "prototype camera pointer save changed")
    require(fm[0x11B95C]["operands"] == "x0, x25", "helper no longer receives the prototype camera")
    require(fm[0x11B960]["operands"] == "x2, x24", "helper image accessor argument changed")
    require(fm[0x11B964]["operands"] == "#0x3440ec", "rosette helper call changed")

    helper = module.disassemble(raw, loads, 0x3440EC, 0xC4)
    hm = module.instruction_map(helper)
    require(hm[0x344114]["operands"] == "x8, [x8, #0x20]", "source-accessor count slot changed")
    require(hm[0x344168]["operands"] == "x8, [x21]", "prototype vtable load changed")
    require(hm[0x34416C]["operands"] == "x0, x21", "helper no longer clones the same prototype")
    require(hm[0x344170]["operands"] == "x8, [x8, #0x10]", "prototype clone slot changed")
    require(hm[0x344178]["operands"] == "x0, [x22, x23]", "provider result storage changed")
    require(hm[0x3441AC]["operands"] == "#0x343e74", "rosette constructor call changed")

    ctor = module.disassemble(raw, loads, 0x343E74, 0x150)
    cm = module.instruction_map(ctor)
    require(cm[0x343F04]["operands"] == "x8, x9, [x19]", "orientation range input changed")
    require(cm[0x343F34]["operands"] == "x10, x11, [x22, #0x28]",
            "rosette per-camera vector field changed")
    require(cm[0x343F7C]["mnemonic"] == "ldr", "camera pointer copy changed")

    result = {
        "elf_sha256": digest,
        "elf_size_bytes": len(raw),
        "address_space": "ELF virtual addresses; AArch64 little-endian",
        "ordinary_live_source_camera_path": {
            "per_record_processor": "0x11be38",
            "decoded_image_width_height_to_camera": "decoded image descriptor [sp+8]+8 -> source camera session+0x58 vcall +0x70 at 0x11bed4",
            "camera_then_passed_to": "session+0x48 vcall +0x28 at 0x11bef4",
            "alignment_estimator_add_image": "0x11d570",
            "input_camera_clone": "incoming camera argument x3; virtual +0x10 at 0x11d5c4 returns x28",
            "cloned_camera_inserted_into": "estimator child [estimator+0x70], virtual +0x60 at 0x11d7a8 with x1=x28; this is the per-image alignment model path",
            "provider_getter": "AlignmentEstimator vtable +0x50 -> 0x11eef4 -> [estimator+0x70]; finalizer uses this child for count validation and index-zero model lookup",
            "selected_disassembly": {"record": record, "add_image": add_image,
                                     "provider_getter": provider_getter},
        },
        "preview_rosette_construction": {
            "finalizer": "0x11b5f4; helper call at 0x11b964",
            "source_index_zero_dimensions": "thumbnail/image accessor vcall +0x28 at 0x11b914; estimator child is StandardRosette (vptr 0x40dc10), and its +0x28(index=0) returns the first stored camera model; camera-model +0x10 clones that entry at 0x11b938–0x11b940; source-zero dimensions configure this single prototype through +0x70 at 0x11b954",
            "helper": "0x3440ec receives that single configured prototype as x0; count comes from image accessor +0x20; it calls the same prototype's +0x10 once per count item and stores each clone",
            "constructor": "0x343e74; copies model-pointer range to finalizer/helper preview-rosette StandardRosette +0x28",
            "selected_disassembly": {"finalizer": finalizer, "helper": helper, "constructor": ctor},
        },
        "scope_limits": [
            "JPEG-decoded dimensions configure each per-file session camera before AddImage; AddImage clones that camera into the estimator's per-image child for alignment.",
            "The finalizer validates the child count, obtains StandardRosette child index 0's camera model, clones it, applies source index 0 dimensions to that single prototype, and the rosette helper clones the same prototype once per accessor count item into the helper-output StandardRosette +0x28. This does not carry each stored per-image camera clone into the helper-output rosette vector; downstream renderer consumption is unjoined.",
            "FOV is not read from the JPEG in this join; the earlier Init FOV camera initialization remains a separate input.",
            "The mode-2 work-item camera getter has no proved pointer-identity join to the ordinary estimator child or any StandardRosette entry; do not equate those objects from shared virtual slots alone.",
            "This is static data-flow evidence, not runtime proof of specific camera-model dynamic subtypes or exact JPEG-to-index identity beyond the checked shared counts and ordering."
        ],
    }
    output = HERE.with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(output), "elf_sha256": digest,
                      "source_camera_resize": "0x11be38 -> 0x11bed4",
                      "per_image_alignment_model": "0x11d570 -> 0x3450dc",
                      "preview_rosette_model": "index-0 model clone -> source-0 dimensions -> prototype repeated by 0x3440ec; downstream render consumption unjoined"}, indent=2))
    stream.close()


if __name__ == "__main__":
    main()
