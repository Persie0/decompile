// Scratch oracle for the current clean-room OUTPUT projection functions.
// Run through the temporary Cargo manifest under /tmp/gcam215-output-rust.
use photosphere::{
    google_equirect_pixel_to_ray, google_equirect_ray_to_pixel,
    google_fisheye_project, google_fisheye_unproject,
    google_linear_intrinsics_from_fov, google_linear_project, google_linear_unproject,
};
use serde_json::{json, Value};
fn points(w:u32,h:u32)->Vec<[f32;2]>{let cx=(w as f32-1.0)*0.5;let cy=(h as f32-1.0)*0.5;vec![[0.0,0.0],[cx,cy],[(w-1) as f32,(h-1) as f32],[w as f32*0.25,h as f32*0.25]]}
fn main(){
 let mut output=Vec::<Value>::new();
 for xy in points(512,256){let ray=google_equirect_pixel_to_ray(512,xy[0],xy[1]);let back=ray.and_then(|r|google_equirect_ray_to_pixel(512,r));output.push(json!({"kind":"equirect","input_pixel":xy,"ray":ray,"roundtrip_pixel":back}));}
 for ray in [[0.0f32,0.0,-1.0],[0.5,0.3,-0.8],[-0.4,-0.6,-0.7],[0.0,1.0,0.0]]{output.push(json!({"kind":"equirect","input_ray":ray,"pixel":google_equirect_ray_to_pixel(512,ray)}));}
 for (fov,w,h) in [(120.0f32,512u32,682u32),(160.0,512,384)]{
   let c=google_linear_intrinsics_from_fov(fov,w,h).unwrap();
   for xy in points(w,h){let ray=google_linear_unproject(xy,1.0/c.fx,1.0/c.fy,c.cx,c.cy);let back=ray.and_then(|r|google_linear_project(r,c.fx,c.fy,c.cx,c.cy,w,h));output.push(json!({"kind":"linear","fov":fov,"size":[w,h],"intrinsics":{"fx":c.fx,"fy":c.fy,"cx":c.cx,"cy":c.cy},"input_pixel":xy,"ray":ray,"roundtrip_pixel":back}));}
 }
 for xy in points(512,512){let ray=google_fisheye_unproject(xy,180.0,512,512);let back=ray.and_then(|r|google_fisheye_project(r,180.0,512,512));output.push(json!({"kind":"fisheye","fov":180,"size":[512,512],"input_pixel":xy,"ray":ray,"roundtrip_pixel":back}));}
 println!("{}",serde_json::to_string_pretty(&output).unwrap());
}
