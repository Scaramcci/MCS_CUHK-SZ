# Independent technical verification — first checkpoint

Executor: verify_hw03, 2026-12-11 CST. Read-only coverage of the implementation and available evidence. Source hashes and numerical outputs are in check.log. From the homework directory, run `python3 -B notes/verification/check.py` (exit 0). No new GPU inference or hidden evaluation was run.

- Independently matched all partition texts and labels against the original ZIP, verified SHA-256 fingerprints and class counts, and checked exact normalized-text disjointness. Counts: 1,500 / 200 / 200.
- Verified synthetic four-row confusion-matrix accuracy 0.75, macro-F1 7/9, round-one targeting, round-two offset/sign/selection, and the tie-break at 0.25.
- Independently recomputed the tutorial R0 / R1 / R3 development accuracy and R3 test accuracy from 100 saved prediction/gold pairs per split: 34% / 34% / 42% / 25%. The tutorial R2 development score 42% is recorded in logs and progress JSON. Its notebook implementation returns only a scalar.
- Static check: finance evaluation loads the split named by the action. Final selection recomputes metrics on development prediction files only, writes the frozen configuration exclusively before test inference, and uses those fixed settings to postprocess saved logits. Raw and adjusted predictions for the final evaluation come from the same forward pass per example.
- Not covered: training reproduction, final finance outputs, document rendering, candidate package. These were pending at this checkpoint. The three-string single-token assertion must pass with the actual 7B tokenizer.

## Financial results checkpoint

Independent verification completed against archived predictions and logs. Command `python3 -B notes/verification/final_check.py` exited 0. Archive identity and recomputed metrics are in final_check.log. On each real dev round all 200 text/label pairs matched the correct source partition in order. All three-way predictions followed the saved logits and prescribed offset. Prompt and calibration motivating target classes matched independent error counts. Baseline, SFT, targeted instruction and selected calibration dev macro-F1 were 93.6262, 98.5694, 78.3235 and 78.3235 percent. Offsets 0 and 0.25 tied on dev, with 0 selected. Larger offsets degraded performance.

Across all dev candidates, SFT had highest macro-F1. Its frozen zero-bias decision matched the raw and adjusted hidden predictions row for row and all 200 held-out source records. Accuracy was 99%, macro-F1 99.0509%, dev minus hidden macro-F1 −0.4815 points. Both errors were positive news scored neutral. No inference or test rerun was required. The training log recorded 94 consecutive optimizer groups ending at example 1,500. The archived members matched the extracted evidence byte for byte. This verifies output consistency; accelerator-level training reproduction and submission-package review are separate.
