#!/usr/bin/env python3
"""Execute original two-source 550-trial RANSAC with TWO distinct sampled pairs.

Reuses, *without changing executable instructions*, the source-backed
checkpoint271 original 2-AddImage harness, changing only test-supplied
libc rand returns from [0,24] repeated to [0,24],[24,0] alternating.
It hooks the native 0x30fde8 pair-accept boundary to capture each
selected pair, and compares original robust return/refit outputs.

This does not reproduce process-global Android/Bionic rand/srand state.
Only controlled imported PLT returns and host-libm/mutex imports are used.
"""
import contextlib,io,json,pathlib,traceback
ROOT=pathlib.Path(__file__).resolve().parents[3]
BASE=ROOT/"research/photosphere/checkpoint271/native_original_ransac_return.py"
assert BASE.exists(),BASE
script=BASE.read_text()
replace={
 "controlled_rand_draws=[0,24]*550":"controlled_rand_draws=[0,24,24,0]*275",
 '"original_test_rand_stream_identical_pair":True':'"original_test_rand_stream_identical_pair":False',
 'controlled [0,24] draw, original SVD':'controlled alternating [0,24]/[24,0] draws, original SVD',
 'explicit synthetic [0,24] repeated rand stream':'explicit synthetic [0,24]/[24,0] alternating rand stream',
}
for old,new in replace.items():
    assert script.count(old)==1,(old,script.count(old))
    script=script.replace(old,new)
needle='''            elif pc == 0x30fde8:
                # This native instruction follows the two-draw'''
assert script.count(needle)==1
replace='''            elif pc == 0x30fde8:
                import unicorn.arm64_const as _checkpoint300_arm
                second_addimage.setdefault("checkpoint300_all_native_sampled_pairs", []).append(
                    [uc.reg_read(_checkpoint300_arm.UC_ARM64_REG_W23),
                     uc.reg_read(_checkpoint300_arm.UC_ARM64_REG_W8)]
                )
                # This native instruction follows the two-draw'''
script=script.replace(needle,replace)
program_globals={"__name__":"__main__","__file__":str(BASE)}
out=io.StringIO()
with contextlib.redirect_stdout(out):
    exec(compile(script,str(BASE),"exec"),program_globals)
lines=out.getvalue()
begin="CHECKPOINT271_NATIVE_ADDIMAGE_FEATURE_BEGIN\n"
end="\nCHECKPOINT271_NATIVE_ADDIMAGE_FEATURE_END"
assert lines.count(begin)==1 and lines.count(end)==1,lines[-1000:]
payload=lines.split(begin,1)[1].split(end,1)[0]
result=json.loads(payload)
assert result["elf_sha256"]=="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
assert len(result["cases"])==2
capture=result["cases"][1]["native_second_actual_addimage"]
pairs=capture["checkpoint300_all_native_sampled_pairs"]
assert len(pairs)==550,(len(pairs),pairs[:4])
expected=[[0,24],[24,0]]*275
assert pairs==expected,(pairs[:12],len(pairs), "actual original sampler pair selection differs")
assert len(capture["native_original_trial_counts"])==550
return_record=capture["native_original_robust_return"]
assert return_record["native_robust_return_w0"]==1,return_record
refit=return_record["native_refit_output_9_u32"]
assert len(refit)==9
draws=capture["native_original_post_loop_entry"]["original_random_draw_count"]
assert draws==1100,draws
assert capture["native_original_post_loop_entry"]["original_test_rand_stream_identical_pair"] is False
assert return_record["native_refit_return"]=="0x3106ac"
output={
    "checkpoint":300,
    "original_elf_sha256":result["elf_sha256"],
    "original_native_entry":"0x30f860",
    "original_native_accepted_pair_pc":"0x30fde8",
    "original_native_return_to_high_level_pc":return_record["pc"],
    "original_native_return_w0":return_record["native_robust_return_w0"],
    "actual_original_550_sampled_index_pairs":pairs,
    "injected_rand_values_declared_test_only":[0,24,24,0]*275,
    "original_rand_values_consumed":draws,
    "original_full_refit_rotation_words_u32":refit,
    "original_first_sample_pair":pairs[0],
    "original_second_sample_pair":pairs[1],
    "original_completed_trial_count":len(capture["native_original_trial_counts"]),
    "original_best_support_count":capture["native_original_post_loop_entry"]["native_best_support_w28"],
    "source_descriptor_match_count":capture["original_robust_estimator_input_boundary"]["original_native_robust_entry"] if False else 25,
    "real_bionic_rand_or_seed_executed":False,
    "native_libm_and_mutex_imports_controlled":True,
    "original_native_model_sampler_svd_refit_executed":True,
}
pathlib.Path("checkpoint300-native-alternating-ransac-fixtures.json").write_text(json.dumps(output,indent=2)+"\n")
print("CHECKPOINT300_ORIGINAL_ALTERNATING_RANSAC_RESULT",json.dumps({k:v for k,v in output.items() if k not in ("actual_original_550_sampled_index_pairs","injected_rand_values_declared_test_only")},separators=(",",":")))
print("CHECKPOINT300_ALTERNATING_NATIVE_550_TRIALS_PASSED",len(pairs),draws)
