#!/usr/bin/env python3
"""Original GCam 8.8.225 full RANSAC: 50 duplicate draws on trial two.

The genuine, SHA-pinned original ARM64 source processing, native two-pair
model/SVD, scoring, full-inlier refit, and robust return run unchanged.
Only imported libc rand() PLT return values are test-injected.

This is NOT a capture-time Bionic RNG seed, does not use a real device,
and does not establish genuine process-global interleaving.
"""
import contextlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "research/photosphere/checkpoint271/native_original_ransac_return.py"
source = BASE.read_text()

# One original normal accepted pair, then *50* rejected equal-index
# attempts (100 imported rand draws), then 548 normal valid pairs.
# This covers original 0x30fdd8-0x30fde4 retry exhaustion on trial 2,
# after the first model has already achieved 25-inlier support.
changes = {
    "controlled_rand_draws=[0,24]*550": (
        "controlled_rand_draws=[0,24]+[0,0]*50+[0,24]*548"
    ),
    'counts[-1]["random_draws_so_far"]==1100': (
        'counts[-1]["random_draws_so_far"]==1198'
    ),
    'post["original_random_draw_count"]==1100': (
        'post["original_random_draw_count"]==1198'
    ),
    '"original_test_rand_stream_identical_pair":True': (
        '"original_test_rand_stream_identical_pair":False'
    ),
}
for previous, replacement in changes.items():
    assert source.count(previous) == 1, (previous, source.count(previous))
    source = source.replace(previous, replacement)

needle = '''            elif pc == 0x30fde8:
                # This native instruction follows the two-draw'''
assert source.count(needle) == 1
source = source.replace(
    needle,
    '''            elif pc == 0x30fde8:
                import unicorn.arm64_const as _check305_arm
                second_addimage.setdefault("checkpoint305_native_selected_pairs", []).append([
                    uc.reg_read(_check305_arm.UC_ARM64_REG_W23),
                    uc.reg_read(_check305_arm.UC_ARM64_REG_W8)
                ])
                second_addimage.setdefault("checkpoint305_pair_end_draw_counts", []).append(
                    len(controlled_rand_calls)
                )
                # This native instruction follows the two-draw''',
)

# Retain unchanged original assertions for the first pair, model
# selection, SVD/refit, the 25 original matches and final return.
namespace = {"__name__": "__main__", "__file__": str(BASE)}
stdout = io.StringIO()
with contextlib.redirect_stdout(stdout):
    exec(compile(source, str(BASE), "exec"), namespace)
log = stdout.getvalue()
start = "CHECKPOINT271_NATIVE_ADDIMAGE_FEATURE_BEGIN\n"
end = "\nCHECKPOINT271_NATIVE_ADDIMAGE_FEATURE_END"
assert log.count(start) == 1 and log.count(end) == 1, log[-1500:]
original = json.loads(log.split(start, 1)[1].split(end, 1)[0])
assert original["elf_sha256"] == (
    "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
)
assert len(original["cases"]) == 2
capture = original["cases"][1]["native_second_actual_addimage"]
pairs = capture["checkpoint305_native_selected_pairs"]
draw_counts = capture["checkpoint305_pair_end_draw_counts"]
assert len(pairs) == 550 and len(draw_counts) == 550, (len(pairs), len(draw_counts))
assert pairs[0] == [0, 24] and pairs[1] == [0, 0], pairs[:3]
assert all(pair == [0, 24] for pair in pairs[2:])
assert draw_counts[:4] == [2, 102, 104, 106], draw_counts[:5]
assert draw_counts[-1] == 1198, draw_counts[-4:]
assert len(capture["native_original_trial_counts"]) == 550
post = capture["native_original_post_loop_entry"]
assert post["original_random_draw_count"] == 1198
assert post["native_completed_trials_w21"] == 550
robust = capture["native_original_robust_return_boundary"]
assert robust["native_robust_return_w0"] == 1, robust
assert robust["native_refit_return"] == "0x3106ac"
assert len(robust["native_refit_output_9_u32"]) == 9

report = {
    "checkpoint": 305,
    "original_elf_sha256": original["elf_sha256"],
    "original_entry": "0x30f860",
    "original_retry_start": "0x30fd60",
    "original_retry_exhaustion_check": "0x30fddc",
    "original_pair_boundary": "0x30fde8",
    "original_return_pc": robust["pc"],
    "original_return_w0": robust["native_robust_return_w0"],
    "original_completed_trial_count": len(capture["native_original_trial_counts"]),
    "original_rand_draws_consumed": post["original_random_draw_count"],
    "original_second_trial_pair": pairs[1],
    "original_second_trial_attempts": (draw_counts[1] - draw_counts[0]) // 2,
    "original_selected_pairs": pairs,
    "original_draw_counts_after_each_pair": draw_counts,
    "original_full_inlier_refit_output_words": robust["native_refit_output_9_u32"],
    "original_best_support": post["native_best_support_w28"],
    "original_native_pipeline_and_svd_executed": True,
    "rand_stream_test_injected_not_bionic": True,
    "real_device_seed_or_interleaving_known": False,
}
assert report["original_second_trial_attempts"] == 50
Path("checkpoint305-original-ransac-retry.json").write_text(
    json.dumps(report, indent=2) + "\n"
)
print("CHECKPOINT305_ORIGINAL_RETRY_SUMMARY", json.dumps({
    k: v for k, v in report.items()
    if k not in ("original_selected_pairs", "original_draw_counts_after_each_pair")
}, sort_keys=True))
print("CHECKPOINT305_ORIGINAL_50_RETRY_550_TRIALS_PASS", len(pairs), post["original_random_draw_count"])
