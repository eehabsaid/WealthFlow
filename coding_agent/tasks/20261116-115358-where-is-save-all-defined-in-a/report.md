# Task 20261116-115358-where-is-save-all-defined-in-a
Goal: Where is `save_all` (defined in `ai/training/trainer/export_gguf.py`) used in this project? List the files and say what each one does with it. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
save_all is defined in ai/training/trainer/export_gguf.py (line 53). It is used in two files:
1. ai/training/trainer/train.py (line 141): after training finishes, it calls export_gguf.save_all(model, processor, out_dir, cfg["gguf_quant"], cfg["base_model_dir"]) to export/quantize the trained model to GGUF and captures the returned dict of file paths.
2. ai/training/tests/test_trainer_flow.py (lines 148, 155, 164): three test cases call export_gguf.save_all with fake models/processors to exercise the exporter, including an empty-state case (Empty([])) checking behavior with no training data.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 4987, out 241
