use photosphere::{coverage_photosphere_targets_at_pitch, TargetLayout};
use std::f64::consts::{FRAC_PI_2, PI, TAU};

/// Geometry probe for the pre-first-source orientation switch: the target
/// plan uses the begin-time axis, while native source projection uses the
/// actual source quaternion/raster axes.
#[test]
fn begin_portrait_then_capture_landscape_axis_mismatch_is_overcovered() {
    for start_pitch_deg in [-30.0, 0.0, 30.0] {
        // Session began portrait: raw 70x55 axes are swapped for planning.
        let portrait_plan = coverage_photosphere_targets_at_pitch(
            55.0,
            70.0,
            start_pitch_deg,
        )
        .unwrap();
        // But before its first source, live-pose orientation guidance can
        // switch to landscape; the committed raw raster/FOV stays 70x55.
        let mismatch = sampled_frustum_gaps(&portrait_plan, 70.0, 55.0, 0.0, 3.5);
        println!("portrait plan -> landscape sources at pitch {start_pitch_deg}: {mismatch} uncovered samples");

        // The same landscape source geometry is covered by the matching plan.
        let landscape_plan = coverage_photosphere_targets_at_pitch(
            70.0,
            55.0,
            start_pitch_deg,
        )
        .unwrap();
        assert_eq!(sampled_frustum_gaps(&landscape_plan, 70.0, 55.0, 0.0, 3.5), 0);
    }
}

#[test]
fn begin_landscape_then_capture_portrait_can_leave_pitched_coverage_holes() {
    for start_pitch_deg in [-30.0, 0.0, 30.0] {
        // Session began landscape, so target centers use world H/V = 70x55.
        let landscape_plan = coverage_photosphere_targets_at_pitch(
            70.0,
            55.0,
            start_pitch_deg,
        )
        .unwrap();
        // First retained source is portrait: raw X is world-vertical, hence
        // its real source frustum has raw 70x55 axes rotated by 90 degrees.
        let mismatch = sampled_frustum_gaps(&landscape_plan, 70.0, 55.0, 90.0, 3.5);
        println!("landscape plan -> portrait sources at pitch {start_pitch_deg}: {mismatch} uncovered samples");
        if start_pitch_deg.abs() == 30.0 {
            assert_eq!(mismatch, 852, "pinned deterministic mismatch probe changed");
        } else {
            assert_eq!(mismatch, 0);
        }

        let portrait_plan = coverage_photosphere_targets_at_pitch(
            55.0,
            70.0,
            start_pitch_deg,
        )
        .unwrap();
        assert_eq!(sampled_frustum_gaps(&portrait_plan, 70.0, 55.0, 90.0, 3.5), 0);
    }
}

fn sampled_frustum_gaps(
    layout: &TargetLayout,
    source_hfov: f64,
    source_vfov: f64,
    roll_deg: f64,
    margin_deg: f64,
) -> usize {
    let tan_h = (source_hfov.to_radians() * 0.5).tan();
    let tan_v = (source_vfov.to_radians() * 0.5).tan();
    let h_norm = (1.0 + tan_h * tan_h).sqrt();
    let v_norm = (1.0 + tan_v * tan_v).sqrt();
    let margin = margin_deg.to_radians().sin();
    let (sr, cr) = roll_deg.to_radians().sin_cos();
    let frames: Vec<_> = layout.targets.iter().map(|t| {
        let (sy, cy) = t.longitude_rad.sin_cos();
        let (sp, cp) = t.latitude_rad.sin_cos();
        let right0 = [cy, 0.0, -sy];
        let up0 = [-sy * sp, cp, -cy * sp];
        let right = std::array::from_fn(|i| cr * right0[i] + sr * up0[i]);
        let up = std::array::from_fn(|i| -sr * right0[i] + cr * up0[i]);
        (right, up, [sy * cp, sp, cy * cp])
    }).collect();

    let mut gaps = 0;
    for lat_i in 0..180 {
        let latitude = -FRAC_PI_2 + (lat_i as f64 + 0.5) * PI / 180.0;
        let (sin_lat, cos_lat) = latitude.sin_cos();
        for lon_i in 0..360 {
            let longitude = -PI + (lon_i as f64 + 0.5) * TAU / 360.0;
            let ray = [cos_lat * longitude.sin(), sin_lat, cos_lat * longitude.cos()];
            let covered = frames.iter().any(|(right, up, forward)| {
                let x = dot(*right, ray);
                let y = dot(*up, ray);
                let z = dot(*forward, ray);
                z > 0.0
                    && (tan_h * z - x) / h_norm >= margin
                    && (tan_h * z + x) / h_norm >= margin
                    && (tan_v * z - y) / v_norm >= margin
                    && (tan_v * z + y) / v_norm >= margin
            });
            if !covered { gaps += 1; }
        }
    }
    gaps
}

fn dot(a: [f64; 3], b: [f64; 3]) -> f64 {
    a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
}
