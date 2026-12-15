# DDA5001 Homework 3

This archive contains the seven-page English answer PDF, the three completed Python frameworks, the per-problem requirements, the pinned environment, and the verified P2 and P3 inputs. Only the eight marked TODO bodies in the frameworks were completed. The PDF contains the figures, result tables, and AI collaboration record. Review the code and express the derivations and explanations in your own words before submission, as required by the assignment.

## Reproduce

Tested with Python 3.12.14 on Linux x86-64, CPU. From this extracted folder, create an environment and install the exact tested versions:

```bash
python3.12 -m venv .venv
env -u PYTHONPATH .venv/bin/python -m pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements-frozen.txt
env -u PYTHONPATH OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python p1/p1.py
env -u PYTHONPATH OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python p2/p2.py
env -u PYTHONPATH OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python p3/p3.py --check-models
env -u PYTHONPATH OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python p3/p3.py
```

These commands produce outputs/ beside each problem script. For a separate repeat, append `--output-dir path/to/a/new/folder`. The supplied MNIST loader downloads official images on first use; internet is needed for dependencies and this download. It verifies the provided fixed split against the official label ordering. The training/validation/test sizes are 6000/2000/2000, seed 666, 30 epochs, batch 128, SGD learning rate 0.1, momentum 0.9, CPU one thread; settings and code outside TODOs are unchanged.

To rerun P1, first restore `training.csv` and `test.csv` from the teacher's `code_source(2).zip` to `p1/data/`. The current archive lacks both CSVs. The P1 results in the PDF come from the original run with the teacher data. The bundled ORL faces (AT&T Laboratories Cambridge) and the MNIST split file match the original teacher files by SHA-256. Torchvision downloads and caches the MNIST images under `p3/data/mnist`.

Expected results (rounded): P1 lambda=0.01; baseline train/test MSE=0.00090436/2.08003393; selected=0.00933397/0.04021308. P2 k20/k100 whole-data MSE=0.00734732/0.00271577. P3 selected epochs A9/B4/C14, test accuracies 91.45%/90.80%/95.20%; validation prefers C. Different numerical platforms can introduce small differences. No external submission has been performed.
