#!/usr/bin/env python3
"""Offline audit of optional checkpoint307 Frida process-wide rand/srand JSONL.

Accepts Frida's {"type":"send","payload":{...}} records or raw
checkpoint307 event dictionaries, one per line. Never interprets
missing events as absence of rand/srand: probes may attach late, cap,
lose messages or disturb concurrency.

No device data is bundled. --self-test uses entirely synthetic events.
"""
import argparse
import json
from collections import Counter,defaultdict
from pathlib import Path


def read_events(path):
    events=[]
    for line_number,line in enumerate(path.read_text().splitlines(),1):
        try:
            obj=json.loads(line)
        except json.JSONDecodeError:
            continue
        event=obj.get("payload") if obj.get("type")=="send" else obj
        if not isinstance(event,dict) or event.get("checkpoint")!=307:
            continue
        events.append(event)
    if not events:
        raise ValueError("No checkpoint307 events found. Did the Frida probe attach?")
    return events


def audit(events):
    count=Counter()
    consumers=Counter()
    per_thread=defaultdict(lambda: {"line_candidate_calls":0,"ransac_calls":0,"sequence": []})
    rand_results=[]
    srand_events=[]
    capped=False
    seqs=[]
    for e in events:
        kind=e.get("kind")
        if not isinstance(kind,str):
            raise ValueError("Event missing kind")
        count[kind]+=1
        if kind=="trace-cap-exceeded":
            capped=True
            continue
        seq=e.get("sequence")
        if seq is not None:
            if not isinstance(seq,int) or seq<1:
                raise ValueError("Invalid sequence number")
            seqs.append(seq)
        tid=e.get("thread_id")
        if tid is not None:
            tid=str(tid)
            if kind=="line-candidate-call":
                per_thread[tid]["line_candidate_calls"]+=1
            if kind=="line-ransac-call":
                per_thread[tid]["ransac_calls"]+=1
            if kind in ("line-candidate-call","line-ransac-call"):
                per_thread[tid]["sequence"].append(kind)
        if kind=="libc-rand-return":
            word=e.get("rand_w0")
            if not isinstance(word,int) or not (0<=word<=0x7fffffff):
                raise ValueError("Invalid libc rand output")
            consumer=e.get("consumer","unclassified")
            if not isinstance(consumer,str):
                raise ValueError("Invalid RNG consumer")
            consumers[consumer]+=1
            rand_results.append({
                "sequence":seq,
                "thread_id":tid,
                "consumer":consumer,
                "rand_w0":word,
                "caller":e.get("original_caller_offset"),
            })
        if kind=="libc-srand-call":
            seed=e.get("srand_seed_w0")
            if not isinstance(seed,int) or not (0<=seed<=0xffffffff):
                raise ValueError("Invalid libc srand input")
            srand_events.append({"sequence":seq,"thread_id":tid,"seed":seed})
    # A consecutive global JS sequence is not sufficient to establish
    # a process-wide cross-thread happens-before relation.
    sorted_seq=sorted(seqs)
    missing=(
        sum(max(0,b-a-1) for a,b in zip(sorted_seq,sorted_seq[1:]))
        +max(0,sorted_seq[0]-1)
        if sorted_seq else 0
    )
    return {
        "checkpoint":307,
        "event_count":len(events),
        "kind_counts":dict(sorted(count.items())),
        "libc_rand_result_count":len(rand_results),
        "libc_srand_call_count":len(srand_events),
        "libc_rand_consumers":dict(sorted(consumers.items())),
        "libc_srand_seeds":srand_events,
        "thread_line_vs_ransac_entry":{
            k:v for k,v in sorted(per_thread.items())
        },
        "recorded_sequence_gap_count":missing,
        "trace_cap_exceeded":capped,
        "may_be_incomplete_even_without_cap":True,
        "rand_outputs_seen":rand_results,
        "device_binary_sha_verified_by_script":False,
        "cross_thread_total_order_proven":False,
        "original_device_full_output_parity_proven":False,
    }


def self_test():
    events=[
        {"checkpoint":307,"kind":"libc-interceptors-ready","sequence":1,"thread_id":1},
        {"checkpoint":307,"kind":"line-candidate-call","sequence":2,"thread_id":1},
        {"checkpoint":307,"kind":"libc-rand-return","sequence":3,"thread_id":1,
         "consumer":"line-candidate-draw","rand_w0":2147483647,"original_caller_offset":"0x313950"},
        {"checkpoint":307,"kind":"line-ransac-call","sequence":4,"thread_id":1},
        {"checkpoint":307,"kind":"libc-rand-return","sequence":5,"thread_id":1,
         "consumer":"ransac-first-draw","rand_w0":42,"original_caller_offset":"0x30fd64"},
        {"checkpoint":307,"kind":"libc-rand-return","sequence":6,"thread_id":2,
         "consumer":"other-library-or-unknown","rand_w0":9,"original_caller_offset":None},
        {"checkpoint":307,"kind":"libc-rand-return","sequence":7,"thread_id":1,
         "consumer":"ransac-second-draw","rand_w0":17,"original_caller_offset":"0x30fd70"},
        {"checkpoint":307,"kind":"libc-srand-call","sequence":8,"thread_id":1,
         "srand_seed_w0":4321,"original_caller_offset":None},
    ]
    r=audit(events)
    assert r["event_count"]==8
    assert r["libc_rand_result_count"]==4
    assert r["libc_srand_call_count"]==1
    assert r["libc_rand_consumers"]["other-library-or-unknown"]==1
    assert r["recorded_sequence_gap_count"]==0
    assert r["thread_line_vs_ransac_entry"]["1"]["sequence"]==[
        "line-candidate-call","line-ransac-call"]
    assert not r["trace_cap_exceeded"]
    assert r["may_be_incomplete_even_without_cap"]
    assert not r["cross_thread_total_order_proven"]
    capped=audit(events+[{"checkpoint":307,"kind":"trace-cap-exceeded","last_seq":9}])
    assert capped["trace_cap_exceeded"]
    gap=audit(events[:3]+events[4:])
    assert gap["recorded_sequence_gap_count"]==1
    for bad in (-1,2147483648,"bad"):
        invalid=[{"checkpoint":307,"kind":"libc-rand-return","rand_w0":bad}]
        try:audit(invalid)
        except ValueError:pass
        else:raise AssertionError("unvalidated rand word")
    print("CHECKPOINT307_OFFLINE_FRIDA_AUDITOR_SELF_TEST_PASS",len(events),len(rand_results if False else r["rand_outputs_seen"]))


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--input",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    if args.self_test:
        self_test()
        return
    if args.input is None:
        p.error("--input trace.jsonl is required unless --self-test is specified")
    report=audit(read_events(args.input))
    if args.output:
        args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="rand_outputs_seen"},indent=2,sort_keys=True))


if __name__=="__main__":
    main()
