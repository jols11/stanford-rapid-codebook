# components/cards.py
import streamlit as st

def render_question_card(q_id, question_text, family, survey_type, year, similarity_score=None):
    score_badge = f'<span class="tag-pill tag-accent">{similarity_score}% Match</span>' if similarity_score is not None else ''
    
    card_html = (
        f'<div class="bento-card">'
        f'<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">'
        f'<div>'
        f'<span class="tag-pill">{survey_type}</span>'
        f'<span class="tag-pill">{year}</span>'
        f'<span class="tag-pill">ID: {q_id}</span>'
        f'</div>'
        f'{score_badge}'
        f'</div>'
        f'<div style="font-size: 1.1rem; font-weight: 600; color: #181818; margin-bottom: 0.5rem;">{question_text}</div>'
        f'<div style="font-size: 0.875rem; color: #6E6E6E;">'
        f'<strong>Question Family:</strong> {family}'
        f'</div>'
        f'</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)