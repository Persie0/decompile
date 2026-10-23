// Draft regression tests for coverage-row-cull.patch. These are intentionally
// not inserted into the product tree and have not been run.
#[cfg(test)]
mod coverage_row_cull_tests {
    use super::*;
    use nalgebra::{UnitQuaternion, Vector3};

    fn camera_rotation(roll: f64, pitch: f64, yaw: f64) -> UnitQuaternion<f64> {
        UnitQuaternion::from_euler_angles(roll, pitch, yaw)
    }

    fn assert_cull_keeps_every_exactly_valid_grid_sample(
        rotation: UnitQuaternion<f64>,
        fov: [f64; 2],
        offset: [f64; 2],
    ) {
        let width = 384usize;
        let height = width / 2;
        let max_x = 1199.0;
        let max_y = 799.0;
        let tan_h = (fov[0].to_radians() * 0.5).tan();
        let tan_v = (fov[1].to_radians() * 0.5).tan();
        let forward = rotation.transform_vector(&Vector3::z());
        let forward = [forward.x, forward.y, forward.z];
        let cull = ProjectionRowCull::new(forward, tan_h, tan_v, max_x, max_y, offset).unwrap();
        let world_to_camera = rotation.inverse();

        let mut valid_count = 0usize;
        for y in 0..height {
            let lat = std::f64::consts::FRAC_PI_2
                - ((y as f64 + 0.5) / height as f64) * std::f64::consts::PI;
            let (sin_lat, cos_lat) = lat.sin_cos();
            let culled = !cull.may_intersect_row(sin_lat, cos_lat);

            for x in 0..width {
                let lon = ((x as f64 + 0.5) / width as f64)
                    * std::f64::consts::TAU
                    - std::f64::consts::PI;
                let (sin_lon, cos_lon) = lon.sin_cos();
                let world = Vector3::new(
                    cos_lat * sin_lon,
                    sin_lat,
                    cos_lat * cos_lon,
                );
                let camera = world_to_camera.transform_vector(&world);
                if camera.z <= 1e-9 {
                    continue;
                }
                let nx = camera.x / camera.z / tan_h;
                let ny = camera.y / camera.z / tan_v;
                let sx = (nx + 1.0) * 0.5 * max_x + offset[0] * max_x;
                let sy = (1.0 - ny) * 0.5 * max_y + offset[1] * max_y;
                let exact_valid = sx >= 0.0 && sy >= 0.0 && sx <= max_x && sy <= max_y;
                if exact_valid {
                    valid_count += 1;
                    assert!(!culled, "culled valid sample at ({x},{y})");
                }
            }
        }
        assert!(valid_count > 0, "fixture must exercise accepted samples");
    }

    #[test]
    fn row_cull_never_drops_valid_samples_near_poles_or_longitude_wrap() {
        let rotations = [
            camera_rotation(0.0, 0.0, 0.0),
            camera_rotation(0.0, 1.5533430342749532, 3.12413936106985),
            camera_rotation(0.0, -1.5533430342749532, -3.12413936106985),
            camera_rotation(0.31, 1.2, -3.13),
            camera_rotation(-0.47, -1.1, 3.12),
            camera_rotation(1.4, 0.8, 0.02),
        ];
        let fovs = [[38.0, 31.0], [92.0, 74.0], [128.0, 102.0]];
        let offsets = [[0.0, 0.0], [0.49, -0.49], [-0.49, 0.49], [0.21, -0.33]];

        for rotation in rotations {
            for fov in fovs {
                for offset in offsets {
                    assert_cull_keeps_every_exactly_valid_grid_sample(rotation.clone(), fov, offset);
                }
            }
        }
    }

    #[test]
    fn row_cull_disables_for_degenerate_source_dimensions_or_invalid_inputs() {
        let forward = [0.0, 0.0, 1.0];
        assert!(ProjectionRowCull::new(forward, 0.5, 0.4, 0.0, 10.0, [0.0, 0.0]).is_none());
        assert!(ProjectionRowCull::new(forward, 0.5, 0.4, 10.0, 0.0, [0.0, 0.0]).is_none());
        assert!(ProjectionRowCull::new(forward, f64::NAN, 0.4, 10.0, 10.0, [0.0, 0.0]).is_none());
        assert!(ProjectionRowCull::new(forward, 0.5, 0.4, 10.0, 10.0, [f64::NAN, 0.0]).is_none());
    }
    #[test]
    fn row_cull_rejects_a_polar_row_for_a_level_narrow_fov_camera() {
        let half_fov_rad = 30.0f64.to_radians() * 0.5;
        let tan_half_fov = half_fov_rad.tan();
        let cull = ProjectionRowCull::new(
            [0.0, 0.0, 1.0],
            tan_half_fov,
            tan_half_fov,
            1199.0,
            799.0,
            [0.0, 0.0],
        )
        .unwrap();
        let lat = std::f64::consts::FRAC_PI_2
            - (0.5 / 192.0) * std::f64::consts::PI;
        let (sin_lat, cos_lat) = lat.sin_cos();
        assert!(!cull.may_intersect_row(sin_lat, cos_lat));
    }

}
