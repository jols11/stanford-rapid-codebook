# Explaining the RAPID codebook explorer

## Start with the researcher

Imagine a researcher looking for a concept across survey waves. One wave may use a different phrase or variable name. Searching for a literal word alone can leave the researcher unaware of another relevant question. The explorer offers metadata filters, browsing and semantic search. A result is a candidate to inspect. Researchers still need to check the intended population, time period and response choices before comparing answers.

**A 30-second answer.** “My internship involved building tools for navigating longitudinal surveys. In a separate follow-up, I profiled the existing semantic search. It already cached the model and batched embeddings. I removed repeated matrix normalization and full-table copying. On a local 4,255-row codebook, median retrieval dropped from 19.91 to 3.83 milliseconds across 50 searches per implementation. I checked ordered results and scores on ten distinct probes. Real relevance judgments are still pending.”

Keep that boundary clear. This branch supplies evidence for a local follow-up. It cannot establish a production speedup, adoption, the size of a response database or a Stanford deployment.

## Trace one click

1. Python runs a Streamlit page again after an interaction. The CSV loader in utils/data_loader.py cleans names, prepares cadence columns and expands references in display logic. pandas holds rows and columns in a DataFrame. The active frame comes from session state. Two groups load 4,255 and 2,106 rows. Repeated wording is possible.
2. The AI Explorer calls search_semantic or get_related_questions. Both delegate to the same function. A blank query or empty frame gives no results. Missing question values become empty strings for encoding. Filtering the frame first restricts which rows compete.
3. A Sentence Transformer is a neural network that turns a sentence into numbers. It tokenizes text, creates context-dependent token representations and pools them into a fixed-length vector. We use pretrained MiniLM weights for inference. We did no model training. Similar meanings often have similar vector directions, but short questions may lose context and long inputs may be truncated.
4. The ordered question list identifies a cached matrix. A miss encodes batches of 32. Each row has 384 float32 values. The scorer uses the direction of each vector and compares the query with every row.
5. Multiply cosine scores by 100, round to one decimal and sort descending, just as the original did. A displayed 80 means cosine near 0.8. It does not mean an 80% chance of relevance. Related mode excludes all exact text matches, even if several waves share wording.
6. Use positional indices to select the rows, preserving original metadata and index labels. Copy only the winners before attaching scores. The Explorer requests 15 semantic matches. Related mode has a separate user-selected limit.

## Work through the math

Cosine similarity is the dot product divided by the product of the two lengths. For (3,4) and (6,8), the dot product is 50 and the lengths are 5 and 10. The cosine is 1. Normalize each vector by dividing by its length and both become (0.6,0.8). Their dot product is now directly 1. A perpendicular vector like (−4,3) scores zero against (3,4).

scikit-learn handles normalization, including zero rows. NumPy multiplies the query by the transposed matrix in compiled code. The original scikit-learn cosine routine was already vectorized. Moving document normalization outside the repeated request is the important distinction. Small floating-point changes near a rounding boundary can still reorder results.

For N rows, D dimensions, B bytes of text, C columns and k requested hits, warm retrieval takes a linear pass over B to construct the key, O(ND) scoring, typically O(N log N) full sorting and roughly O(kC) result copying, plus query inference. The persistent matrix uses O(ND) space. Here 4,255 × 384 × 4 = 6,535,680 bytes, about 6.23 MiB. This excludes model weights, temporary arrays, pandas and other cached frames. Four cached entries can consume more. Transformer inference depends on token lengths and batch hardware. Ordinary self-attention compares token pairs, so its attention work grows quadratically with sequence length for fixed width.

## Engineering tradeoffs

- **Why Streamlit?** It keeps the existing UI close to the Python analysis code. Its rerun model makes caching important. Session state selects a dataset. Shared resource caches span sessions, so an application serving different permission groups would need isolation before use.
- **Why a digest?** JSON encodes text boundaries unambiguously. Hashing the entire ordered content catches a changed or reordered question. The model name, pinned revision and preprocessing tag are separate key inputs. The underscore-prefixed argument carries the raw tuple without an additional Streamlit hash. If metadata alone changes, vectors still match the text positions and results use current metadata. Increment the preprocessing version whenever the mapping changes.
- **Why read-only resources?** Streamlit data caches deserialize copies. Resource caches return the same object. Marking the matrix read-only guards against accidental edits. The encoder lock protects shared inference, at the cost of queuing simultaneous users. A concurrency benchmark would be necessary before making throughput claims.
- **Why full sort?** A partial selection can reduce average sorting work, but rounding creates ties. A boundary tie can change which rows survive. Preserving the prior pandas order was valuable at this size. For a larger corpus, define an explicit stable secondary key with researchers before changing it.
- **Why exact search?** A small dense matrix fits in memory. An approximate index would introduce recall and lifecycle tradeoffs. Revisit that choice if measured latency or memory violates a defined target. Disk persistence would also need approval, encryption and retention controls.
- **Why no SQL migration?** The Explorer receives pandas data directly. The separate SQLite importer expects spreadsheets and drops and recreates a table. Do not run it against a valuable database. Its unique variable index helps equality lookups. A leading wildcard search commonly scans, as the synthetic plan demonstrates. An index on module might help a selective filter in a different workload. Measure real plans and frequency before changing the schema.

## Explain the evidence

Run the commands in the [README](../README.md) in separate Python processes. First warm the model files locally, then work offline. The frozen baseline matches the original source at 361047b. Both paths use the same ten broad queries five times, the early-care frame, top 15, CPU thread count and warm-up. A new process clears memory caches. Download time is excluded.

| Local measurement | Original | Follow-up |
|---|---:|---:|
| Cold start through first result after explicit index construction | 6.50 s | 6.33 s |
| Index build | 5.62 s | 5.57 s |
| Warm retrieval median / p95 | 19.91 / 30.13 ms | 3.83 / 8.29 ms |
| Warm backend with query encoding median / p95 | 32.42 / 49.60 ms | 13.84 / 20.48 ms |

A median splits the sample in half. The 95th percentile estimates a slower request near the tail. Divide original median by new median for 5.20×. Subtract their ratio in the opposite direction from one for 80.8% lower retrieval latency. The backend median fell about 57.3%. Browser rendering and network time are outside both measurements. Cold measurements are single observations. Ten unique queries repeated five times give limited evidence about new users and concurrent traffic.

**Correctness and relevance answer different questions.** The parity check matched all ten ordered top-15 lists and rounded scores within 0.001. Eleven unit tests use tiny deterministic vectors, a temporary in-memory SQL table and known rankings to isolate behavior. The four Streamlit entry points also started in AppTest. None of this proves relevance.

TF-IDF gives weight to terms frequent in one document but uncommon across documents. The lexical baseline drops zero-overlap results. The constructed evaluation pairs two fictional wave documents per topic with three probes. On these 30 probes, MiniLM scored 1.000 on all three measures. TF-IDF scored 0.467 Hit@5, 0.467 MRR@5 and 0.317 Recall@5. The vocabulary and topic separation make the fixture easy. Never quote these as RAPID quality.

If the first correct document is third and the other relevant document is absent, Hit@5 is 1, reciprocal rank is 1/3 and Recall@5 is 1/2. Average over queries. Recall needs complete labels. For a real evaluation, recruit authorized reviewers, define relevance across waves, blind them to system order, adjudicate disagreements, freeze labels and evaluate untouched probes. Keep all private text, judgments and vectors inside approved storage. Publish only approved aggregates. Avoid logging raw queries.

## Interview practice

**How did you know what to optimize?** I traced the actual Explorer import. A similarly named helper uses word overlap, but this page calls ai/embeddings.py. The initial path already cached encoding. I timed retrieval separately to expose work that remained on every request. The comparison measures the combined changes. An ablation would isolate each contribution.

**What could break row alignment?** Sorting metadata without applying the same permutation to vectors. I key the index by ordered text and apply positions to the same frame. Duplicate index labels are safe. I would carry immutable source IDs in any persisted format.

**Can the model make a high-confidence mistake?** Yes. Related vocabulary can hide opposite meanings, different populations or negation. Cosine is a geometric score. Show original context and test hard negatives.

**What if latency rose tenfold next month?** Separate model initialization, index misses, lock wait, inference, ranking and rendering. Check frame size, cache churn and hardware first. Use aggregate telemetry without query text.

**How would you transfer this to a customer deployment?** Agree on a relevant-result definition, access boundaries and a latency target with users. Measure their workflow, compare against their current search, run a limited pilot and retain a rollback path.

## Exercises without AI

1. Compute cosine for three two-dimensional documents and rank them by hand. Repeat after multiplying one document by ten.
2. Add a test with duplicate labels and reordered rows. Predict which metadata returns before running it.
3. Change one optimization at a time on a scratch branch. Repeat warm runs in alternating order. Report variability and whether the original conclusion survives.
4. Create five fictional hard negatives involving negation. Calculate all three ranking metrics on paper and compare against the harness.
5. Draw the session and shared-cache boundaries. Explain what must change if two research teams have different dataset permissions.
