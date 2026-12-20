import streamlit as st
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Cache the embedding model so it only loads into memory ONCE
@st.cache_resource
def load_embedding_model():
    return SentenceTransformer('all-MiniLM-L6-v2')

# Cache computed dataset embeddings to prevent re-encoding on every click/rerun
@st.cache_data
def get_dataset_embeddings(texts: list[str]):
    model = load_embedding_model()
    return model.encode(texts, show_progress_bar=False, convert_to_numpy=True)

def search_semantic(query: str, df: pd.DataFrame, text_column: str = "Question", top_n: int = 20) -> pd.DataFrame:
    """Performs semantic search against questions in the dataset."""
    if df.empty or not query.strip():
        return pd.DataFrame()
    
    model = load_embedding_model()
    query_vector = model.encode([query], convert_to_numpy=True)
    
    # Get or calculate embeddings for dataset questions
    questions = df[text_column].fillna("").tolist()
    corpus_vectors = get_dataset_embeddings(questions)
    
    # Calculate cosine similarity
    similarities = cosine_similarity(query_vector, corpus_vectors)[0]
    
    results_df = df.copy()
    results_df["Similarity Score"] = np.round(similarities * 100, 1) # Expressed as %
    
    # Sort by similarity descending
    results_df = results_df.sort_values(by="Similarity Score", ascending=False).head(top_n)
    return results_df

def get_related_questions(selected_question_text: str, df: pd.DataFrame, text_column: str = "Question", top_n: int = 5) -> pd.DataFrame:
    """Finds top_n related questions for a given selected question."""
    if df.empty or not selected_question_text.strip():
        return pd.DataFrame()

    model = load_embedding_model()
    target_vector = model.encode([selected_question_text], convert_to_numpy=True)
    
    questions = df[text_column].fillna("").tolist()
    corpus_vectors = get_dataset_embeddings(questions)
    
    similarities = cosine_similarity(target_vector, corpus_vectors)[0]
    
    results_df = df.copy()
    results_df["Similarity Score"] = np.round(similarities * 100, 1)
    
    # Filter out exact match (the question itself) and take top_n
    results_df = results_df[results_df[text_column] != selected_question_text]
    results_df = results_df.sort_values(by="Similarity Score", ascending=False).head(top_n)
    
    return results_df