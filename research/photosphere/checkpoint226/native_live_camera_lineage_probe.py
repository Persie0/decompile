#!/usr/bin/env python3
"""Native GCam null-correction camera handoff from fresh Init through AddImage and finalization.

This replays *documented method calls in order* against the pinned original
ARM64 code, not the whole original multithreaded AddImage/Finalizer entry.
Only imported tanf and the probe's allocation/storage services are replaced.
The runtime source-camera correction pointer remains null throughout.
"""
from pathlib import Path
import importlib.util
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "research/photosphere/checkpoint218/native_linear_clone_probe.py"
spec = importlib.util.spec_from_file_location("checkpoint218_camera_probe", SOURCE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def lineage(name, fov_degrees, decoded_width, decoded_height):
    # Original fresh-Init creates a 1600x1200 camera at 0x10f014-0x10f024,
    # then builder and factory clone through virtual +0x10.
    operations = [
        ("clone", []),             # builder virtual clone: 0x10f140
        ("clone", []),             # factory virtual clone: 0x10f3a4
        ("resize", [decoded_width, decoded_height]), # session+0x58 +0x70: 0x11bec0-0x11bed4
        ("clone", []),             # AddImage virtual +0x10: 0x11d5b4-0x11d5c4
    ]
    if decoded_width != 1600:
        operations.append(("width", [1600])) # estimator width-normalization 0x11e148-0x11e158
    operations += [
        ("clone", []),             # StandardRosette camera clone: 0x3450dc
        ("clone", []),             # finalizer copies camera 0 from rosette
        ("resize", [decoded_width, decoded_height]), # resize to first source image dimensions
        ("clone", []),             # accessor rosette helper clones single prototype: 0x344168-0x344188
    ]
    names = [
        "fresh_builder", "builder_clone", "factory_clone", "session_image_resize",
        "estimator_add_image_clone",
    ]
    if decoded_width != 1600:
        names += ["estimator_match_width_1600"]
    names += ["rosette_camera_clone", "finalizer_camera_clone", "finalizer_image_resize",
              "accessor_camera_clone"]
    captured = mod.case(name, fov_degrees, (1600, 1200), operations)
    assert len(captured["states"]) == len(names)
    # The existing checkpoint218 oracle already checks all virtual/native
    # camera methods and saved pointer state after every transition.
    return {
        "name": name, "fov_bits": mod.bits(fov_degrees),
        "decoded_size": [decoded_width, decoded_height],
        "stages": [
            {
                "stage": label, "operation": s["operation"], "args": s["args"],
                "camera_words": s["words"],
                "center_projection": s["projections"][0],
                "quarter_pixel_unprojection": s["unprojections"][2],
            }
            for label, s in zip(names, captured["states"])
        ],
        "tanf_calls": captured["tanf_calls"],
    }

cases = [
    lineage("same_size", 62.0, 1600, 1200),
    lineage("downscaled", 62.0, 1280, 960),
    lineage("phone_4x3", 68.25, 4032, 3024),
    lineage("portrait", 68.25, 3024, 4032),
    lineage("tiny", 95.5, 320, 240),
    lineage("odd_aspect", 57.75, 601, 799),
]
out = {
    "elf_sha256": mod.SHA,
    "source_apk_sha256": "9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47",
    "scope": "Executed original camera ctor/clone/resize/project/unproject instructions in statically recovered fresh-Init, AddImage and finalizer call order. Not original full AddImage entry, camera correction setter, camera factory choice or physical session.",
    "tanf_scope": "Imported tanf is Python math.tan rounded to f32; not an Android Bionic libm comparison",
    "word_fields": ["stored_fov_radians","fx","fy","inv_fx","inv_fy","cx","cy","width","height"],
    "cases": cases,
}
assert len(cases) == 6
assert all(len(c["stages"]) in (9, 10) for c in cases)
print(json.dumps(out, separators=(",", ":")))
