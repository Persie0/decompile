#!/usr/bin/env python3
"""Component-only query benchmark; black_box prevents cross-call simplification, unlike full rendering."""
import argparse,pathlib,subprocess,tempfile
ap=argparse.ArgumentParser();ap.add_argument("source",type=pathlib.Path);ap.add_argument("--rustc",default="rustc");a=ap.parse_args()
s=a.source.read_text();start=s.index("#[derive(Clone)]\npub(crate) struct SeamMap");end=s.index("    #[inline]\n    pub(crate) fn source_weight(\n",start)
main='\nuse std::{time::Instant,hint::black_box};\n#[derive(Clone,Default)]pub(crate) struct CropGeometry;\nfn main(){\n let w=800;let h=400;\n let labels=(0..w*h).map(|i| ((i%w/130+i/w/100)%6) as u16).collect();\n let map=SeamMap{width:w,height:h,labels,distance:vec![0;w*h],blend_radius:0.0,graph_cuts:0,crop:CropGeometry};\n for ns in [1,2,3] {\n  let mut checks=Vec::new();\n  for cached in [false,true,false,true] {\n   let now=Instant::now();let mut sum=0.0;\n   for i in 0..200000usize {\n    let x=(i*17)%4096;let y=(i*31)%2048;\n    let mut sample=map.pixel_weights(x,y,4096,2048,4);\n    for source in 0..ns {for level in 0..10 {\n     let v=if cached {sample.source_weight(black_box(source),black_box(level))}else{map.source_weight_level(black_box(x),black_box(y),4096,2048,black_box(source),black_box(level),4)};\n     sum+=black_box(v);\n    }}\n   }\n   checks.push(sum.to_bits());\n   println!("sources={ns} cached={cached} elapsed_ms={:.3} sum={sum}",now.elapsed().as_secs_f64()*1000.0);\n  }\n  assert!(checks.iter().all(|s| *s==checks[0]));\n }\n}\n'
with tempfile.TemporaryDirectory(prefix="mask-weight-probe-") as td:
 p=pathlib.Path(td);(p/"bench.rs").write_text(main+s[start:end]+"}\n")
 subprocess.run([a.rustc,"--cfg","test","--edition=2021","-O",str(p/"bench.rs"),"-o",str(p/"bench")],check=True)
 subprocess.run([str(p/"bench")],check=True)
