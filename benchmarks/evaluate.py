"""Constructed relevance labels only. No codebook content is printed."""
import json
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from ai.embeddings import search_semantic

# Each row defines one fictional topic with two relevant waves and three probes.
TOPICS = [
    ('bicycle repairs','fixing a bike','bicycle maintenance','bike mechanic','broken cycle'),
    ('library visits','borrowing books','library use','checking out novels','book loans'),
    ('bus travel','commuting by bus','bus trips','taking public transit','bus rides'),
    ('piano practice','piano lessons','learning piano','playing the keyboard','piano study'),
    ('baking bread','making sourdough','bread recipes','loaf preparation','baking dough'),
    ('dog walking','exercising a dog','dog exercise','walking a puppy','canine walks'),
    ('gardening','growing vegetables','vegetable garden','plant care','tending crops'),
    ('painting pictures','making watercolor art','painting classes','using a paintbrush','artwork'),
    ('running races','marathon training','race preparation','distance running','jogging'),
    ('watching movies','going to the cinema','movie tickets','film screenings','cinema trips')
]


def metrics(rankings, labels):
    if not labels or len(rankings) != len(labels) or not all(labels):
        raise ValueError('Each query needs nonempty judgments')
    rows = []
    for ranking, relevant in zip(rankings,labels):
        hits = [i for i,k in enumerate(ranking[:5],1) if k in relevant]
        rows.append([bool(hits),1/hits[0] if hits else 0,len(set(ranking[:5]) & relevant)/len(relevant)])
    return dict(zip(['hit5','mrr5','recall5'],np.mean(rows,axis=0).tolist()))


def evaluate(documents, queries, labels):
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(documents)
    scores = (vectorizer.transform(queries) @ matrix.T).toarray()
    # No matching term means no returned documents.
    lexical = [[i for i in np.argsort(-row,kind='stable') if row[i]>0] for row in scores]
    frame = pd.DataFrame({'Question':documents})
    semantic = [search_semantic(q,frame,top_n=5).index.tolist() for q in queries]
    return dict(queries=len(queries),tfidf=metrics(lexical,labels),semantic=metrics(semantic,labels))


if __name__ == '__main__':
    docs = [f'Wave {j+1}: time spent on {text}' for row in TOPICS for j,text in enumerate(row[:2])]
    probes = [q for row in TOPICS for q in row[2:]]
    labels = [{2*i,2*i+1} for i in range(len(TOPICS)) for _ in range(3)]
    print(json.dumps({'synthetic':evaluate(docs,probes,labels)},indent=2))
