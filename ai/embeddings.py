"""Local exact search for the shared codebooks."""
import hashlib
import json
from threading import RLock

import numpy as np
import pandas as pd
import streamlit as st
from sentence_transformers import SentenceTransformer
from sklearn.preprocessing import normalize

MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
REVISION = '1110a243fdf4706b3f48f1d95db1a4f5529b4d41'


@st.cache_resource(show_spinner=False)
def _model(name, revision):
    return SentenceTransformer(name, revision=revision), RLock()


def load_embedding_model():
    return _model(MODEL, REVISION)[0]


@st.cache_resource(max_entries=4, show_spinner=False)
def _index(digest, name, revision, preprocessing, _texts):
    model, lock = _model(name, revision)
    with lock:
        vectors = model.encode(list(_texts), batch_size=32, show_progress_bar=False,
                               convert_to_numpy=True)
    matrix = normalize(vectors.astype(np.float32, copy=False))
    matrix.flags.writeable = False
    return matrix


def get_dataset_embeddings(texts):
    # Hash the complete ordered content once instead of walking each string in Streamlit.
    texts = tuple(texts)
    digest = hashlib.sha256(json.dumps(texts).encode()).hexdigest()
    return _index(digest, MODEL, REVISION, 'fill-empty-v1', texts)


def rank(frame, matrix, vector, limit, exclude=None):
    if len(frame) != len(matrix):
        raise ValueError('Every row must have a corresponding vector')
    scores = np.round((normalize(vector) @ matrix.T)[0] * 100, 1)
    # Match the previous pandas tie ordering, even for duplicate DataFrame indices.
    series = pd.Series(scores)
    if exclude is not None:
        series = series[~np.asarray(exclude, dtype=bool)]
    positions = series.sort_values(ascending=False).head(limit).index
    result = frame.iloc[positions].copy()
    result['Similarity Score'] = scores[positions]
    return result


def _search(query, frame, column, limit, related):
    if frame.empty or not isinstance(query, str) or not query.strip() or limit <= 0:
        return pd.DataFrame()
    if column not in frame:
        raise ValueError('Missing search column')
    texts = frame[column].fillna('').astype(str)
    matrix = get_dataset_embeddings(texts.tolist())
    model, lock = _model(MODEL, REVISION)
    with lock:
        vector = model.encode([query], convert_to_numpy=True)
    return rank(frame, matrix, vector, limit, texts == query if related else None)


def search_semantic(query, df, text_column='Question', top_n=20):
    return _search(query, df, text_column, top_n, False)


def get_related_questions(selected_question_text, df, text_column='Question', top_n=5):
    return _search(selected_question_text, df, text_column, top_n, True)
