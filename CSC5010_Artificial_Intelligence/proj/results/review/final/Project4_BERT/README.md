# Project4_BERT

Name: ____________________
Student ID: ____________________

Open report/Project4_Report.pdf. The editable HTML and its image assets are included. Results and screenshots come from actual local experiments, not teacher examples. Public pretrained weights and GLUE datasets are downloaded by the runner. If direct connectivity is unavailable, set HF_ENDPOINT=https://hf-mirror.com. Both final models were saved locally and independently reloaded; weights are not included because the teacher does not require uploading them. All reported scores are validation metrics. The five practical cases per task are the teacher-selected training examples.

## Environment and commands

Python 3.10. Run from this extracted directory. Install PyTorch suitable for your hardware, then the remaining pinned packages in requirements-runtime.txt. Recorded original and BERT environments are in evidence/. GPU use was local; no paid cloud service was used. The run ID must be new for a training rerun, because existing training directories are never overwritten.

```bash
python -m pip install -r requirements-runtime.txt
python src/run_bert.py mrpc --run-id bert-mrpc-new
python src/run_bert.py sst2 --run-id bert-sst2-new
```

## Evidence and provenance

results/ contains exact commands, source hashes, actual completion statuses and complete stdout with local home paths redacted. evidence/ includes input hashes and dependency versions. SHA256SUMS.json covers every other packaged file. Images labeled saved stdout are actual Chromium screenshots of the saved output viewer with overwritten progress updates collapsed. Training and evaluation code is supplied; report HTML is editable without rerunning experiments.

The reports cite the teacher-provided requirements and upstream source/model resources. Original code licenses are preserved where applicable. Personal fields remain intentionally blank. No files have been uploaded to the school.
