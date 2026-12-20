"""Offline parity on the actual active frame, reporting counts only."""
import torch
from benchmarks.run import QUERIES, load_local_csv, EC_FILEPATH
from benchmarks import original
from ai import embeddings
import numpy as np

torch.set_num_threads(4)
frame = load_local_csv(EC_FILEPATH)
for q in QUERIES:
    a,b = [e.search_semantic(q, frame, top_n=15) for e in (original, embeddings)]
    assert a.index.equals(b.index)
    np.testing.assert_allclose(a['Similarity Score'], b['Similarity Score'],atol=.001)
print('Matched 10 ordered top-15 results and rounded scores')
