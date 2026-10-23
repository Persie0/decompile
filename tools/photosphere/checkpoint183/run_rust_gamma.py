from pathlib import Path
import subprocess,os,re,json,sys
root=Path.cwd(); cargo=root/'toolchain/cargo/bin/cargo';env=os.environ.copy();env.update(RUSTUP_HOME=str(root/'toolchain/rustup'),CARGO_HOME=str(root/'toolchain/cargo'),CARGO_INCREMENTAL='0',CARGO_TARGET_DIR=str(root/'target183'))
r=subprocess.run([str(cargo),'test','--manifest-path','engine/Cargo.toml','--locked','--all-targets'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env)
log=r.stdout;out=root/'research/photosphere/checkpoint183';out.mkdir(parents=True,exist_ok=True);(out/'rust-gamma-default.log').write_text(log)
results=re.findall(r'test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored',log)
summary={'command':'cargo test --locked --all-targets','exit':r.returncode,'passed':sum(int(p)for p,_,_ in results),'suites':len(results),'all_zero_failed_ignored':bool(results)and all(int(f)==0 and int(i)==0 for _,f,i in results)}
(out/'rust-gamma-default.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary))
if r.returncode:print(log[-10000:])
sys.exit(r.returncode)
