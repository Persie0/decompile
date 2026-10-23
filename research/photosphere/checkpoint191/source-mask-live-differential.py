#!/usr/bin/env python3
"""Compare the independent owned-mask port to complete original mask calls."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, subprocess

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'checkpoint190'
DRIVER=r'''
#[path = "../src/fixed_point.rs"] mod fixed_point;
#[path = "../src/source_pyramid.rs"] mod source_pyramid;
#[path = "../src/source_mask.rs"] mod source_mask;
use source_pyramid::{SourcePyramid,I16Plane};
use source_mask::{MaskPlane,apply_source_masks};
fn main() {
    let data=std::fs::read(std::env::args().nth(1).unwrap()).unwrap();
    let cases:serde_json::Value=serde_json::from_slice(&data).unwrap();
    let mut results=Vec::new();
    for c in cases.as_array().unwrap() {
        let outputs=c["outputs"].as_array().unwrap();
        let dim=|i:usize,axis:usize| outputs[i]["size"][axis].as_u64().unwrap() as usize;
        let before=|i:usize| outputs[i]["coefficients_before"].as_array().unwrap().iter()
            .flat_map(|r|r.as_array().unwrap()).map(|v|v.as_i64().unwrap()).collect::<Vec<_>>();
        let mut pyramid=SourcePyramid {base_width:dim(0,0),base_height:dim(0,1),
            base_pixels:before(0).iter().map(|&x|x as u8).collect(),
            levels:std::iter::once(None).chain((1..outputs.len()).map(|i|Some(I16Plane {
                width:dim(i,0),height:dim(i,1),pixels:before(i).iter().map(|&x|x as i16).collect()
            }))).collect()};
        let buffers:Vec<Vec<u8>>=(0..outputs.len()).map(|i| {
            let w=dim(i,0);let h=dim(i,1);let stride=w+7;let mut b=vec![0xa7;stride*h];
            for (y,row) in outputs[i]["mask"].as_array().unwrap().iter().enumerate() {
                for (x,v) in row.as_array().unwrap().iter().enumerate() {b[y*stride+x]=v.as_u64().unwrap() as u8;}
            } b
        }).collect();
        let originals=buffers.clone();
        let masks:Vec<_>=(0..outputs.len()).map(|i|MaskPlane {
            width:dim(i,0),height:dim(i,1),stride:dim(i,0)+7,pixels:&buffers[i]
        }).collect();
        let origin=(c["origin"][0].as_u64().unwrap() as usize,c["origin"][1].as_u64().unwrap() as usize);
        let phases:Vec<_>=(0..outputs.len()).map(|i|if i==0 {(0,0)} else {origin}).collect();
        let records=apply_source_masks(&mut pyramid,&masks,&phases,c["threshold"].as_i64().unwrap() as i32).unwrap();
        assert_eq!(buffers,originals);
        let mut levels=vec![pyramid.base_pixels.iter().map(|&x|i32::from(x)).collect::<Vec<_>>()];
        levels.extend(pyramid.levels.iter().skip(1).map(|p|p.as_ref().unwrap().pixels.iter().map(|&x|i32::from(x)).collect::<Vec<_>>()));
        let records:Vec<Vec<[u32;3]>>=records.iter().map(|row|row.iter().map(|r|[r.x,r.y,r.occupancy]).collect()).collect();
        results.push(serde_json::json!({"coefficients":levels,"records":records}));
    }
    println!("{}",serde_json::to_string(&results).unwrap());
}
'''

def main():
    p=argparse.ArgumentParser();p.add_argument('--engine-root',required=True,type=Path);p.add_argument('--reuse-native',action='store_true');args=p.parse_args()
    s=importlib.util.spec_from_file_location('mask_corpus',PRIOR/'native-mask-caller-corpus.py');native=importlib.util.module_from_spec(s);s.loader.exec_module(native)
    if not args.reuse_native:native.main()
    cases=json.loads((PRIOR/'native-mask-caller-cases.json').read_text())
    assert len(cases)==320
    for w,h in [(7,8),(14,13),(19,22)]:
        for pattern in ['island','checker','all','none','edge']:
            for origin in [(0,0),(1,1),(0,1),(1,0)]:
                c=native.probe.run(w,h,3,1,pattern,origin);native.verify(c);cases.append(c)
    cases.append(native.probe.run(3,3,1,0,'checker',(0,0)))
    case_path=HERE/'native-source-mask-live-cases.json';case_path.write_text(json.dumps(cases,separators=(',',':'))+'\n')
    driver=args.engine_root/'examples/checkpoint191_mask_diff.rs';assert not driver.exists();driver.write_text(DRIVER)
    logs=args.engine_root/'docs/validation/checkpoint191';logs.mkdir(parents=True,exist_ok=True)
    try:
        result=subprocess.run(['cargo','run','--locked','--offline','--example',driver.stem,'--',str(case_path)],cwd=args.engine_root,capture_output=True,text=True)
        (logs/'mask-live-driver.txt').write_text(result.stderr)
        assert result.returncode==0,result.stderr[-4000:]
        outputs=json.loads(result.stdout)
    finally:driver.unlink()
    assert not driver.exists() and len(outputs)==len(cases)==381
    summary={'elf_sha256':native.probe.vm.EXPECTED,'cases':len(cases),'coefficient_samples':0,'ordered_boundary_records':0,'all_exact':True,'all_ordered_records_exact':True,'mask_buffers_unchanged':True,'temporary_driver_removed':True,'comparisons':[]}
    for c,out in zip(cases,outputs):
        assert c['error'] is None and c['return_pc']=='0x70000000' and not c['invalid_accesses']
        assert all(o['mask_restored'] and o['padding_unchanged'] for o in c['outputs'])
        expected=[[v for row in o['coefficients_after'] for v in row] for o in c['outputs']]
        expected_records=[o['boundary_records'] for o in c['outputs']]
        assert out['coefficients']==expected and out['records']==expected_records,(c['source_size'],c['threshold'],c['pattern'],c['origin'])
        count=sum(len(row) for row in out['coefficients']);summary['coefficient_samples']+=count
        summary['ordered_boundary_records']+=sum(len(row) for row in out['records'])
        summary['comparisons'].append({'source_size':c['source_size'],'threshold':c['threshold'],'pattern':c['pattern'],'origin':c['origin'],'samples':count,'exact':True,
            'native_sha256':hashlib.sha256(json.dumps(expected,separators=(',',':')).encode()).hexdigest(),
            'rust_sha256':hashlib.sha256(json.dumps(out['coefficients'],separators=(',',':')).encode()).hexdigest(),
            'native_records_sha256':hashlib.sha256(json.dumps(expected_records,separators=(',',':')).encode()).hexdigest(),
            'rust_records_sha256':hashlib.sha256(json.dumps(out['records'],separators=(',',':')).encode()).hexdigest()})
    (HERE/'source-mask-live-differential.json').write_text(json.dumps(summary,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k!='comparisons'}))

if __name__=='__main__':main()
