// Archived temporary integration probe used for checkpoint 185. This is not
// part of the product/test tree. It compares the confirmed full-coverage
// fixture with seams disabled/enabled, at one multiband level.
use image::{Rgb, RgbImage};
use nalgebra::{UnitQuaternion, Vector3};
use photosphere::{stitch_to_jpeg, CapturePose, SourceImage, StitchConfig};
use std::time::Instant;
use tempfile::tempdir;

fn pose_for_direction(direction: Vector3<f64>, fov: f64) -> CapturePose {
    let direction = direction.normalize();
    let q = UnitQuaternion::rotation_between(&Vector3::z_axis(), &direction)
        .unwrap_or_else(|| UnitQuaternion::from_axis_angle(&Vector3::y_axis(), std::f64::consts::PI))
        .into_inner();
    CapturePose {
        quaternion_wxyz: [q.w, q.i, q.j, q.k],
        horizontal_fov_deg: fov,
        vertical_fov_deg: fov,
    }
}

fn exact_black_pixels(path: &std::path::Path) -> u64 {
    image::open(path)
        .unwrap()
        .to_rgb8()
        .pixels()
        .filter(|p| p.0 == [0, 0, 0])
        .count() as u64
}

#[test]
fn single_band_coverage_probe() {
    let dir = tempdir().unwrap();
    let count = 14;
    let golden_angle = std::f64::consts::PI * (3.0 - 5.0f64.sqrt());
    let sources: Vec<_> = (0..count)
        .map(|i| {
            let z = 1.0 - 2.0 * (i as f64 + 0.5) / count as f64;
            let radius = (1.0 - z * z).sqrt();
            let longitude = i as f64 * golden_angle;
            let direction = Vector3::new(radius * longitude.cos(), radius * longitude.sin(), z);
            let path = dir.path().join(format!("view-{i}.png"));
            RgbImage::from_pixel(96, 96, Rgb([160, 180, 200])).save(&path).unwrap();
            SourceImage { path, pose: pose_for_direction(direction, 82.0) }
        })
        .collect();

    let base = StitchConfig {
        output_width: 2048,
        jpeg_quality: 95,
        exposure_compensation: false,
        optimal_seams: true,
        seam_reference_width: 256,
        seam_solve_width: 128,
        multiband_levels: 1,
        multiband_feather_start_level: 1,
        crop_partial_panorama: false,
        decoded_cache_mb: 0,
        tile_width: 128,
        tile_height: 32,
        file_backed_output_threshold_mb: 0,
        ..Default::default()
    };

    for (label, optimal_seams) in [("off", false), ("on", true)] {
        let output = dir.path().join(format!("single-band-{label}.jpg"));
        let mut config = base.clone();
        config.optimal_seams = optimal_seams;
        let started = Instant::now();
        let report = stitch_to_jpeg(&sources, &output, &config).unwrap();
        eprintln!(
            "single-band seams={label} runtime_ms={} uncovered_pixels={} exact_black_jpeg_pixels={}",
            started.elapsed().as_millis(), report.uncovered_pixels, exact_black_pixels(&output)
        );
        assert_eq!(report.uncovered_pixels, 0);
        assert_eq!(exact_black_pixels(&output), 0);
    }
}
