use nalgebra::{DMatrix, DVector};
use serde_json::Value;
use std::{env, fs};

fn from_hex(s: &str) -> f64 {
    f64::from_bits(u64::from_str_radix(s, 16).unwrap())
}

fn ordered(bits: u64) -> i128 {
    if bits >> 63 == 0 { bits as i128 } else { (!bits) as i128 }
}

fn lut(gamma: f64) -> [u8; 256] {
    std::array::from_fn(|i| ((i as f64 / 255.0).powf(gamma) * 255.0).trunc() as u8)
}

fn main() {
    let args: Vec<String> = env::args().collect();
    let system: Value = serde_json::from_slice(&fs::read(&args[1]).unwrap()).unwrap();
    let native: Value = serde_json::from_slice(&fs::read(&args[2]).unwrap()).unwrap();
    let mut total = 0usize;
    let mut max_ulp = 0u64;
    let mut exact_vector_cases = 0usize;
    let mut max_lut_diff = 0usize;
    let mut lut_diff_cases = 0usize;
    let mut lut_diff_channels = 0usize;
    let mut lut_double_diff_channels = 0usize;
    let ncases = system["cases"].as_array().unwrap();
    let ncalls = native["cases"].as_array().unwrap();
    assert_eq!(ncases.len(), ncalls.len());
    for (input, output) in ncases.iter().zip(ncalls) {
        assert_eq!(input["name"], output["name"]);
        let n = input["n"].as_u64().unwrap() as usize;
        let mut flat = vec![0.0f64; n*n];
        for item in input["matrix_nonzero"].as_array().unwrap() {
            let r = item[0].as_u64().unwrap() as usize;
            let c = item[1].as_u64().unwrap() as usize;
            flat[c*n+r] = from_hex(item[2].as_str().unwrap());
        }
        let matrix = DMatrix::from_column_slice(n, n, &flat);
        let rhs: Vec<f64> = input["rhs_bits"].as_array().unwrap().iter()
            .map(|v| from_hex(v.as_str().unwrap())).collect();
        let solution = matrix.lu().solve(&DVector::from_vec(rhs)).unwrap();
        let native_bits = output["solution_bits"].as_array().unwrap();
        assert_eq!(solution.len(), native_bits.len());
        let mut case_max = 0u64;
        for (actual, expected) in solution.iter().zip(native_bits) {
            let native_v = from_hex(expected.as_str().unwrap());
            let diff = (ordered(actual.to_bits()) - ordered(native_v.to_bits())).unsigned_abs() as u64;
            case_max = case_max.max(diff);
        }
        if case_max == 0 { exact_vector_cases += 1; }
        max_ulp = max_ulp.max(case_max);
        let mut case_lut_diff = 0usize;
        for (gamma_index, (native_v, nalgebra_v)) in output["solution"].as_array().unwrap().iter().zip(solution.iter()).enumerate() {
            let native_gamma = native_v.as_f64().unwrap().clamp(1.0/1.75, 1.75);
            let nalgebra_gamma = nalgebra_v.clamp(1.0/1.75, 1.75);
            let app_gamma = nalgebra_gamma as f32 as f64;
            let a = lut(native_gamma);
            let b64 = lut(nalgebra_gamma);
            let b = lut(app_gamma);
            let diffs64 = a.iter().zip(b64).filter(|(x,y)| **x != *y).count();
            lut_double_diff_channels += diffs64;
            let diffs = a.iter().zip(b).filter(|(x,y)| **x != *y).count();
            case_lut_diff += diffs;
            lut_diff_channels += diffs;
            if diffs != 0 {
                for (i, (x, y)) in a.iter().zip(b).enumerate() {
                    if *x != y { println!("  lut_mismatch gamma_index={} native_gamma={:.17e} nalgebra_gamma={:.17e} app_f32_gamma={:.17e} pixel_index={} native_byte={} app_byte={}", gamma_index, native_gamma, nalgebra_gamma, app_gamma, i, x, y); }
                }
            }
        }
        if case_lut_diff != 0 { lut_diff_cases += 1; }
        max_lut_diff = max_lut_diff.max(case_lut_diff);
        total += 1;
        println!("{} max_ulp={} lut_byte_diffs={}", input["name"].as_str().unwrap(), case_max, case_lut_diff);
    }
    eprintln!("SUMMARY cases={total} exact_vector_cases={exact_vector_cases} max_ulp={max_ulp} native_vs_app_f32_lut_diff_cases={lut_diff_cases} max_lut_diff_per_case={max_lut_diff} total_native_vs_app_lut_byte_diffs={lut_diff_channels} total_native_vs_nalgebra_f64_lut_byte_diffs={lut_double_diff_channels}");
}
