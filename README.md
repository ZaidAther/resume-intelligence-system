# 🧠 Resume Intelligence System

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![spaCy](https://img.shields.io/badge/NLP-spaCy-09A3D5)
![FAISS](https://img.shields.io/badge/vectors-FAISS-0467DF)
![Sentence Transformers](https://img.shields.io/badge/embeddings-sentence--transformers-yellow)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B)
![License](https://img.shields.io/badge/license-MIT-green)
[![CI](https://github.com/ZaidAther/resume-intelligence-system/actions/workflows/ci.yml/badge.svg)](https://github.com/ZaidAther/resume-intelligence-system/actions/workflows/ci.yml)

> **Hybrid NLP + RAG semantic resume-job matching with explainable AI scoring**

A production-grade Streamlit application that extracts structured data from resumes and job descriptions, computes semantic match scores using vector embeddings, and generates natural-language explanations — going far beyond simple keyword matching.

---

## 🔥 What It Does

| Input | Output |
|---|---|
| Resume (PDF upload) | Extracted skills, experience, education |
| Job description (text) | Required skill inventory |
| Both combined | Semantic match score + AI explanation |

**Example output:**
> *"Candidate matches 80% of core skills — strong NLP and RAG alignment. Primary gap is cloud infrastructure: no AWS or GCP experience detected. Recommend for technical screen with cloud upskilling note."*

---

## 🏗️ Architecture

```
resume_intelligence/
├── app.py                    # Streamlit multi-page application
├── requirements.txt
├── .env.example
├── .streamlit/
│   └── config.toml           # Theme configuration
│
├── core/
│   ├── extractor.py          # PDF parsing + spaCy NER entity extraction
│   ├── matcher.py            # Sentence-transformer embeddings + FAISS vector search
│   └── explainer.py          # Rule-based & OpenAI GPT-4o-mini explanation engine
│
├── ui/
│   └── components.py         # Reusable Streamlit UI components (charts, chips, badges)
│
└── data/
    └── demo_resume.py        # Embedded demo resume for testing
```

### Pipeline Steps

```
PDF Upload
    ↓
pdfplumber → raw text extraction
    ↓
spaCy NER → skills, experience, education, named entities
    ↓
sentence-transformers → dense vector embeddings (all-MiniLM-L6-v2)
    ↓
FAISS IndexFlatIP → semantic skill matching (cosine similarity)
    ↓
Dimension scoring → skills / experience / semantic / cloud_infra
    ↓
GPT-4o-mini OR rule engine → natural language explanation
    ↓
Streamlit dashboard → interactive results
```

---

## ⚡ Quick Start

### 1. Clone / download the project

```bash
cd resume_intelligence
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the spaCy model

```bash
python -m spacy download en_core_web_sm
```

### 5. (Optional) Set up OpenAI for AI explanations

```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

Without a key, the system uses a built-in rule-based explanation engine — fully functional, no cost.

### 6. Run the app

```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## 🧪 Testing Without a PDF

The app includes a **demo resume** (Alex Chen, ML Engineer) — tick the checkbox on the Analyze page to load it instantly and test the full pipeline without uploading a file.

---

## 📊 Scoring Breakdown

| Dimension | Weight | Description |
|---|---|---|
| **Skills** | 40% | Semantic similarity of candidate skills vs. required skills |
| **Semantic** | 25% | Overall cosine similarity of resume vs. JD embeddings |
| **Experience** | 20% | Depth and number of work experience entries |
| **Cloud / Infra** | 15% | Presence of cloud keywords (AWS, GCP, Azure, K8s…) |

---

## 🎨 Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit 1.35 |
| PDF parsing | pdfplumber |
| NER | spaCy 3.7 (`en_core_web_sm`) |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`) |
| Vector search | FAISS (CPU) |
| AI explanation | OpenAI GPT-4o-mini / rule-based fallback |
| Charts | Plotly |
| Data | pandas, numpy |

---

## 📁 Pages

| Page | Description |
|---|---|
| 🔍 **Analyze** | Upload resume + paste JD → run pipeline |
| 📊 **Results** | Score gauge, skill chips, AI explanation, export |
| 📜 **History** | All analyses from current session |
| ⚙️ **Settings** | API key, thresholds, system info |

---

## 📤 Export

Results can be exported as a structured **JSON report** from the Results page, containing:
- Dimension scores
- Matched / partial / gap skill lists
- Full AI explanation and recommendation

---

## 🧪 Tests

27 unit tests cover skill, experience and education extraction, dimension scoring and the rule-based explainer. Embeddings are faked, so no model downloads are needed:

```bash
pip install pytest
pytest -q
```

---

## 🔮 Future Improvements

- [ ] Multi-resume batch processing
- [ ] Persistent history (SQLite)
- [ ] Resume rewriting suggestions per gap
- [ ] Fine-tuned domain-specific skill extractor
- [ ] ATS score simulation
- [ ] Interview question generation based on gaps

---

## 📄 License

MIT — free to use, modify, and extend.
