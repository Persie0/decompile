#!/usr/bin/env python3
"""Compare the isolated Rust RGB-plane helper with the verified native oracle.

Run from the repository root with the configured Rust toolchain, for example:

  python3 tools/checkpoint180/color_rust_differential.py \\
    --rust-source engine/src/native_color.rs \\
    --rustc toolchain/rustup/toolchains/stable-x86_64-unknown-linux-gnu/bin/rustc

The source oracle runs the original conversion instructions from the pinned ELF.
This script only writes temporary fixture and harness files; it does not edit the
engine crate.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = next((p for p in Path(__file__).resolve().parents if (p / "research").is_dir() and (p / "tools").is_dir()), Path.cwd())
ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
CORPUS_SEED = 0x180C0DE
WIDTH = 64
HEIGHT = 16
SOURCE_STRIDE = 197


def load_oracle():
    path = Path(__file__).with_name("source_planes_oracle.py")
    spec = importlib.util.spec_from_file_location("source_planes_oracle", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load source oracle: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rust_path(path: Path) -> str:
    # JSON string escaping is also valid for these Rust string literals.
    return json.dumps(str(path.resolve()))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--rust-source",
        type=Path,
        default=ROOT / "engine/src/native_color.rs",
        help="Rust module file to compile and exercise (default: engine/src/native_color.rs)",
    )
    parser.add_argument(
        "--rustc",
        type=Path,
        default=None,
        help="rustc executable; defaults to RUSTC or rustc from PATH",
    )
    args = parser.parse_args()

    rust_source = args.rust_source.resolve()
    if not rust_source.is_file():
        parser.error(f"Rust source does not exist: {rust_source}")

    oracle = load_oracle()
    actual_hash = hashlib.sha256(oracle.ELF_PATH.read_bytes()).hexdigest()
    if actual_hash != ELF_SHA256:
        raise SystemExit(f"ELF hash mismatch: expected {ELF_SHA256}, got {actual_hash}")

    rustc = args.rustc or (Path(os.environ["RUSTC"]) if os.environ.get("RUSTC") else None)
    rustc_path = str(rustc) if rustc else shutil.which("rustc")
    if not rustc_path or not Path(rustc_path).is_file():
        raise SystemExit("rustc not found; pass --rustc or set RUSTC")

    import random

    rng = random.Random(CORPUS_SEED)
    source_rows = bytearray()
    for _ in range(HEIGHT):
        row = bytearray(rng.randrange(256) for _ in range(WIDTH * 3))
        row.extend([0xD3] * (SOURCE_STRIDE - len(row)))
        source_rows.extend(row)
    source = bytes(source_rows)
    planes, descriptors = oracle.native_case(WIDTH, HEIGHT, SOURCE_STRIDE, source)
    if any(
        descriptor != {"width": WIDTH, "height": HEIGHT, "channels": 1, "stride": WIDTH}
        for descriptor in descriptors
    ):
        raise SystemExit(f"unexpected native output descriptors: {descriptors}")

    tie_source = bytes([1, 1, 2, 2, 1, 1])
    tie_planes, tie_descriptors = oracle.native_case(2, 1, 6, tie_source)
    if any(
        descriptor != {"width": 2, "height": 1, "channels": 1, "stride": 2}
        for descriptor in tie_descriptors
    ):
        raise SystemExit(f"unexpected half-tie descriptors: {tie_descriptors}")

    corpus_hash = hashlib.sha256()
    for block in (source, *planes, tie_source, *tie_planes):
        corpus_hash.update(block)
    corpus_digest = corpus_hash.hexdigest()

    with tempfile.TemporaryDirectory(prefix="color-rust-differential-") as temp_name:
        temp = Path(temp_name)
        blocks = {"source": source, "tie_source": tie_source}
        blocks.update({f"plane_{index}": plane for index, plane in enumerate(planes)})
        blocks.update({f"tie_plane_{index}": plane for index, plane in enumerate(tie_planes)})
        for name, block in blocks.items():
            (temp / f"{name}.bin").write_bytes(block)

        rust = f'''#[path={rust_path(rust_source)}]
mod native_color;
const SRC: &[u8] = include_bytes!({rust_path(temp / "source.bin")});
const Y: &[u8] = include_bytes!({rust_path(temp / "plane_0.bin")});
const CB: &[u8] = include_bytes!({rust_path(temp / "plane_1.bin")});
const CR: &[u8] = include_bytes!({rust_path(temp / "plane_2.bin")});
const TIE_SRC: &[u8] = include_bytes!({rust_path(temp / "tie_source.bin")});
const TIE_Y: &[u8] = include_bytes!({rust_path(temp / "tie_plane_0.bin")});
const TIE_CB: &[u8] = include_bytes!({rust_path(temp / "tie_plane_1.bin")});
const TIE_CR: &[u8] = include_bytes!({rust_path(temp / "tie_plane_2.bin")});
fn main() {{
    let (mut y, mut cb, mut cr) = (vec![0xa5; {WIDTH * HEIGHT}], vec![0xa5; {WIDTH * HEIGHT}], vec![0xa5; {WIDTH * HEIGHT}]);
    native_color::rgb_to_ycbcr_planes(SRC, {WIDTH}, {HEIGHT}, {SOURCE_STRIDE}, &mut y, {WIDTH}, &mut cb, {WIDTH}, &mut cr, {WIDTH}).unwrap();
    assert_eq!(y, Y); assert_eq!(cb, CB); assert_eq!(cr, CR);
    let (mut ty, mut tcb, mut tcr) = ([0; 2], [0; 2], [0; 2]);
    native_color::rgb_to_ycbcr_planes(TIE_SRC, 2, 1, 6, &mut ty, 2, &mut tcb, 2, &mut tcr, 2).unwrap();
    assert_eq!(&ty[..], TIE_Y); assert_eq!(&tcb[..], TIE_CB); assert_eq!(&tcr[..], TIE_CR);
    println!("matched {WIDTH * HEIGHT} randomized pixels and both half-tie vectors");
    println!("half-tie RGB values: (1,1,2), (2,1,1); native planes: Y={{:?}}, Cb={{:?}}, Cr={{:?}}", ty, tcb, tcr);
}}
'''
        harness = temp / "check.rs"
        harness.write_text(rust)
        executable = temp / "check"
        subprocess.run([rustc_path, "--edition=2021", str(harness), "-o", str(executable)], check=True)
        subprocess.run([str(executable)], check=True)

    print(f"ELF SHA-256: {actual_hash}")
    print(f"Corpus SHA-256 (source, native planes, tie source and planes): {corpus_digest}")
    print(f"Corpus: {WIDTH}x{HEIGHT}, source stride {SOURCE_STRIDE}, seed 0x{CORPUS_SEED:x}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
