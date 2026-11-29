# Project2_SkipGram

Name: ____________________
Student ID: ____________________

Open report/Project2_Report.pdf. The editable HTML and its image assets are included. Results and screenshots come from actual local experiments, not teacher examples. Reuters corpus is downloaded with NLTK. Teacher evaluation inputs and generated embedding files are included. The required query realm is OOV; all other 49 queries have ten neighbors. The four displayed queries use provisional seed 42. Fill the student ID and rerun with --student-id YOUR_NUMERIC_ID, then update those figures and comments; no retraining is required.

## Environment and commands

Python 3.10. Run from this extracted directory. Install PyTorch suitable for your hardware, then the remaining pinned packages in requirements-runtime.txt. Recorded original and BERT environments are in evidence/. GPU use was local; no paid cloud service was used. The run ID must be new for a training rerun, because existing training directories are never overwritten.

```bash
python -m pip install -r requirements-runtime.txt
python -c "import nltk; [nltk.download(x, download_dir='data/nltk') for x in ['reuters','punkt','punkt_tab']]"
python src/evaluate_word2vec.py skipgram --run-id skipgram-20261129
python src/evaluate_word2vec.py sgns --run-id sgns-20261129
```

To retrain:
```bash
python src/run_word2vec.py skipgram --run-id skipgram-new
python src/run_word2vec.py sgns --run-id sgns-new
```

## Evidence and provenance

results/ contains exact commands, source hashes, actual completion statuses and complete stdout with local home paths redacted. evidence/ includes input hashes and dependency versions. SHA256SUMS.json covers every other packaged file. Images labeled saved stdout are actual Chromium screenshots of the saved output viewer with overwritten progress updates collapsed. Training and evaluation code is supplied; report HTML is editable without rerunning experiments.

The reports cite the teacher-provided requirements and upstream source/model resources. Original code licenses are preserved where applicable. Personal fields remain intentionally blank. No files have been uploaded to the school.
