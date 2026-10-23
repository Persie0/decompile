use nalgebra::{DMatrix, DVector};
use serde_json::{json, Value};
use std::{fs, path::PathBuf};

fn bits(v: &Value) -> u64 {
    u64::from_str_radix(v.as_str().unwrap(), 16).unwrap()
}

fn lut_sample(index: usize, gamma: f64) -> u8 {
    let gamma = gamma.clamp(1.0 / 1.75, 1.75);
    ((index as f64 / 255.0).powf(gamma) * 255.0).trunc().clamp(0.0, 255.0) as u8
}

fn main() {
    let root = PathBuf::from(std::env::args().nth(1).unwrap());
    let systems: Value = serde_json::from_str(&fs::read_to_string(root.join("native-gamma-system.json")).unwrap()).unwrap();
    let solves: Value = serde_json::from_str(&fs::read_to_string(root.join("native-gamma-solve.json")).unwrap()).unwrap();
    let mut results = Vec::new();
    for case in solves["cases"].as_array().unwrap() {
        let system = systems["cases"].as_array().unwrap().iter().find(|s| s["name"] == case["name"]).unwrap();
        let n = system["n"].as_u64().unwrap() as usize;
        let mut coefficients = vec![0.0; n*n];
        for row in system["matrix_nonzero"].as_array().unwrap() {
            let i = row[0].as_u64().unwrap() as usize;
            let j = row[1].as_u64().unwrap() as usize;
            coefficients[j*n+i] = f64::from_bits(bits(&row[2]));
        }
        let rhs = DVector::from_vec(system["rhs_bits"].as_array().unwrap().iter().map(|v| f64::from_bits(bits(v))).collect());
        let solution = DMatrix::from_column_slice(n, n, &coefficients).lu().solve(&rhs).unwrap();
        let ulps: Vec<_> = solution.iter().zip(case["solution_bits"].as_array().unwrap()).map(|(a,b)| a.to_bits().abs_diff(bits(b))).collect();
        let lut_differences: Vec<_> = solution.iter().zip(case["solution_bits"].as_array().unwrap()).map(|(a,b)| {
            let native = f64::from_bits(bits(b));
            (0..256).filter(|index| lut_sample(*index, *a) != lut_sample(*index, native)).count()
        }).collect();
        results.push(json!({"name":case["name"],"exact":ulps.iter().all(|x| *x==0),"ulps":ulps,
            "lut_byte_differences":lut_differences,
            "native_bits":case["solution_bits"],"rust_lu_bits":solution.iter().map(|v| format!("{:016x}",v.to_bits())).collect::<Vec<_>>() }));
    }
    println!("{}", serde_json::to_string_pretty(&json!({"cases":results})).unwrap());
}
