use image::{ImageBuffer, Rgb};
use photosphere::{stitch_to_jpeg, CapturePose, SourceImage, StitchConfig};
use std::{fs, path::PathBuf};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let out = root.join("output");
    fs::create_dir_all(&out)?;
    let a = root.join("output/source-100.png");
    let b = root.join("output/source-120.png");
    ImageBuffer::from_pixel(128, 96, Rgb([100u8, 100u8, 100u8])).save(&a)?;
    ImageBuffer::from_pixel(128, 96, Rgb([120u8, 120u8, 120u8])).save(&b)?;

    let pose = |yaw_deg: f64| CapturePose {
        quaternion_wxyz: [
            (yaw_deg.to_radians() * 0.5).cos(),
            0.0,
            (yaw_deg.to_radians() * 0.5).sin(),
            0.0,
        ],
        horizontal_fov_deg: 90.0,
        vertical_fov_deg: 60.0,
    };
    let sources = vec![
        SourceImage { path: a, pose: pose(-20.0) },
        SourceImage { path: b, pose: pose(20.0) },
    ];

    let mut rows = Vec::new();
    for (name, gamma) in [("gamma-off", false), ("gamma-on", true)] {
        let mut config = StitchConfig::default();
        config.output_width = 512;
        config.jpeg_quality = 100;
        config.exposure_compensation = gamma;
        config.overlap_exposure_compensation = false;
        config.gamma_photometric_adjustment = gamma;
        config.visual_alignment = false;
        config.optimal_seams = false;
        config.feather_fraction = 0.35;
        config.multiband_levels = 1;
        config.multiband_feather_start_level = 1;
        config.write_gpano_metadata = false;
        config.file_backed_output_threshold_mb = u32::MAX;
        let jpeg = out.join(format!("{name}.jpg"));
        let report = stitch_to_jpeg(&sources, &jpeg, &config)?;
        let rendered = image::open(&jpeg)?.into_rgb8();
        let probes: Vec<_> = [(200, 128), (250, 128), (256, 128), (262, 128), (310, 128)]
            .into_iter()
            .map(|(x, y)| {
                let p = rendered.get_pixel(x, y).0;
                serde_json::json!({"x":x,"y":y,"rgb":p,"luma":0.2989*p[0] as f64+0.5871*p[1] as f64+0.114*p[2] as f64})
            })
            .collect();
        let mut min = [u8::MAX; 3];
        let mut max = [0u8; 3];
        let mut sum = [0u64; 3];
        let mut count = 0u64;
        for y in 112..144 {
            for x in 236..276 {
                let p = rendered.get_pixel(x, y).0;
                for c in 0..3 { min[c] = min[c].min(p[c]); max[c] = max[c].max(p[c]); sum[c] += u64::from(p[c]); }
                count += 1;
            }
        }
        let overlap = serde_json::json!({"rect":[236,112,276,144],"pixels":count,"rgb_min":min,"rgb_max":max,"rgb_mean":sum.map(|v| v as f64/count as f64)});
        rows.push(serde_json::json!({
            "mode": name,
            "gamma_adjustment_used": report.gamma_adjustment_used,
            "gamma_exponents": report.gamma_exponents,
            "overlap_exposure_used": report.overlap_exposure_used,
            "exposure_gains": report.exposure_gains,
            "coverage": report.coverage,
            "output": jpeg.file_name().unwrap().to_string_lossy(),
            "overlap_region": overlap,
            "probes": probes,
        }));
    }
    let value = serde_json::json!({
        "fixture": {"source_values": [100, 120], "size": [128, 96], "yaw_deg": [-20, 20], "fov_deg": [90, 60]},
        "runs": rows,
    });
    println!("{}", serde_json::to_string_pretty(&value)?);
    Ok(())
}
