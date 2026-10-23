#!/usr/bin/env python3
"""Additional original-code/private-Rust comparison, outside committed fixtures."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import random
import subprocess

DRIVER = r'''
#[path = "../src/native_thumbnail.rs"]
mod native_thumbnail;
#[path = "../src/native_chroma.rs"]
mod native_chroma;

fn main() {
    let input = std::fs::read(std::env::args().nth(1).unwrap()).unwrap();
    let cases: serde_json::Value = serde_json::from_slice(&input).unwrap();
    let mut results = Vec::new();
    for case in cases.as_array().unwrap() {
        let n = |key| case[key].as_u64().unwrap() as usize;
        let (w, h, dw, dh, ss, ds) = (n("w"), n("h"), n("dw"), n("dh"), n("source_stride"), n("destination_stride"));
        let mut source = vec![0xd3; ss * h];
        for (y, row) in case["source"].as_array().unwrap().iter().enumerate() {
            for (x, value) in row.as_array().unwrap().iter().enumerate() {
                source[y * ss + x] = value.as_u64().unwrap() as u8;
            }
        }
        let original = source.clone();
        let mut destination = vec![0xa7; ds * dh];
        native_chroma::resize_chroma_plane(&source, w, h, ss, &mut destination, dw, dh, ds).unwrap();
        assert_eq!(source, original);
        let mut pixels = Vec::new();
        for y in 0..dh {
            pixels.extend_from_slice(&destination[y * ds..y * ds + dw]);
            assert!(destination[y * ds + dw..(y + 1) * ds].iter().all(|&x| x == 0xa7));
        }
        results.push(pixels);
    }
    println!("{}", serde_json::to_string(&results).unwrap());
}
'''

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--engine-root', type=Path, required=True)
    parser.add_argument('--reuse-native', action='store_true')
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location('native_chroma', here / 'native_chroma_resize_probe.py')
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    case_path = here / 'native-chroma-live-cases.json'
    if args.reuse_native:
        cases = json.loads(case_path.read_text())
    else:
        rng = random.Random(1902026)
        cases = []
        for k in range(96):
            w, h = rng.randint(1, 110), rng.randint(1, 110)
            if k % 3 == 0:
                dw, dh = w // 2 + 1, h // 2 + 1
            elif k % 3 == 1:
                dw, dh = rng.randint(1, w), h
            else:
                dw, dh = w, rng.randint(1, h)
            cases.append(native.resize_case(w, h, dw, dh, src_stride=w+rng.randint(0,8),
                dst_stride=dw+rng.randint(0,8), pattern=('random','extremes','impulse')[k%3], seed=rng.randrange(w*h)))
        case_path.write_text(json.dumps(cases, separators=(',', ':')) + '\n')
    driver = args.engine_root / 'examples/checkpoint190_chroma_diff.rs'
    assert not driver.exists(), 'temporary driver already exists'
    private_logs = args.engine_root / 'docs/validation/checkpoint190'
    private_logs.mkdir(parents=True, exist_ok=True)
    driver.write_text(DRIVER)
    try:
        result = subprocess.run(['cargo', 'run', '--locked', '--offline', '--example',
            driver.stem, '--', str(case_path)], cwd=args.engine_root, capture_output=True, text=True)
        (private_logs / 'chroma-live-driver.txt').write_text(result.stderr)
        assert result.returncode == 0, result.stderr[-4000:]
        outputs = json.loads(result.stdout)
    finally:
        driver.unlink()
    assert len(outputs) == len(cases) == 96
    summary = {'elf_sha256': native.EXPECTED, 'cases': len(cases), 'exact': 0,
        'output_bytes': 0, 'source_and_padding_checks': True, 'case_results': []}
    for case, output in zip(cases, outputs):
        expected = bytes(v for row in case['native'] for v in row)
        actual = bytes(output)
        assert actual == expected, (case['w'], case['h'], case['dw'], case['dh'])
        assert case['source_unchanged'] and case['padding_ok'] and case['return'] == '0x70000000'
        summary['exact'] += 1
        summary['output_bytes'] += len(expected)
        summary['case_results'].append({k:case[k] for k in ('w','h','dw','dh','pattern','seed')}
            | {'native_sha256':hashlib.sha256(expected).hexdigest(), 'rust_sha256':hashlib.sha256(actual).hexdigest()})
    (here / 'chroma-live-differential.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({k:v for k,v in summary.items() if k != 'case_results'}))

if __name__ == '__main__':
    main()
