# Media Archive FAQ Assistant

A simple FAQ chatbot prototype built with Python, Flask, and Sentence Transformers.

**Assigned topic:** Media Archive FAQ — Sentence Embeddings and Source Identifiers.

## Features

- Semantic FAQ matching using multilingual MiniLM embeddings.
- Cosine similarity for selecting the most relevant FAQ.
- Source identifiers for retrieved answers.
- Rejection of low-similarity questions using a threshold of 0.60.
- Browser-based chat interface built with Flask.

## Dataset

The project uses a self-created dataset for a fictional media archive.

- `faq.csv`: 12 questions, answers, and source identifiers.
- `faq_variants.csv`: 24 additional question formulations.

The FAQ data does not represent the policies of a real media archive.

## Installation

Python 3.11 is recommended.

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

The multilingual MiniLM model is downloaded from Hugging Face on the first run, unless it is already cached locally.

## Running the application

```bash
python app.py
```

Open:

http://127.0.0.1:8904/

For the console version:

```bash
python faq_engine.py
```

## Benchmark

The chatbot was evaluated using 20 fixed questions:

| Category | Baseline | Improved |
|---|---:|---:|
| Direct | 3/5 | 4/5 |
| Paraphrased | 3/5 | 3/5 |
| Noisy | 2/5 | 2/5 |
| Unanswerable | 5/5 | 5/5 |
| **Total** | **13/20** | **14/20** |

The improved version uses 24 additional question formulations. The threshold remains 0.60.

The repeated evaluation on the same 20 questions is exploratory, not an independent held-out assessment.

## Limitations

The chatbot can confuse semantically similar FAQ topics and may reject supported questions that contain spelling mistakes.

The similarity score is not a calibrated probability of correctness.

## Project files

- `app.py` — Flask web interface.
- `faq_engine.py` — sentence embedding retrieval engine.
- `faq.csv` — original FAQ entries and source identifiers.
- `faq_variants.csv` — additional question formulations.
- `benchmark.py` — automated benchmark.
- `benchmark_cases.csv` — 20 fixed test questions.
- `benchmark_baseline.csv` — baseline test results.
- `benchmark_results.csv` — improved test results.
- `MediaArchiveFAQ_Benchmark_Formatted.xlsx` — completed benchmark template.

## Model

`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

The pretrained encoder is used without fine-tuning. The FAQ dataset, semantic retrieval pipeline, source mapping, rejection logic, and web interface are implemented in this project.