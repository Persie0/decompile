#!/usr/bin/env python3
"""Run already-built private stitch_speed fixtures in ABBA order, preserving CPU and wall data."""
import argparse,hashlib,json,os,pathlib,resource,subprocess,time
ap=argparse.ArgumentParser();ap.add_argument("before");ap.add_argument("after");ap.add_argument("output");ap.add_argument("--width",default=4096,type=int);a=ap.parse_args()
items=[]
for label in ["before","after","after","before"]:
    binary=pathlib.Path(getattr(a,label)).resolve();start=resource.getrusage(resource.RUSAGE_CHILDREN);now=time.perf_counter()
    result=subprocess.run([str(binary)],env={**os.environ,"BENCH_WIDTH":str(a.width)},capture_output=True,text=True,check=True)
    end=resource.getrusage(resource.RUSAGE_CHILDREN)
    report=json.loads(result.stdout.splitlines()[-1]);report.update(label=label,binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),wall_seconds=time.perf_counter()-now,user_cpu_seconds=end.ru_utime-start.ru_utime,system_cpu_seconds=end.ru_stime-start.ru_stime)
    items.append(report);pathlib.Path(a.output).write_text(json.dumps({"order":"ABBA","results":items},indent=2)+"\n")
    print(label,"CPU",round(report["user_cpu_seconds"]+report["system_cpu_seconds"],3),"wall",round(report["wall_seconds"],3),flush=True)
hashes={h for item in items for h in item["decoded_pixel_hashes"]};assert len(hashes)==1,hashes
print("All20 full-render decoded digests match",flush=True)
