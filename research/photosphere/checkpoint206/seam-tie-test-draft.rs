// Proposed in-module regression input for engine/src/seam.rs after applying
// seam-native-partition.patch. This is intentionally a draft, not app source.
#[test]
fn terminal_free_identical_overlap_keeps_first_mask_owner() {
    let rgb = [[128u8, 128, 128]; 2];
    let valid = [true, true];
    let choose_new = graph_cut_pair(2, 1, &rgb, &valid, &rgb, &valid);
    assert_eq!(choose_new, vec![false, false]);
}

#[test]
fn reverse_residual_reachability_preserves_terminal_ownership() {
    let mut old_pinned = Dinic::new(3);
    old_pinned.add_edge(1, 0, scaled_cost(HARD_TERMINAL_ENERGY));
    old_pinned.max_flow(1, 2);
    assert!(!old_pinned.can_reach(2)[0]);

    let mut new_pinned = Dinic::new(3);
    new_pinned.add_edge(0, 2, scaled_cost(HARD_TERMINAL_ENERGY));
    new_pinned.max_flow(1, 2);
    assert!(new_pinned.can_reach(2)[0]);
}
