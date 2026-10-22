#!/usr/bin/env python3
"""Independent harness review: count native entries and verify corpus outcomes."""
from __future__ import annotations

import importlib.util
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve()
spec = importlib.util.spec_from_file_location("native_builder_probe", HERE.parent / "native_builder_probe.py")
probe = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(probe)

CORPUS = HERE.parent / "native-builder-cases.json"
CASES = [(3, 3, 2), (4, 4, 2), (5, 4, 2), (9, 7, 2),
         (10, 8, 3), (17, 16, 3), (18, 17, 4), (33, 34, 4), (34, 33, 4)]
ORIGINAL_UC = probe.Uc
RUNS: list[dict] = []


class CountingUc:
    def __init__(self, *args, **kwargs):
        self.inner = ORIGINAL_UC(*args, **kwargs)
        self.instruction_counts: Counter[int] = Counter()
        self.emu_calls: list[dict] = []

    def __getattr__(self, name):
        return getattr(self.inner, name)

    def hook_add(self, hook_type, callback, *args, **kwargs):
        if hook_type == probe.UC_HOOK_CODE:
            def counted(uc, address, size, user_data):
                self.instruction_counts[address] += 1
                return callback(uc, address, size, user_data)
            return self.inner.hook_add(hook_type, counted, *args, **kwargs)
        return self.inner.hook_add(hook_type, callback, *args, **kwargs)

    def emu_start(self, begin, until, *args, **kwargs):
        entry = {"begin": begin, "until": until}
        before = self.instruction_counts.copy()
        try:
            result = self.inner.emu_start(begin, until, *args, **kwargs)
            entry["pc_after"] = self.inner.reg_read(probe.UC_ARM64_REG_PC)
            entry["returned"] = True
            return result
        except Exception as exc:
            entry["pc_after"] = self.inner.reg_read(probe.UC_ARM64_REG_PC)
            entry["returned"] = False
            entry["error"] = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            entry["instruction_counts"] = {
                hex(address): count - before[address]
                for address, count in self.instruction_counts.items()
                if count - before[address]
            }
            self.emu_calls.append(entry)


def main() -> None:
    probe.Uc = CountingUc
    corpus = json.loads(CORPUS.read_text())
    assert corpus["elf_sha256"] == probe.SHA
    assert len(corpus["cases"]) == len(CASES)
    records = []
    for (w, h, levels), fixture in zip(CASES, corpus["cases"], strict=True):
        RUNS.clear()
        # Capture the wrapper created by the imported harness without changing
        # its native execution or its result descriptor readback.
        orig_init = CountingUc.__init__
        created = []
        def init_capture(self, *args, **kwargs):
            orig_init(self, *args, **kwargs)
            created.append(self)
        CountingUc.__init__ = init_capture
        result = probe.run(w, h, levels)
        CountingUc.__init__ = orig_init
        assert result["error"] is None, result["registers_on_error"]
        assert result["bad_memory"] == [], result["bad_memory"]
        assert result["component_direct"] and not result["component_direct"].get("error")
        assert fixture["all_generated_planes_match_direct_native_component_join"]
        assert fixture["base_residual_matches_direct_native_join"]
        assert len(created) == 1
        emus = created[0].emu_calls
        assert emus and emus[0]["begin"] == probe.BUILDER
        assert emus[0]["until"] == probe.RET and emus[0]["returned"]
        assert emus[0]["pc_after"] == probe.RET, emus[0]

        counts = Counter({int(addr, 16): count for addr, count in emus[0]["instruction_counts"].items()})
        expected = {
            probe.BUILDER: 1,
            0x329D24: 1,
            0x3A3A8C: 1,
            0x3A3D48: 1,
            0x325E50: 1,
            0x3A3B48: max(levels - 2, 0),
            0x3A4740: max(levels - 2, 0),
            0x3269AC: max(levels - 2, 0),
        }
        observed = {hex(addr): counts[addr] for addr in expected}
        for addr, amount in expected.items():
            assert counts[addr] == amount, (w, h, levels, hex(addr), counts[addr], amount)
        # The harness's post-builder differential runs also construct native
        # temporary image/view wrappers. Account for all constructor hooks
        # against the support log, while keeping main-builder and differential
        # instruction counts separate.
        image_hook_total = sum(
            int(entry["instruction_counts"].get(hex(probe.IMAGE), 0))
            for entry in emus
        )
        image_scaffold_total = sum(
            item["kind"] == "image_constructor_alloc_only"
            for item in result["scaffolding_calls"]
        )
        assert image_hook_total == image_scaffold_total, (
            w, h, levels, image_hook_total, image_scaffold_total
        )
        records.append({
            "source_size": [w, h], "levels": levels,
            "builder_pc_returned_to_sentinel": emus[0]["pc_after"] == probe.RET,
            "builder_native_entry_counts": observed,
            "builder_image_constructor_entries": counts[probe.IMAGE],
            "all_emulation_image_constructor_entries": image_hook_total,
            "all_emulation_image_constructor_scaffold_events": image_scaffold_total,
            "emu_start_count_including_direct_differential": len(emus),
            "all_direct_comparisons_equal": True,
        })

    output = {
        "elf_sha256": probe.SHA,
        "independent_review": True,
        "case_count": len(records),
        "cases": records,
        "assertions": [
            "All nine corpus cases were rerun through the original builder harness.",
            "The main emulation returns with PC exactly at the configured sentinel.",
            "No invalid memory access and no Unicorn exception occurred.",
            "Builder/predictor/residual native-entry counts match the level count for each case.",
            "Constructor counts exceed pyramid levels because the builder creates temporary image wrappers and region views; all intercepted 0xf0b28 entries agree with the support-event log. Tag 0x80000010 maps to two bytes/sample as confirmed by native 0xf0c44 format decoding (bits[30:3] == 2).",
            "All direct component joins in the preserved corpus remain byte-exact.",
        ],
        "scaffold_boundary": {
            "intercepted": ["0x3f19f4 bounded allocator", "0xf0b28 image descriptor/plane allocation", "0x3fbba0 vector zero-fill", "0x3fbb60 vector copy", "0x3f1a98 temporary/shared destructor"],
            "not_intercepted_pixel_or_residual_paths": ["0x329d24", "0x3a3a8c", "0x3a3d48", "0x3a3b48", "0x3a4740", "0x325e50", "0x3269ac", "0x325c40"],
            "constructor_format_decode": "Original 0xf0c44 computes sample byte size as channels * ((bits >> 3) & 0x0fffffff); tags 8 and 0x80000010 therefore give one-byte and two-byte single-channel samples. The harness allocates matching active row strides but leaves image pixel filtering/writes to the original native routines.",
        },
        "limits": [
            "The main run uses zero x offset and zero origin/options; it does not verify nonzero crop/origin behavior.",
            "The direct component comparison is a composition of original ELF routines, not a second independent implementation of the filter math.",
            "The synthetic inputs are grayscale 8-bit ramp images, not production Y/Cb/Cr layouts or camera-derived resize footprints.",
            "This proves no device performance, full panorama layout, or downstream collapse/blend semantics.",
        ],
    }
    path = HERE.with_suffix(".json")
    path.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(path), "case_count": len(records),
                      "builder_returns_to_sentinel": all(r["builder_pc_returned_to_sentinel"] for r in records),
                      "hash": probe.SHA}, indent=2))


if __name__ == "__main__":
    main()
