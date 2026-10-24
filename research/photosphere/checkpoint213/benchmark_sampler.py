#!/usr/bin/env python3
"""Local sampler microbenchmark; not a whole-stitch or physical-device timing.

Pass the app, a baseline git ref and rustc. Former functions are extracted from
that baseline; the new function is imported from the live native_warp module.
"""
import argparse,json,pathlib,subprocess,tempfile,statistics,platform
def function(source,name):
    start=source.index('fn '+name+'(');body=source.index('{',start);depth=1;end=body+1
    while depth:
        depth+=(source[end]=='{')-(source[end]=='}');end+=1
    return '#[inline(always)]\n'+source[start:end]
def main():
    p=argparse.ArgumentParser();p.add_argument('--app',type=pathlib.Path,required=True);p.add_argument('--baseline',required=True);p.add_argument('--rustc',required=True);a=p.parse_args();app=a.app.resolve()
    old=subprocess.check_output(['git','show',a.baseline+':src/stitch.rs'],cwd=app,text=True)
    code='#[path='+json.dumps(str(app/'src/native_warp.rs'))+'] mod native_warp;\n'
    code+=function(old,'bilinear_sample_raw_native')+'\n'+function(old,'bilinear_sample_raw')+'\n'
    code+='''
use std::{hint::black_box,time::Instant};
fn main() {
    let w=320usize;let h=240usize;
    let raw:Vec<u8>=(0..w*h*3).map(|i| ((i*73+i/17*137)&255) as u8).collect();
    let points:Vec<(f32,f32)>=(0..1_000_000usize).map(|i| (((i*3571)%((w-1)*1024)) as f32/1024.,((i*7919)%((h-1)*1024)) as f32/1024.)).collect();
    for mode in [false,true,true,false,false,true,true,false] {
        let started=Instant::now();let mut sum=0u64;
        for &(x,y) in &points {
            if mode {let p=native_warp::sample_rgb(black_box(&raw),w,h,w*3,black_box(x),black_box(y));sum+=p[0] as u64+p[1] as u64+p[2] as u64;}
            else {let p=bilinear_sample_raw_native(black_box(&raw),w,h,w*3,black_box(x as f64),black_box(y as f64));sum+=p[0] as u64+p[1] as u64+p[2] as u64;}
        }
        println!("{} {} {}",if mode {"new"}else{"former"},started.elapsed().as_secs_f64()*1000.,black_box(sum));
    }
}
'''
    with tempfile.TemporaryDirectory(prefix='gcam213-bench-') as t:
        source=pathlib.Path(t)/'bench.rs';binary=pathlib.Path(t)/'bench';source.write_text(code)
        subprocess.run([a.rustc,'--edition','2021','-O',str(source),'-o',str(binary)],check=True,capture_output=True)
        output=subprocess.check_output([str(binary)],text=True)
    samples={m:[] for m in ['former','new']}
    for line in output.splitlines():
        mode,milliseconds,checksum=line.split();samples[mode].append(dict(milliseconds=float(milliseconds),checksum=int(checksum)))
    medians={m:statistics.median(s['milliseconds'] for s in rows) for m,rows in samples.items()}
    result=dict(scope='Local scalar RGB sampler microbenchmark only; one million samples per trial, ABBA twice, release rustc -O. No phone or whole-stitch speed claim.',platform=platform.platform(),baseline_ref=a.baseline,samples=samples,median_ms=medians,speedup=medians['former']/medians['new'])
    pathlib.Path(__file__).with_name('sampler-benchmark.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
