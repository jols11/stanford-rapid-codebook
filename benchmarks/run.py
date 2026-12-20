"""Run each implementation in a fresh process. Emit aggregate measurements only."""
import argparse
import json
import platform
from time import perf_counter
import numpy as np
import torch
from utils.data_loader import load_local_csv, EC_FILEPATH, CC_FILEPATH

QUERIES = ['sleep habits','child care costs','family routines','social support',
           'housing stability','work hours','meals','school','health','transportation']


def summary(values):
    return dict(zip(['median_ms', 'p95_ms'], np.percentile(values,[50,95]).tolist()))


def run(original):
    if original:
        from benchmarks import original as engine
    else:
        from ai import embeddings as engine
    frame = load_local_csv(EC_FILEPATH)
    texts = frame.Question.fillna('').tolist()
    torch.set_num_threads(4)
    start = perf_counter()
    model = engine.load_embedding_model()
    loaded = perf_counter()
    vectors = engine.get_dataset_embeddings(texts)
    built = perf_counter()
    engine.search_semantic(QUERIES[0], frame, top_n=15)
    first = perf_counter()
    queries = [model.encode([q], convert_to_numpy=True) for q in QUERIES]
    from sklearn.metrics.pairwise import cosine_similarity

    def retrieve(vector):
        if original:
            matrix = engine.get_dataset_embeddings(texts)
            scores = cosine_similarity(vector, matrix)[0]
            out = frame.copy()
            out['Similarity Score'] = np.round(scores * 100, 1)
            return out.sort_values('Similarity Score', ascending=False).head(15)
        return engine.rank(frame, engine.get_dataset_embeddings(texts), vector, 15)

    def measure(fn, inputs):
        for x in inputs:
            fn(x)
        ms = []
        for x in inputs * 5:
            start = perf_counter()
            fn(x)
            ms.append(1000*(perf_counter()-start))
        return summary(ms)

    print(json.dumps(dict(machine=platform.machine(), system=platform.platform(),
        ec_rows=len(frame), cc_rows=len(load_local_csv(CC_FILEPATH)),
        dimensions=vectors.shape[1], bytes=vectors.nbytes, model_s=loaded-start,
        cold_through_first_result_s=first-start, build_s=built-loaded, searches=50, retrieval=measure(retrieve, queries),
        backend=measure(lambda q: engine.search_semantic(q, frame, top_n=15),QUERIES)),indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--original',action='store_true')
    run(parser.parse_args().original)
