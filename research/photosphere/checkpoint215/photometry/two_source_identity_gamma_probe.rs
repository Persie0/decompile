// Paste this test inside `photometric.rs`'s private unit-test module. It was
// run in an isolated /tmp copy of engine215; product source was not changed.
#[test]
fn identity_gamma_still_has_usable_robust_overlap_observation() {
    use crate::{CapturePose, SourceImage};
    use image::{Rgb, RgbImage};
    use tempfile::tempdir;

    let dir = tempdir().unwrap();
    let a_path = dir.path().join("a.png");
    let b_path = dir.path().join("b.png");
    let a = RgbImage::from_pixel(320, 240, Rgb([100, 100, 100]));
    let mut b = RgbImage::from_pixel(320, 240, Rgb([50, 50, 50]));

    // A broad bright band represents localized scene illumination/highlights;
    // the bulk of the overlap in source B remains half as bright as source A.
    for y in 0..240 {
        for x in 220..320 {
            b.put_pixel(x, y, Rgb([245, 245, 245]));
        }
    }

    let photo_a = Photo {
        image: a.clone(),
        world_to_camera: UnitQuaternion::identity(),
        forward_world: Vector3::z(),
        tan_h: 1.0,
        tan_v: (70.0_f64.to_radians() * 0.5).tan(),
        center_offset_normalized: [0.0, 0.0],
    };
    let (center, threshold) = gamma_camera_aperture(&photo_a).unwrap();
    let mut hit_multiplicity = std::collections::BTreeMap::<(u32, u32), usize>::new();
    let mut gamma_count = 0usize;
    for world in lightcycle_gamma_directions() {
        if center.dot(world) < threshold || sample_luma_gamma_nearest(&photo_a, *world).is_none() {
            continue;
        }
        gamma_count += 1;
        let camera = photo_a.world_to_camera.transform_vector(world);
        let x = (((camera.x / camera.z / photo_a.tan_h + 1.0) * 0.5 * 319.0) as f32)
            .trunc() as u32;
        let y = (((1.0 - camera.y / camera.z / photo_a.tan_v) * 0.5 * 239.0) as f32)
            .trunc() as u32;
        if x >= 220 {
            *hit_multiplicity.entry((x, y)).or_default() += 1;
        }
    }

    // The solver sees 265 rays, 68 in the highlight band. Ten ray hits are
    // lowered one code value so both directed Gamma sample means equal exactly
    // 100/255, making the recovered pair system return gamma=(1,1).
    let high_hits: usize = hit_multiplicity.values().sum();
    let adjustment = high_hits * 245 + (gamma_count - high_hits) * 50 - gamma_count * 100;
    assert_eq!((gamma_count, high_hits, adjustment), (265, 68, 10));
    let mut subsets = vec![None::<Vec<(u32, u32)>>; adjustment + 1];
    subsets[0] = Some(Vec::new());
    for (&pixel, &multiplicity) in &hit_multiplicity {
        for sum in (multiplicity..=adjustment).rev() {
            if subsets[sum].is_none() && subsets[sum - multiplicity].is_some() {
                let mut selected = subsets[sum - multiplicity].clone().unwrap();
                selected.push(pixel);
                subsets[sum] = Some(selected);
            }
        }
    }
    for (x, y) in subsets[adjustment].clone().unwrap() {
        b.put_pixel(x, y, Rgb([244, 244, 244]));
    }

    a.save(&a_path).unwrap();
    b.save(&b_path).unwrap();
    let pose = CapturePose {
        quaternion_wxyz: [1.0, 0.0, 0.0, 0.0],
        horizontal_fov_deg: 90.0,
        vertical_fov_deg: 70.0,
    };
    let sources = [
        SourceImage { path: a_path, pose: pose.clone() },
        SourceImage { path: b_path, pose },
    ];

    let gamma = solve_gamma_exponents(&sources, [0.0, 0.0]).unwrap().unwrap();
    let gains = solve_overlap_gains(&sources, [0.0, 0.0]).unwrap().unwrap();
    let photo_b = Photo { image: b, ..photo_a.clone() };
    let robust = overlap_observation(0, 1, &photo_a, &photo_b).unwrap();

    eprintln!(
        "Gamma={gamma:?}; robust delta={:.12}, kept={}, gains={gains:?}, ratio={:.8}",
        robust.delta,
        (robust.weight * robust.weight * 256.0).round(),
        gains[1] / gains[0],
    );
    assert!(gamma.iter().all(|g| (*g - 1.0).abs() <= 1e-6));
    assert!((robust.delta - 2.0_f64.ln()).abs() < 1e-9);
    // weight=sqrt(kept/256); 2.11394 corresponds to 1,144 robust retained
    // samples, well above the 48 raw / 32 post-MAD thresholds.
    assert!((robust.weight * robust.weight * 256.0 - 1144.0).abs() < 1e-6);
    assert!((f64::from(gains[1] / gains[0]) - 1.9934837).abs() < 1e-6);
}
