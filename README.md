# RAPID survey codebook explorer

When a longitudinal study changes its wording, a keyword search can miss a useful variable. I built this Streamlit tool to help researchers browse domains, trace questions across waves and find related wording. The two codebooks load **4,255 early-care rows and 2,106 child-care rows**. Rows can repeat wording across variables.

The retrieval changes here are independent follow-up work after the original internship. Measurements describe local runs only. [Original app link](https://stanford-rapid-codebook.streamlit.app/)

## Run locally

Use Python 3.12 from the repository root. The first semantic search downloads the pinned MiniLM weights. To prefetch before opening a codebook, run the model command below. Keep all research text local.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -c 'from ai.embeddings import load_embedding_model; load_embedding_model()'
export HF_HUB_OFFLINE=1
python -m streamlit run app.py
```

Select a dataset, open AI Explorer and enter a concept. The related-question mode removes exact text matches. Use the browse and search pages for metadata filters.

## Architecture

CSV → cached pandas cleaning and cadence mapping → active session frame → local Sentence Transformers → exact cosine ranking → Streamlit cards.

The original Explorer already caches model initialization and batched corpus encoding, then computes vectorized scikit-learn cosine scores. Each retrieval deserializes the cached matrix, normalizes again and copies the full frame. The new version shares up to four read-only float32 matrices, normalizes once and selects positions before copying results. An ordered JSON digest, model revision and preprocessing version identify each index. Equal text can share a vector while retaining distinct source rows. A lock serializes calls to the shared encoder. Query vectors are ephemeral. Only use this shared cache for authorized common codebooks.

The Explorer ranks the supplied frame directly. The separate SQLite import expects spreadsheets outside this checkout and rebuilds a questions table. Its unique variable index does little for leading-wildcard text searches. A synthetic EXPLAIN check shows a scan. No measured database bottleneck justified changing that schema. The alternate word-overlap helper is outside this path.

## Reproduce the comparison

```sh
python -m unittest -v
python -m benchmarks.run --original
python -m benchmarks.run
python -m benchmarks.check
python -m benchmarks.evaluate
```

The original module is frozen from 361047b. Use the same cached MiniLM revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 for both. Each fresh process runs on the early-care frame with no extra filters, four Torch CPU threads, ten fixed queries warmed once per path, five passes and 15 results. Local Apple Silicon macOS 15.4, Python 3.12.3, Torch 2.16.0, NumPy 2.5.2, pandas 2.3.3, scikit-learn 1.9.0 and Streamlit 1.68.0. [Original](benchmarks/before.json) · [Updated](benchmarks/after.json)

| Measurement | Original | Updated |
|---|---:|---:|
| Model initialization with local weights | 0.79 s | 0.72 s |
| Index construction | 5.62 s | 5.57 s |
| Cold model through first search after index build, total | 6.50 s | 6.33 s |
| Retrieval median / p95 | 19.91 / 30.13 ms | 3.83 / 8.29 ms |
| Search including query encoding median / p95 | 32.42 / 49.60 ms | 13.84 / 20.48 ms |

Retrieval includes cached matrix lookup, ranking and result assembly with ready texts and query vectors. Backend timing includes extracting texts. Neither includes CSV loading, imports, network or rendering. The 4,255 × 384 matrix occupies 6,535,680 bytes before cache overhead. Exact search fits readily in memory. Median retrieval improved 5.20× (80.8% lower) in this run. Hardware load varies and cold times are single observations.

All ten ordered top-15 lists and rounded scores matched. Eleven unit tests cover ties, missing values, filtering, cache invalidation, row alignment, ranking metrics and SQL. All four Streamlit entry points passed local startup checks.

## What relevance means here

The [fictional fixture](benchmarks/evaluate.py) assigns two relevant documents per topic across two waves before scoring. For 30 probes over 20 documents, [Hit@5, MRR@5 and Recall@5](benchmarks/synthetic.json) were 0.467, 0.467 and 0.317 for TF-IDF and 1.000 each for MiniLM. TF-IDF omits zero-overlap results. This small vocabulary exercise cannot establish research relevance. Next, have independent reviewers label authorized queries and competing matches across waves, then run evaluate locally with zero-based document positions. Do not commit inputs, embeddings or participant data. Benchmark concurrent searches before expanding beyond a shared local workload.

## Original interface screenshots

Home Screen
<img width="1422" height="881" alt="Screenshot 2026-09-04 at 3 36 42 PM" src="https://github.com/user-attachments/assets/21966ed8-2471-497e-a075-803c38e7d353" />

Browse by Question Domain
<img width="1388" height="807" alt="Screenshot 2026-09-04 at 3 39 02 PM" src="https://github.com/user-attachments/assets/ee7fabb5-0be8-49be-a88b-316f760b71e7" />

Results Page Sample
<img width="1361" height="805" alt="Screenshot 2026-09-04 at 3 39 28 PM" src="https://github.com/user-attachments/assets/35978b6c-69a2-41c3-991b-e881685c87d6" />

Advanced Search & Filtering
<img width="1400" height="852" alt="Screenshot 2026-09-04 at 3 40 32 PM" src="https://github.com/user-attachments/assets/2efe703d-3704-4671-9ba5-f51544dae486" />

Conversational Semantic Search Feature Sample
<img width="1334" height="713" alt="Screenshot 2026-09-04 at 4 39 36 PM" src="https://github.com/user-attachments/assets/c232e3bb-210c-486e-8988-151f7589d76f" />

Related Questions Lookup Feature Sample
<img width="1351" height="702" alt="Screenshot 2026-09-04 at 4 41 55 PM" src="https://github.com/user-attachments/assets/2a28813a-8e6f-43c4-a206-c1cec9a4c9a9" />

Follow Up Question Tracker
<img width="1364" height="751" alt="Screenshot 2026-09-04 at 4 44 43 PM" src="https://github.com/user-attachments/assets/48d2da2b-5b0a-43f3-a19f-43594724cd76" />

