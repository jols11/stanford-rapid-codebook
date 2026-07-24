# ai/sematic_search.py
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def perform_semantic_search(query_text, questions_list, top_k=15):
    """
    Calculates semantic similarity percentages using TF-IDF cosine similarity.
    """
    if not query_text or not questions_list:
        return []
    
    corpus = [q['question_text'] for q in questions_list if q.get('question_text')]
    if not corpus:
        return []

    vectorizer = TfidfVectorizer(stop_words='english')
    
    try:
        tfidf_matrix = vectorizer.fit_transform(corpus + [query_text])
        query_vector = tfidf_matrix[-1]
        doc_vectors = tfidf_matrix[:-1]
        
        similarities = cosine_similarity(query_vector, doc_vectors).flatten()
        
        results = []
        for idx, score in enumerate(similarities):
            percentage = round(float(score) * 100, 1)
            if percentage > 3.0:
                q_data = dict(questions_list[idx])
                q_data['similarity_score'] = percentage
                results.append(q_data)
                
        results.sort(key=lambda x: x['similarity_score'], reverse=True)
        return results[:top_k]
    except Exception as e:
        print(f"Semantic search error: {e}")
        return []