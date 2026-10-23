# Checkpoint 191 independent source-mask review

## Confirmed findings

None found in the reviewed `engine191` source-mask and source-pyramid code.

The mask implementation validates every active mask row, the packed coefficient shapes, level/phase metadata, and the native dimension bound before mutation. Its final-row buffer requirement is overflow-checked and permits omitted trailing padding. The row/column products used after validation stay within those checked extents. Boundary records are created in row-major order and all record-vector growth happens before coefficient writes. Record pixels are attenuated before the hard gate; all other zero-mask pixels are cleared. Signed multiplication is bounded by `32768 * 8`, and Rust division preserves the required truncation toward zero. The constructor similarly checks source layout, shape products, and level support before indexing, and uses fallible reservations for its owned planes.

The implementation's explicit rejection of smoothing regions under 2x2 is consistent with the cited tiny-region evidence and documented API subset. It does not silently claim parity for the observed out-of-view native behavior.

## Assumptions / scope limits

- This review treats the cited native evidence and supplied fixture corpus as authoritative. I did not rerun the native differential, Cargo tests, or test matrices, per review instructions.
- I reviewed the isolated helper and owned pyramid constructor, not a production caller or downstream blender integration.
- As with ordinary Rust allocation APIs, successful reservation cannot promise recovery from every operating-system-level out-of-memory condition during page commitment; no practical defect was established from that general limitation.
