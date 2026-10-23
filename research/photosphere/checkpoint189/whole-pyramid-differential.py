#!/usr/bin/env python3
"""Compare independent Rust builder/collapse with full native callers."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
CASES = [(5,4,2), (9,7,3), (17,16,4), (33,34,4), (3,3,2), (4,4,3),
         (10,8,3), (18,17,4), (34,33,4), (63,64,5), (64,65,5), (97,96,6)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine-root", type=Path, required=True)
    parser.add_argument("--rustc", default="rustc")
    args = parser.parse_args()
    engine = args.engine_root.resolve()
    paths = {name: engine / "src" / (name + ".rs")
             for name in ("fixed_point", "source_pyramid", "pyramid_collapse")}
    source_hashes = {str(p.relative_to(engine)): hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in paths.values()}
    # Reuse the reviewed native harness's instrumentation, without running its
    # fixed CLI case list or modifying either historical probe on disk.
    probe = HERE / "native_collapse_probe.py"
    prefix = probe.read_text().split('out = Path(__file__).with_name(', 1)[0]
    namespace = {"__file__": str(probe), "__name__": "native_probe_loader"}
    exec(compile(prefix, str(probe), "exec"), namespace)
    native_source = namespace["source"].replace("count=500_000", "count=20_000_000")
    native_source = native_source.replace(
        "    collapse_runs=[]\n    if error is None:",
        "    collapse_runs=[]\n    if error is None:\n        assert uc.reg_read(UC_ARM64_REG_PC)==RET, 'builder did not return'")
    native = {"__file__": str(HERE.parent / "checkpoint188/native_builder_probe.py"),
              "__name__": "native_pyramid_differential"}
    exec(compile(native_source, str(probe), "exec"), native)
    assert hashlib.sha256(native["ELF_PATH"].read_bytes()).hexdigest() == native["SHA"]
    modules = "\n".join(f'#[path={json.dumps(str(p))}] mod {name};' for name, p in paths.items())
    program = modules + '''
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let w: usize = a[1].parse().unwrap(); let h: usize = a[2].parse().unwrap();
    let n: usize = a[3].parse().unwrap(); let wrap = a[4] == "1";
    let pixels: Vec<u8> = (0..h).flat_map(|y| (0..w).map(move |x| ((37*x+59*y+13)&255) as u8)).collect();
    let pyramid = source_pyramid::build_source_pyramid(&pixels,w,h,w,n).unwrap();
    let output = pyramid_collapse::collapse_source_pyramid(pyramid,wrap).unwrap();
    println!("{:?}",output);
}
'''
    cases = []
    with tempfile.TemporaryDirectory(prefix="pyramid-differential-") as temp:
        folder = Path(temp)
        (folder / "main.rs").write_text(program)
        compile_run = subprocess.run([args.rustc, "--edition=2021", "-O", "-A", "dead_code",
                                      str(folder / "main.rs"), "-o", str(folder / "probe")],
                                     capture_output=True, text=True)
        assert compile_run.returncode == 0, compile_run.stderr
        for width, height, levels in CASES:
            for mode in (0, 1):
                result = native["run"](width, height, levels, mode=mode)
                assert result["error"] is None and not result["bad_memory"]
                collapse = result["collapse_runs"][0]
                assert collapse["error"] is None and collapse["return_pc"] == "0x70000000"
                trace = collapse["trace"]
                for pc, expected in [(0x32bf50, levels-2), (0x32b438, 1),
                                     (0x32cc34, 2*(levels-1) if mode else 0)]:
                    assert sum(x["pc"] == hex(pc) for x in trace) == expected
                expected = bytes.fromhex(result["base_descriptor"]["bytes"])
                run = subprocess.run([str(folder / "probe"), str(width), str(height), str(levels), str(mode)],
                                     check=True, capture_output=True, text=True)
                actual = bytes(json.loads(run.stdout))
                assert actual == expected, (width, height, levels, mode)
                cases.append({"width": width, "height": height, "levels": levels,
                              "alternate_edges": bool(mode), "bytes": len(actual),
                              "native_sha256": hashlib.sha256(expected).hexdigest(),
                              "rust_sha256": hashlib.sha256(actual).hexdigest(),
                              "exact": True, "native_return_pc": collapse["return_pc"]})
    assert source_hashes == {str(p.relative_to(engine)): hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in paths.values()}
    report = {"elf_sha256": native["SHA"], "rust_source_sha256": source_hashes,
              "case_count": len(cases), "compared_bytes": sum(c["bytes"] for c in cases),
              "source_pattern": "(37*x+59*y+13)&255", "cases": cases,
              "limits": "Zero-origin synthetic single channel, N2–6. No source mapping, YUV blend, physical camera or phone timing parity."}
    (HERE / "whole-pyramid-differential.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"cases": len(cases), "compared_bytes": report["compared_bytes"], "all_exact": True}))


if __name__ == "__main__":
    main()
