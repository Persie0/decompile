#!/usr/bin/env python3
"""Validate actual original ARM64 detector/converter/shifted-image matcher outputs.

Distinct native image byte buffers, full original 0x126188 extraction for
both, and original 0x1263f0 SSD matching in both directions. Both share
identity-pose rosette index zero: not full AddImage two-camera registration.
"""
import json
import math
import struct
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"checkpoint251"))
from validate_original_matcher_output import validate as validate_first_original

START="CHECKPOINT276_NATIVE_ADDIMAGE_FEATURE_BEGIN"
END="CHECKPOINT276_NATIVE_ADDIMAGE_FEATURE_END"

def run(path):
    src=Path(path).read_text()
    assert START in src and END in src,"native result markers missing"
    value=json.loads(src.split(START,1)[1].split(END,1)[0].strip())
    first_validated=validate_first_original(value)
    assert len(value["cases"])==len(first_validated)==2
    results=[]
    for first, validated in zip(value["cases"],first_validated):
        name=first["name"]
        assert validated["name"]==name
        pixels_a=first["synthetic_pixels"]
        pixels_b=first["second_synthetic_pixels"]
        assert pixels_b["distinct_from_first"]
        assert pixels_a["shape"]==pixels_b["shape"]
        assert pixels_a["checksum_u64"]!=pixels_b["checksum_u64"]
        second=first["native_second_frame"]
        assert second["original_wrapper"]=="0x126188"
        assert second["original_matcher_output"]["outer"]["byte_count"]==3*48
        assert len(second["original_converter_features"])==3
        assert len(second["original_detector_level_counts"])==3
        totals=[]
        for index, level in enumerate(second["original_matcher_output"]["levels"]):
            conv=second["original_converter_features"][index]
            # The shared hook labels converter callbacks globally: first\n            # extraction levels 0..2, second extraction callbacks 3..5.\n            # The native second output vector itself is indexed 0..2.\n            assert conv["level"]==index+3
            assert level["native_converter_count"]==conv["count"]
            assert level["output_bin_boundary_vector"]["byte_count"]==120
            bins=level["candidate_boundaries_i32"]
            assert len(bins)==30
            assert bins==sorted(bins)
            f=level["output_feature_vector"]
            if conv["count"]:
                assert f["classification"]=="bounded"
                assert f["byte_count"]==conv["count"]*64
                permutation=level["original_converter_permutation"]
                assert sorted(permutation)==list(range(conv["count"]))
            else:
                assert f["byte_count"]==0
                assert bins==[-1]*30
            totals.append(conv["count"])
        assert totals[0]>0, (name,"second original detector extracted zero features")
        matches=first["native_distinct_frame_matches"]
        assert len(matches)==2
        forward,reverse=matches
        assert [forward["source"],forward["target"]]==["original","shifted_x_plus_1"]
        assert [reverse["source"],reverse["target"]]==["shifted_x_plus_1","original"]
        for record_set in matches:
            assert record_set["original_native_matcher"]=="0x1263f0"
            assert record_set["record_stride_bytes"]==20
            assert record_set["coordinates_verified_against_original_native_vectors"]
            assert record_set["count"]==len(record_set["records_u32"])
            assert 0<=record_set["count"]<=record_set["source_native_feature_count"]
            assert record_set["source_native_feature_count"]>0
            assert record_set["target_native_feature_count"]>0
            for row in record_set["records_u32"]:
                assert len(row)==5
                ssd=struct.unpack("<f",struct.pack("<I",row[4]))[0]
                assert math.isfinite(ssd) and ssd>=0
        native=first["native_second_actual_addimage"]
        assert native["reached_second_wrapper_return"]
        assert native["original_return_callsite"]=="0x11d9cc"
        assert native["original_feature_provider_appends"]==[2,2]
        assert native["original_provider_counts"]==[2,2]
        assert len(native["original_owner_ptrs"])==2
        assert len(set(native["original_owner_ptrs"]))==2
        assert len(native["original_converter_features"])==3
        assert len(native["original_detector_level_counts"])==3
        assert native["original_converter_features"][0]["count"]>0
        assert native["original_sorted_output"]["outer"]["byte_count"]==144
        assert [x["count"] for x in native["original_converter_features"]]==totals
        for a,b in zip(native["original_rosette_camera_vectors"],
                       native["original_rosette_pose_vectors"]):
            assert a[1]-a[0]==16
            assert b[1]-b[0]==72
        for rosette in native["index0_1_rosette_camera_words"]:
            assert len(rosette)==2 and rosette[0]==rosette[1]
        boundary=native["post_extractor_registration_boundary"]
        assert boundary["pc"] in ("0x11db88","0x11dccc","0x11dd00")
        assert boundary["status"]=="original_high_level_matcher_entered_raw_matches_retained"
        if boundary["pc"]=="0x11db88":
            args=boundary["original_arguments_x0_to_x7"]
            assert len(args)==8
            assert boundary["bl_target"]=="0x120600"
            assert args["x3"]!=0 and args["x5"]!=0
            assert args["x6"]!=0 and args["x7"]!=0
            assert args["x1"]!=0 and args["x3"]!=args["x5"]
            assert boundary["original_estimator_matcher_configuration"]==args["x0"]
            assert boundary["original_first_owner_ptr"]==native["original_owner_ptrs"][0]
            assert boundary["original_second_owner_ptr"]==native["original_owner_ptrs"][1]
            assert len(native["native_gate_entries"])>=1
            assert len(native["native_gate_returns"])>=1
        ctor=first["original_robust_config_factory_lineage"]
        assert ctor["original_constructor"]=="0x11d0f0"
        assert ctor["original_factory"]=="0x11c8f0"
        assert ctor["factory_allocated_bytes"]==0xc8
        assert ctor["point_row_cap"]==35
        assert ctor["first_config_words_u32"][0]==35
        assert boundary["original_estimator_matcher_configuration"]==ctor["original_config_ptr"]
        raw=native["original_high_level_matcher_raw_records"]
        assert raw["original_function"]=="0x120600"
        assert raw["original_low_level_matcher"]=="0x1263f0"
        assert raw["post_native_multilevel_match_pc"]=="0x1206e4"
        assert raw["native_robust_config_ptr"]==ctor["original_config_ptr"]
        assert raw["native_point_row_cap"]==35
        assert raw["native_ransac_not_executed"]
        records=raw["original_raw_match_records_u32"]
        assert len(records)==matches[0]["count"]
        assert records==matches[0]["records_u32"]
        assert raw["native_vector_byte_count"]==len(records)*20
        decision=native["original_native_robust_threshold_branch"]
        assert decision["original_match_count"]==len(records)
        assert decision["original_minimum_raw_matches"]==7
        assert decision["original_robust_config_pointer"]==ctor["original_config_ptr"]
        assert not decision["sampler_called"] and not decision["refit_called"]
        if len(records)<7:
            assert decision["native_instruction_pc"]=="0x12070c"
            assert decision["branch"]=="below_minimum_native_matches"
        else:
            assert decision["native_instruction_pc"]=="0x1208a0"
            assert decision["branch"]=="at_or_above_minimum_native_matches"
        if decision["native_instruction_pc"]=="0x1208a0":
            data=native["original_robust_estimator_input_boundary"]
            assert data["pc"]=="0x120914"
            assert data["original_native_robust_entry"]=="0x30f860"
            assert data["original_preprocessor"]=="0x127bac"
            assert data["preprocessor_executed"]
            assert not data["robust_estimator_called"]
            params=data["original_robust_estimator_args"]
            assert params["w3"]==1
            assert params["x2"]==ctor["original_config_ptr"]+4
            for field in ("first_original_ray_vector","second_original_ray_vector"):
                vec=data[field]
                assert vec["byte_count"]>0 and vec["byte_count"]<=131072
                assert len(bytes.fromhex(vec["raw_hex"]))==vec["byte_count"]
                import hashlib
                assert hashlib.sha256(bytes.fromhex(vec["raw_hex"])).hexdigest()==vec["sha256"]
        else:
            assert "original_robust_estimator_input_boundary" not in native
        if len(records)>=7:
            entry=native["native_robust_estimator_original_entry"]
            assert entry["pc"]=="0x30f860"
            assert entry["original_caller"]=="0x120914"
            assert entry["first_ray_vector_length_bytes"]==300
            assert entry["second_ray_vector_length_bytes"]==300
            original_args=native["original_robust_estimator_input_boundary"][
                "original_robust_estimator_args"]
            for k in ("x0","x1","x2","w3","x4","x5","x6"):
                assert entry[k]==original_args[k],(name,k,entry,original_args)
            sampling=native["native_original_first_sampling_instruction"]
            assert sampling["original_robust_estimator_entry_seen"]
            assert sampling["original_native_estimator"]=="0x30f860"
            assert sampling["original_rand_plt"]=="0x3fbf30"
            assert sampling["pc"] in ("0x30fd54","0x3fbf30")
            assert sampling["rand_consumed"]
            selected=native["native_original_controlled_pair"]
            assert selected["pc"]=="0x30fde8"
            assert selected["original_estimator"]=="0x30f860"
            assert selected["original_sample_loop_entry"]=="0x30fd54"
            assert selected["selected_first_index_w23"]==0
            assert selected["selected_second_index_w8"]==24
            assert len(selected["controlled_draws"])==2
            assert [x["returned_w0"] for x in selected["controlled_draws"]]==[0,24]
            assert selected["controlled_source_values"]==[0,24]
            assert selected["actual_android_rand_values_unknown"]
            svd=native["native_original_two_pair_svd_entry"]
            assert svd["pc"]=="0x31082c"
            assert svd["original_svd"]=="0x31082c"
            assert svd["input_from_original_two_pair_sampler"]
            assert svd["selected_pair"]==[0,24]
            assert svd["native_svd_executed"]
            returned=svd["native_original_svd_return"]
            assert returned["pc"]==returned["expected_return_pc"]
            assert returned["pc"]==hex(svd["registers"]["x30"])
            assert returned["x0_output_48_bytes_hex"] is not None
            assert len(bytes.fromhex(returned["x0_output_48_bytes_hex"]))==48
            # Original 0x31082c writes 9 U + 9 V + 3 singular values,
            # followed by a u32 status in 88 bytes (see native standalone
            # probes). Validate the complete original output, not just U.
            full=bytes.fromhex(returned["x0_full_svd_88_bytes_hex"])
            assert len(full)==88,(name,len(full))
            svd_values=struct.unpack("<21f",full[:84])
            svd_status=struct.unpack("<I",full[84:88])[0]
            assert svd_status==0,(name,"native SVD did not return success",svd_status)
            assert all(math.isfinite(v) for v in svd_values),name
            singular=svd_values[18:21]
            assert singular[0]>=singular[1]>=singular[2]>=0,(name,singular)
            for factor_offset in (0,9):
                matrix=svd_values[factor_offset:factor_offset+9]
                for i in range(3):
                    for j in range(3):
                        dot=sum(matrix[k*3+i]*matrix[k*3+j] for k in range(3))
                        assert abs(dot-(1.0 if i==j else 0.0))<1.0e-3,(
                            name,"native SVD orthogonality",factor_offset,i,j,dot)
            fixture=json.loads((HERE.parent/"checkpoint263"/
                "native-original-svd-input-compact.json").read_text())
            assert svd["x1_96_bytes_hex"][:72]==fixture["native_svd_input_covariance_hex"]
            assert returned["x1_after_96_bytes_hex"] is not None
            assert len(bytes.fromhex(returned["x1_after_96_bytes_hex"]))==96
            assert not returned["native_ransac_score_executed"]
            assert not returned["native_refit_executed"]
            assert not svd["native_ransac_score_executed"]
            assert not svd["native_refit_executed"]
            registers=svd["registers"]
            assert registers["x0"] and registers["x1"] and registers["x30"]
            assert svd["x0_48_bytes_hex"] and len(bytes.fromhex(svd["x0_48_bytes_hex"]))==48
            assert svd["x1_96_bytes_hex"] and len(bytes.fromhex(svd["x1_96_bytes_hex"]))==96
            assert svd["sp_512_bytes_hex"] and len(bytes.fromhex(svd["sp_512_bytes_hex"]))==512
            covariance=struct.unpack("<9f",bytes.fromhex(svd["x1_96_bytes_hex"])[:72//2])
            assert all(math.isfinite(x) for x in covariance),(name,covariance)
            assert any(x!=0 for x in covariance),(name,"native covariance all zero")
            svd["input_covariance_f32"]=list(covariance)
            print("CHECKPOINT276_ORIGINAL_COVARIANCE",name,list(covariance))
            print("CHECKPOINT276_ORIGINAL_SVD_RETURN",name,returned["pc"],
                  returned["x0_full_svd_88_bytes_hex"],flush=True)
            model=native["native_original_candidate_boundary"]
            assert model["pc"] in ("0x3100c4","0x3103dc")
            assert model["native_svd_return_pc"]==returned["pc"]
            assert model["selected_pair"]==[0,24]
            assert not model["native_support_scoring_executed"]
            assert not model["native_refit_executed"]
            if model["candidate_determinant_gate_accepted"]:
                assert model["pc"]=="0x3100c4"
                assert model["candidate_matrix_register_order"]==[1,2,16,7,4,3,5,6,0]
                words=model["candidate_matrix_f32_u32"]
                assert len(words)==9
                assert all(0<=v<=0xffffffff for v in words)
                actual=struct.unpack("<9f",struct.pack("<9I",*words))
                assert all(math.isfinite(x) for x in actual)
                assert list(actual)==model["candidate_matrix_f32"]
                determinant=(actual[0]*(actual[4]*actual[8]-actual[5]*actual[7])
                           - actual[1]*(actual[3]*actual[8]-actual[5]*actual[6])
                           + actual[2]*(actual[3]*actual[7]-actual[4]*actual[6]))
                assert abs(determinant-1.0)<=1.0e-3,(name,"native candidate determinant",determinant)
                print("CHECKPOINT276_ORIGINAL_CANDIDATE_BITS",name,words,flush=True)
                gate=native["native_original_sampled_pair_gate"]
                assert gate["pc"]=="0x3101c4" and gate["controlled_pair"]==[0,24]
                assert gate["both_sampled_pairs_passed"]==(
                    gate["native_reduced_w8"]&1==0)
                assert gate["original_branch_if_pass"]=="0x3101dc"
                assert gate["original_branch_if_fail"]=="0x3101c8"
                first_trial=native["native_original_first_trial_complete"]
                assert first_trial["pc"]=="0x3103d8"
                assert first_trial["first_trial_only"]
                assert first_trial["native_sample_gate_passed"]==gate["both_sampled_pairs_passed"]
                assert first_trial["other_rng_draws_consumed"]==0
                assert first_trial["native_trial_counter_before_increment_w21"]==0
                assert not first_trial["native_refit_executed"]
                assert first_trial["best_rotation_output_36_bytes_hex"] is not None
                if gate["both_sampled_pairs_passed"]:
                    score=native["native_original_first_trial_support"]
                    assert score["pc"]=="0x31039c"
                    assert native["native_support_score_entry"]["pc"]=="0x3101dc"
                    assert first_trial["native_score_completed"]
                    count=score["native_support_count_w20"]
                    assert 0<=count<=25 and count==first_trial["native_accepted_support_count"]
                    assert first_trial["native_best_count_w28_after_trial"]==(
                        count if score["outperformed_previous_best"]
                        else score["native_previous_best_w28"])
                    mask=score["current_mask_25_bytes_hex"]
                    assert mask is not None,(name,"native support mask pointer unreadable",score)
                    raw=bytes.fromhex(mask)
                    assert len(raw)==25
                    assert set(raw)<={0,1},(name,"native support mask not boolean",raw.hex())
                    assert sum(raw)==count,(name,"native count != mask sum",count,sum(raw))
                    if score["outperformed_previous_best"]:
                        output=struct.unpack("<9I",bytes.fromhex(
                            first_trial["best_rotation_output_36_bytes_hex"]))
                        assert list(output)==words,(name,"native saved best model differs")
                    loop=native["native_original_loop_decision"]
                    assert loop["pc"] in ("0x30fd54","0x310418")
                    assert loop["native_original_loop_header"]["pc"]=="0x3103dc"
                    h=loop["native_original_loop_header"]
                    assert h["completed_trial_count_w21"]==1
                    assert h["best_support_w28"]==25
                    assert h["source_match_count_w22"]==25
                    assert len(h["config_four_words_u32"])==4
                    if loop["pc"]=="0x30fd54":
                        assert loop["result"]=="second_trial_requested"
                        assert loop["native_rand_calls_before_second_trial"]==2
                    else:
                        assert loop["result"]=="first_trial_satisfied_loop_exit"
                        assert loop["native_rand_calls_before_refit"]==2
                        assert not loop["native_refit_executed"]
                    assert h["config_four_words_u32"]==[550,5000,7,150]
                    trials=native["native_original_trial_counts"]
                    assert len(trials)==550,(name,"observed native trials",len(trials))
                    for expected,entry in enumerate(trials):
                        assert entry["trial_index"]==expected,(name,expected,entry)
                        assert entry["best_support"]==25,(name,expected,entry)
                        assert entry["random_draws_so_far"]==2*(expected+1),(
                            name,expected,"controlled original rand count",entry)
                    post=native["native_original_post_loop_entry"]
                    assert post["pc"]=="0x310418"
                    assert post["native_completed_trials_w21"]==550
                    assert post["native_best_support_w28"]==25
                    assert post["original_random_draw_count"]==1100
                    assert post["native_trial_count_trace_length"]==550
                    if "native_original_refit_svd_entry" in native:
                        refit=native["native_original_refit_svd_entry"]
                        assert refit["pc"]=="0x31082c"
                        assert refit["after_full_native_ransac"]
                        assert refit["native_completed_trials"]==550
                        assert refit["native_refit_svd_executed"]
                        returned=refit["original_native_refit_svd_return"]
                        assert returned["pc"]==hex(refit["registers"]["x30"])
                        assert returned["original_refit_svd_return_expected"]==returned["pc"]
                        assert returned["original_native_550_trials"]==550
                        assert returned["native_svd_status_u32"]==0,(
                            name,"original native SVD status",returned["native_svd_status_u32"])
                        assert returned["native_refit_rotation_executed"]
                        assert not returned["native_graph_or_device_output_executed"]
                        refit_call=native["native_original_refit_call"]
                        assert refit_call["pc"]=="0x30f588"
                        assert refit_call["native_full_ransac_completed"]
                        final=native["native_original_full_refit_result"]
                        assert final["pc"]==refit_call["original_return_pc"]
                        assert final["expected_return_pc"]==final["pc"]
                        assert final["native_return_w0"]==1
                        assert final["original_full_refit_rotation_executed"]
                        assert final["original_outer_estimator_result_unverified"]
                        bits=final["rotation_output_9_u32"]
                        assert len(bits)==9
                        assert bytes.fromhex(final["rotation_output_36_bytes_hex"])==(
                            struct.pack("<9I",*bits))
                        vals=final["rotation_output_9_f32"]
                        assert len(vals)==9 and all(math.isfinite(v) for v in vals)
                        det=(vals[0]*(vals[4]*vals[8]-vals[5]*vals[7])
                           - vals[1]*(vals[3]*vals[8]-vals[5]*vals[6])
                           + vals[2]*(vals[3]*vals[7]-vals[4]*vals[6]))
                        assert abs(det-1)<1e-3,(name,"native original full-refit determinant",det)
                        robust=native["native_original_robust_return_boundary"]
                        assert robust["pc"]==robust["expected_native_robust_return_pc"]
                        assert robust["native_trials"]==550
                        assert robust["native_matches"]==25
                        assert robust["native_robust_rng_is_test_injected"]
                        assert robust["native_robust_entry_sp"]==robust["native_robust_return_sp"]
                        assert robust["native_refit_output_9_u32"]==bits
                        assert robust["outer_high_level_matcher_return_unverified"]
                        assert robust["registration_graph_insertion_unverified"]
                        higher=native["native_original_highlevel_return"]
                        entry=native["native_original_highlevel_entry"]
                        assert higher["pc"]==entry["native_original_return_pc"]
                        assert higher["expected_return_pc"]==higher["pc"]
                        assert higher["highlevel_entry_pc"]=="0x120600"
                        assert entry["original_caller_bl"]=="0x11db88"
                        assert higher["entry_sp"]==higher["return_sp"]
                        assert higher["native_robust_return_pc"]==robust["pc"]
                        assert higher["native_robust_return_w0"]==1
                        assert higher["highlevel_original_arg_x4_scalar_flag"]==1
                        assert higher["highlevel_original_arg_x4_64_bytes_after_hex"] is None
                        assert higher["original_AddImage_registration_graph_unexecuted"]
                        assert not higher["actual_bionic_rng_used"]
                        assert higher["registers"]["w0"] in range(2**32)
                        directed=native["native_original_bidirectional_pair_links"]
                        assert directed["pc"]=="0x11dbb8"
                        assert directed["original_addimage_caller"]=="0x11db8c"
                        assert directed["native_matcher_success_flag"]==1
                        assert directed["native_pair_success_flag_w28"]==1
                        assert directed["directed_call_function"]=="0x122dbc"
                        a=directed["first_call"]
                        b=directed["second_call"]
                        assert a["pc"]=="0x11dba4" and b["pc"]=="0x11dbb0"
                        assert a["original_callee"]==b["original_callee"]=="0x122dbc"
                        assert a["owner_a_ptr"]==b["owner_b_ptr"]
                        assert a["owner_b_ptr"]==b["owner_a_ptr"]
                        assert b["first_call_was_executed"]
                        assert not directed["native_addimage_later_graph_processing_executed"]
                        for owner in ("first_owner_128_after_hex","second_owner_128_after_hex"):
                            assert len(bytes.fromhex(directed[owner]))==128
                        for side, prior in (
                            ("first",a["owner_a_128_before_hex"]),
                            ("second",a["owner_b_128_before_hex"])
                        ):
                            before=bytes.fromhex(prior)
                            after=bytes.fromhex(directed[f"{side}_owner_128_after_hex"])
                            assert len(before)==len(after)==128
                            # Original C++ owner +0x10 is a native vector
                            # descriptor (begin/end/capacity). Do not
                            # assume the 8-byte payload type until it is
                            # read by a future checkpoint.
                            begin_before=struct.unpack_from("<3Q",before,0x10)
                            begin_after=struct.unpack_from("<3Q",after,0x10)
                            assert begin_before==(0,0,0),(name,side,begin_before)
                            assert begin_after[0] and begin_after[1]==begin_after[0]+8
                            assert begin_after[2]==begin_after[1]
                            assert directed[f"{side}_owner_128_changed"]
                            print("CHECKPOINT276_ORIGINAL_SINGLE_NEIGHBOR_VECTOR",
                                  name,side,[hex(v) for v in begin_after],flush=True)
                        for side in ("first","second"):
                            element=directed[f"{side}_original_neighbor_element"]
                            assert element["original_vector_owner_offset_hex"]=="0x10"
                            assert element["native_element_count"]==1
                            raw=bytes.fromhex(element["original_element_8_bytes_hex"])
                            assert len(raw)==8
                            assert element["original_element_u64_le"]==struct.unpack("<Q",raw)[0]
                            assert element["original_element_two_u32_le"]==list(
                                struct.unpack("<2I",raw))
                            assert element["native_element_semantics_not_assumed"]
                            assert (element["native_begin_end_capacity_u64"][1]-
                                    element["native_begin_end_capacity_u64"][0])==8
                            print("CHECKPOINT276_ORIGINAL_NEIGHBOR_PAYLOAD",name,side,
                                  "bytes",raw.hex(),
                                  "u64",element["original_element_u64_le"],
                                  "two_u32",element["original_element_two_u32_le"],
                                  flush=True)
                        # The two original payloads are not merely
                        # integer IDs. Their unchanged native pointer
                        # bytes resolve exactly to the other owner's
                        # original address captured BEFORE both calls.
                        element_a=directed["first_original_neighbor_element"]
                        element_b=directed["second_original_neighbor_element"]
                        assert element_a["original_owner_ptr"]==a["owner_a_ptr"]
                        assert element_b["original_owner_ptr"]==a["owner_b_ptr"]
                        assert element_a["original_element_u64_le"]==a["owner_b_ptr"],(
                            name,"first adjacency did not retain second owner pointer")
                        assert element_b["original_element_u64_le"]==a["owner_a_ptr"],(
                            name,"second adjacency did not retain first owner pointer")
                        assert bytes.fromhex(element_a["original_element_8_bytes_hex"])==(
                            struct.pack("<Q",a["owner_b_ptr"]))
                        assert bytes.fromhex(element_b["original_element_8_bytes_hex"])==(
                            struct.pack("<Q",a["owner_a_ptr"]))
                        print("CHECKPOINT276_ORIGINAL_RECIPROCAL_POINTER_PARITY",name,
                              hex(a["owner_a_ptr"]),"->",
                              hex(element_a["original_element_u64_le"]),
                              hex(a["owner_b_ptr"]),"->",
                              hex(element_b["original_element_u64_le"]),flush=True)
                        later=native.get("native_original_postlink_tree_boundary")
                        diagnostic=native.get("native_original_sentinel_diagnostic")
                        if later is None:
                            raise AssertionError((name,
                                "original tree dereference did not reach postlink exit",
                                diagnostic))
                        else:
                            assert diagnostic and diagnostic["pc"]=="0x11dc84"
                            assert diagnostic["original_dynamic_tree_owner_mapped"]
                            assert diagnostic["original_e0_equals_e8_value"]
                            assert set(("0x11daa0","0x11dab0","0x11dae0")).issubset(
                                set(diagnostic["native_field_write_pcs"]))
                            pre=native["native_original_pre_tree_dereference"]
                            assert pre["pc"]=="0x11dc84"
                            assert pre["original_dynamic_tree_head_e0"]==(
                                pre["original_dynamic_tree_head_e8"])
                            assert pre["original_dynamic_tree_head_e0"]!=(
                                pre["native_x20_estimator_ptr"]+0xe8)
                            assert pre["original_0x11dc84_and_0x11dc88_not_skipped"]
                            assert pre["native_original_tree_counter_f0"]>=1
                            assert later["pc"] in ("0x11dccc","0x11dd00")
                            assert later["original_pair_link_entry_pc"]=="0x11dbb8"
                            assert later["native_addimage_candidates_exhausted"]
                            assert later["original_full_addimage_return_not_executed"]
                            assert not later["postlink_graph_cache_finalized"]
                            assert later["original_first_node"]["node_ptr"]==a["owner_a_ptr"]
                            assert later["original_second_node"]["node_ptr"]==a["owner_b_ptr"]
                            assert later["original_first_node"]["native_neighbor_ptr"]==a["owner_b_ptr"]
                            assert later["original_second_node"]["native_neighbor_ptr"]==a["owner_a_ptr"]
                            assert len(later["original_first_node"]["node_48_bytes_hex"])==96
                            assert len(later["original_second_node"]["node_48_bytes_hex"])==96
                            assert later["native_event_trace"]
                            assert any(e["pc"]=="0x11dc84" for e in later["native_event_trace"])
                            for event in later["native_event_trace"]:
                                assert event["pc"] in ("0x11dbc0","0x11dc18","0x11dc6c",
                                    "0x11dc84","0x11dcb8","0x11dcc4","0x11dcc8")
                            print("CHECKPOINT276_ORIGINAL_POSTLINK_TREE_RETURN",name,
                                  "pc",later["pc"],"events",
                                  [e["pc"] for e in later["native_event_trace"]],
                                  "tree_counter_f0",later["native_tree_counter_f0"],
                                  "component_cache_b0",later["native_component_cache_b0"],
                                  "node_ids",
                                  [later["original_first_node"]["native_node_id_u32_at_plus8"],
                                   later["original_second_node"]["native_node_id_u32_at_plus8"]],
                                  flush=True)
                        print("CHECKPOINT276_ORIGINAL_BIDIRECTIONAL_PAIR_CALLS",name,
                              "success",directed["native_pair_success_flag_w28"],
                              "a_changed",directed["first_owner_128_changed"],
                              "b_changed",directed["second_owner_128_changed"],
                              "owner_ptrs",hex(a["owner_a_ptr"]),hex(a["owner_b_ptr"]),
                              flush=True)
                        print("CHECKPOINT276_ORIGINAL_HIGHLEVEL_MATCHER_RETURN",name,
                              "pc",higher["pc"],"w0",higher["registers"]["w0"],
                              "owner_x4",higher["highlevel_original_arg_x4_64_bytes_after_hex"],
                              "owner_x5",higher["highlevel_original_arg_x5_64_bytes_after_hex"],
                              "owner_x6",higher["highlevel_original_arg_x6_64_bytes_after_hex"],flush=True)
                        print("CHECKPOINT276_ORIGINAL_ROBUST_RANSAC_RETURN",name,
                              "pc",robust["pc"],
                              "w0",robust["native_robust_return_w0"],
                              "x4",robust["native_robust_out_x4_48_bytes_hex"],
                              "x5",robust["native_robust_out_x5_48_bytes_hex"],
                              "x6",robust["native_robust_out_x6_48_bytes_hex"],flush=True)
                        print("CHECKPOINT276_ORIGINAL_FULL_REFIT_MATRIX",name,
                              "return",final["pc"],"bits",bits,"det",det,flush=True)
                        assert returned["original_refit_input_x1_after_36_bytes_hex"]==(
                            refit["original_refit_input_x1_36_bytes_hex"])
                        output=bytes.fromhex(returned["native_svd_output_88_bytes_hex"])
                        assert len(output)==88
                        assert list(struct.unpack("<21I",output[:84]))==(
                            returned["native_svd_factors_21_u32"])
                        assert struct.unpack("<I",output[84:])[0]==0
                        factor_vals=struct.unpack("<21f",output[:84])
                        assert all(math.isfinite(x) for x in factor_vals)
                        assert factor_vals[18]>=factor_vals[19]>=factor_vals[20]>=0
                        for base in (0,9):
                            mat=factor_vals[base:base+9]
                            for i in range(3):
                                for j in range(3):
                                    dot=sum(mat[k*3+i]*mat[k*3+j] for k in range(3))
                                    assert abs(dot-(1 if i==j else 0))<1.0e-3,(
                                        name,"native SVD orthogonality",base,i,j,dot)
                        print("CHECKPOINT276_NATIVE_REFIT_RETURN",name,
                              "pc",returned["pc"],
                              "status",returned["native_svd_status_u32"],
                              "factors",returned["native_svd_factors_21_u32"],
                              flush=True)
                        covariance=bytes.fromhex(refit["original_refit_input_x1_36_bytes_hex"])
                        assert len(covariance)==36
                        vals=struct.unpack("<9f",covariance)
                        assert all(math.isfinite(v) for v in vals)
                        assert any(v!=0 for v in vals)
                        print("CHECKPOINT276_ORIGINAL_REFIT_COVARIANCE",name,
                              list(vals),flush=True)
                    else:
                        returned=native["native_original_robust_exit"]
                        assert returned["pc"]=="0x30f940"
                        assert not returned["full_native_refit_svd_reached"]
                    print("CHECKPOINT276_ORIGINAL_FULL_LOOP",name,
                          "trials",len(trials),"best",post["native_best_support_w28"],
                          "draws",post["original_random_draw_count"],
                          "refit_svd","native_original_refit_svd_entry" in native,flush=True)
                    print("CHECKPOINT276_ORIGINAL_LOOP_DECISION",name,
                          loop["result"],"config",h["config_four_words_u32"],
                          "completed",h["completed_trial_count_w21"],
                          "best",h["best_support_w28"],flush=True)
                    print("CHECKPOINT276_ORIGINAL_FIRST_SUPPORT",name,
                          "count",count,"mask_hex",mask,
                          "best",first_trial["native_best_count_w28_after_trial"],
                          flush=True)
                else:
                    assert not first_trial["native_score_completed"]
                    assert "native_original_first_trial_support" not in native
                    print("CHECKPOINT276_ORIGINAL_SAMPLE_REJECTED",name,
                          "mask",gate["native_two_lane_mask_u64"],flush=True)
            else:
                assert model["pc"]=="0x3103dc"
                assert model["candidate_matrix_f32_u32"] is None
                print("CHECKPOINT276_ORIGINAL_CANDIDATE_REJECTED",name,flush=True)
        else:
            assert "native_robust_estimator_original_entry" not in native
            assert "native_original_first_sampling_instruction" not in native
        results.append({
            "name":name,
            "first_original_features":[c["count"] for c in first["native_converter_features"]],
            "second_original_features":totals,
            "forward_original_matches":forward["count"],
            "reverse_original_matches":reverse["count"],
            "forward_nonzero_ssd":sum(v[4]!=0 for v in forward["records_u32"]),
            "reverse_nonzero_ssd":sum(v[4]!=0 for v in reverse["records_u32"]),
            "second_original_addimage_reached_wrapper_return":True,
            "native_two_owner_records":len(native["original_owner_ptrs"]),
            "both_native_rosette_camera_counts":[2,2],
            "post_extractor_stop":boundary["pc"],
            "post_extractor_status":boundary["status"],
            "overlap_gate_calls":len(native.get("native_gate_returns",[])),
            "native_original_high_level_matcher":"0x120600",
            "native_high_level_raw_match_count":len(records),
            "original_constructor_point_row_cap":35,
            "native_robust_branch":decision["native_instruction_pc"],
            "original_minimum_raw_matches":7,
            "native_estimator_preprocessing_executed":decision["native_instruction_pc"]=="0x1208a0"
        })
    print("CHECKPOINT276_DISTINCT_NATIVE_MATCHER_VALIDATED",json.dumps(results))
    return results

if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: validate_original_first_score.py checkpoint266-original.log")
    run(sys.argv[1])
