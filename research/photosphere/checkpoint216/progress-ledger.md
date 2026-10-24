# Checkpoint 216 progress

- Restored source from app main 307a7502956daca977699de12b2467dd7b63d692. All 141 product files match their Git blobs. Older engine/engine189 workspaces were left intact; engine216 is an isolated git worktree.
- Workspace cleanup removed unpublished checkpoint216 work; regenerated the composed probe from retained notes and original checkpoint211 runtime helpers.
- Original constructor 0x31f140 arguments are (thread_count, levels, wrap, contrast). Thread count is stored at +0x200 and passed by 0x323310 to FastMapper 0x33ea50. Checkpoint215's (10,4,wrap,0) explicitly requested ten threads. Its pthread/futex failure is a harness configuration issue, not evidence that serial mapping cannot execute.
- The new probe sets the worker's thread count to one and controls only the point callback. Storage services and inherited nonfatal logger skips remain declared. Actual camera calibration and live renderer selection remain open.
