# ai/sematic_search.py
import re
from difflib import SequenceMatcher

def perform_semantic_search(query_text, questions_list, top_k=15):
    """
    Calculates conceptual similarity percentages using word-set overlap 
    and sequence matching without requiring sklearn.
    """
    if not query_text or not questions_list:
        return []
    
    query_words = set(re.findall(r'\w+', query_text.lower()))
    if not query_words:
        return []
    
    results = []
    
    for q in questions_list:
        text = q.get('question_text', '')
        if not text:
            continue
            
        q_words = set(re.findall(r'\w+', text.lower()))
        
        # Word overlap score (Jaccard similarity)
        intersection = query_words.intersection(q_words)
        union = query_words.union(q_words)
        jaccard_score = len(intersection) / len(union) if union else 0.0
        
        # Sequence matcher score for phrase order
        seq_score = SequenceMatcher(None, query_text.lower(), text.lower()).ratio()
        
        # Combined score weighted towards keyword matching
        combined_score = (jaccard_score * 0.7) + (seq_score * 0.3)
        percentage = round(combined_score * 100, 1)
        
        # If any query word appears in the question text or module
        has_direct_word = any(w in text.lower() or w in q.get('module', '').lower() for w in query_words if len(w) > 2)
        
        if percentage > 5.0 or has_direct_word:
            q_data = dict(q)
            # Boost score if direct word match
            final_percentage = min(100.0, round(percentage + (25.0 if has_direct_word else 0.0), 1))
            q_data['similarity_score'] = final_percentage
            results.append(q_data)
            
    results.sort(key=lambda x: x['similarity_score'], reverse=True)
    return results[:top_k]