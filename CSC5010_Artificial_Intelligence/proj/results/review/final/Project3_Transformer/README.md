# Project3_Transformer

Name: ____________________
Student ID: ____________________

Open report/Project3_Report.pdf. The editable HTML and its image assets are included. Results and screenshots come from actual local experiments, not teacher examples. The four teacher dataset text files are included unchanged. requirements/TransformerALL.zip is a minimal derivative containing only the original run.py (byte-identical), which the runner parses to retrieve the five practical examples. All original cached bytecode and unrelated archive entries are omitted from this submission; the full original archive remains preserved locally. The runner removes cross-split duplicates identically for A/B and retains 2500 test records. Final training weights are saved locally by the runner, but not included here because the teacher does not require a weight upload. Full predictions and both required misclassified files are included.

## Environment and commands

Python 3.10. Run from this extracted directory. Install PyTorch suitable for your hardware, then the remaining pinned packages in requirements-runtime.txt. Recorded original and BERT environments are in evidence/. GPU use was local; no paid cloud service was used. The run ID must be new for a training rerun, because existing training directories are never overwritten.

```bash
python -m pip install -r requirements-runtime.txt
python src/run_transformer.py --task A --run-id transformer-A-new
python src/run_transformer.py --task B --run-id transformer-B-new
```

## Evidence and provenance

results/ contains exact commands, source hashes, actual completion statuses and complete stdout with local home paths redacted. evidence/ includes input hashes and dependency versions. SHA256SUMS.json covers every other packaged file. Images labeled saved stdout are actual Chromium screenshots of the saved output viewer with overwritten progress updates collapsed. Training and evaluation code is supplied; report HTML is editable without rerunning experiments.

The reports cite the teacher-provided requirements and upstream source/model resources. Original code licenses are preserved where applicable. Personal fields remain intentionally blank. No files have been uploaded to the school.
