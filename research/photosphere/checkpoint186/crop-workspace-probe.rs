use image::{Rgb, RgbImage};
use photosphere::{stitch_to_jpeg, CapturePose, SourceImage, StitchConfig, WarpMode};
use std::error::Error;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::Instant;

const SOURCE_WIDTH: u32 = 1280;
const SOURCE_HEIGHT: u32 = 960;

fn main() -> Result<(), Box<dyn Error>> {
    let mut args = std::env::args().skip(1);
    let crop_case = args.next().unwrap_or_else(|| "forward".into());
    let pattern = args.next().unwrap_or_else(|| "structured".into());
    let output_path = PathBuf::from(args.next().ok_or("usage: crop-workspace-probe CASE PATTERN OUTPUT.jpg [WIDTH]")?);
    let output_width: u32 = args.next().map(|x| x.parse()).transpose()?.unwrap_or(4096);
    if !matches!(crop_case.as_str(), "forward" | "wrap") {
        return Err(format!("unknown crop case: {crop_case}").into());
    }
    if !matches!(pattern.as_str(), "uniform" | "structured") {
        return Err(format!("unknown source pattern: {pattern}").into());
    }

    if let Some(parent) = output_path.parent() {
        std::fs::create_dir_all(parent)?;
    }
    let source_dir = tempfile::tempdir()?;
    let mut sources = Vec::new();
    let yaw_pair: [f64; 2] = match crop_case.as_str() {
        "forward" => [-22.0, 23.0],
        "wrap" => [158.0, -157.0],
        _ => unreachable!(),
    };
    for (index, yaw) in yaw_pair.into_iter().enumerate() {
        let source_path = source_dir.path().join(format!("{pattern}-{index}.png"));
        make_source(&source_path, pattern.as_str(), index as u32)?;
        let half = yaw.to_radians() * 0.5;
        sources.push(SourceImage {
            path: source_path,
            pose: CapturePose {
                quaternion_wxyz: [half.cos(), 0.0, half.sin(), 0.0],
                horizontal_fov_deg: 70.0,
                vertical_fov_deg: 55.0,
            },
        });
    }

    let config = StitchConfig {
        output_width,
        jpeg_quality: 95,
        visual_alignment: false,
        exposure_compensation: false,
        overlap_exposure_compensation: false,
        optimal_seams: true,
        seam_reference_width: 512,
        seam_solve_width: 256,
        multiband_levels: 5,
        multiband_cache_mb: 32,
        crop_partial_panorama: true,
        decoded_cache_mb: 64,
        worker_threads: 2,
        tile_width: 128,
        tile_height: 64,
        file_backed_output_threshold_mb: 64,
        warp_mode: WarpMode::NativeFast10,
        ..StitchConfig::default()
    };

    let started = Instant::now();
    let report = stitch_to_jpeg(&sources, &output_path, &config)?;
    let elapsed_ms = started.elapsed().as_secs_f64() * 1000.0;
    let decoded_rgb = image::open(&output_path)?.into_rgb8();
    let report_json = serde_json::to_value(&report)?;
    let mut result = serde_json::json!({
        "case": crop_case,
        "pattern": pattern,
        "output_width_requested": output_width,
        "source_dimensions": [SOURCE_WIDTH, SOURCE_HEIGHT],
        "pose_yaw_deg": yaw_pair,
        "settings": {
            "seam_reference_width": config.seam_reference_width,
            "seam_solve_width": config.seam_solve_width,
            "multiband_levels": config.multiband_levels,
            "worker_threads": config.worker_threads,
            "warp_mode": "native_fast_10",
            "crop_partial_panorama": config.crop_partial_panorama,
        },
        "elapsed_ms": elapsed_ms,
        "jpeg_sha256": sha256_file(&output_path)?,
        "decoded_rgb_sha256": sha256_bytes(decoded_rgb.as_raw())?,
        "decoded_rgb_dimensions": [decoded_rgb.width(), decoded_rgb.height()],
        "output_path": output_path,
        "report": report_json,
    });
    if let Some(workspace_bytes) = result["report"].get("render_output_buffer_bytes").cloned() {
        result["render_output_buffer_bytes"] = workspace_bytes;
        result["render_output_buffer_bytes_source"] = serde_json::json!("StitchReport.render_output_buffer_bytes");
    } else {
        result["render_output_buffer_bytes"] = serde_json::json!(
            report.virtual_full_width as u64 * report.virtual_full_height as u64 * 3
        );
        result["render_output_buffer_bytes_source"] = serde_json::json!(
            "legacy_full_sphere_allocation_derived_from_virtual_dimensions"
        );
    }
    println!("{}", serde_json::to_string(&result)?);
    Ok(())
}

fn make_source(path: &Path, pattern: &str, source_id: u32) -> Result<(), Box<dyn Error>> {
    let mut image = RgbImage::new(SOURCE_WIDTH, SOURCE_HEIGHT);
    for (x, y, pixel) in image.enumerate_pixels_mut() {
        if pattern == "uniform" {
            let shift = (source_id * 12) as u8;
            *pixel = Rgb([112u8.wrapping_add(shift), 132, 148u8.wrapping_sub(shift)]);
        } else {
            let checker = ((x / 37 + y / 29 + source_id) & 1) as u8;
            let grain = ((x.wrapping_mul(17) ^ y.wrapping_mul(31) ^ x.wrapping_mul(y) ^ source_id * 53) & 0xff) as u8;
            let v = grain.wrapping_add(checker.wrapping_mul(31));
            *pixel = Rgb([
                v.wrapping_add((source_id * 17) as u8),
                v.wrapping_mul(3).wrapping_add(29),
                v.wrapping_mul(5).wrapping_add(47 + (source_id * 11) as u8),
            ]);
        }
    }
    image.save_with_format(path, image::ImageFormat::Png)?;
    Ok(())
}

fn sha256_file(path: &Path) -> Result<String, Box<dyn Error>> {
    let output = Command::new("sha256sum").arg(path).output()?;
    if !output.status.success() {
        return Err(format!("sha256sum failed for {}", path.display()).into());
    }
    let line = String::from_utf8(output.stdout)?;
    Ok(line.split_whitespace().next().ok_or("missing sha256sum output")?.to_owned())
}

fn sha256_bytes(bytes: &[u8]) -> Result<String, Box<dyn Error>> {
    let mut child = Command::new("sha256sum")
        .arg("-")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    child.stdin.take().ok_or("sha256sum stdin unavailable")?.write_all(bytes)?;
    let output = child.wait_with_output()?;
    if !output.status.success() {
        return Err("sha256sum failed for decoded RGB".into());
    }
    let line = String::from_utf8(output.stdout)?;
    Ok(line.split_whitespace().next().ok_or("missing sha256sum output")?.to_owned())
}
