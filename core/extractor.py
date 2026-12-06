"""
core/extractor.py
Handles PDF text extraction and spaCy-based NER for resumes and job descriptions.
"""

import re
from pathlib import Path


SKILL_KEYWORDS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "scala",
    "r", "sql", "nosql", "bash", "shell",
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "reinforcement learning",
    "pytorch", "tensorflow", "keras", "scikit-learn", "sklearn", "xgboost", "lightgbm",
    "hugging face", "transformers", "bert", "gpt", "llm", "rag",
    "spacy", "nltk", "gensim",
    "pandas", "numpy", "matplotlib", "seaborn", "plotly",
    "spark", "hadoop", "kafka", "airflow", "dbt",
    "docker", "kubernetes", "k8s", "terraform", "ansible",
    "aws", "gcp", "azure", "s3", "ec2", "lambda", "bigquery", "databricks",
    "git", "github", "gitlab", "ci/cd", "jenkins",
    "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "pinecone", "faiss",
    "fastapi", "flask", "django", "react", "vue", "node.js",
    "streamlit", "gradio",
    "agile", "scrum", "jira",
    "vector database", "embeddings", "semantic search", "fine-tuning",
    "data engineering", "data science", "mlops", "devops",
    "llama", "langchain", "llamaindex", "openai", "anthropic",
]


def extract_text_from_pdf(uploaded_file) -> str:
    """Extract raw text from an uploaded PDF file object."""
    import pdfplumber
    text_parts = []
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


def extract_text_from_string(text: str) -> str:
    """Clean and normalize raw text."""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    return text.strip()


def extract_skills(text: str) -> list[str]:
    """Extract skill keywords from text using pattern matching."""
    text_lower = text.lower()
    found = []
    for skill in SKILL_KEYWORDS:
        # Lookarounds instead of \b: \b fails after symbols, so "c++" and "c#" could never match.
        pattern = r'(?<![\w+#])' + re.escape(skill) + r'(?![\w+#])'
        if re.search(pattern, text_lower):
            found.append(skill)
    return list(dict.fromkeys(found))


def extract_experience_sections(text: str) -> list[dict]:
    """Extract job experience entries using regex heuristics."""
    experience = []

    date_pattern = r'((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{4}|\d{4})\s*[-–—]\s*((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{4}|\d{4}|present|current)'
    
    lines = text.split('\n')
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
        date_match = re.search(date_pattern, line, re.IGNORECASE)
        if date_match:
            title_line = lines[i-1].strip() if i > 0 else line
            if len(title_line) > 3 and len(title_line) < 120:
                start = date_match.group(1)
                end = date_match.group(2)
                experience.append({
                    "title": title_line[:80],
                    "start": start,
                    "end": end,
                    "duration": _calc_duration(start, end),
                })

    if not experience:
        experience = _fallback_experience(text)

    return experience[:5]


def _calc_duration(start: str, end: str) -> str:
    import datetime
    months = {
        'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
        'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
    }
    try:
        def parse_date(s):
            s = s.lower().strip()
            if s in ('present', 'current'):
                return datetime.date.today()
            for abbr, num in months.items():
                if abbr in s:
                    year = int(re.search(r'\d{4}', s).group())
                    return datetime.date(year, num, 1)
            year = int(re.search(r'\d{4}', s).group())
            return datetime.date(year, 1, 1)

        d1 = parse_date(start)
        d2 = parse_date(end)
        diff = (d2.year - d1.year) * 12 + (d2.month - d1.month)
        years, mos = divmod(abs(diff), 12)
        parts = []
        if years:
            parts.append(f"{years}yr")
        if mos:
            parts.append(f"{mos}mo")
        return " ".join(parts) if parts else "<1mo"
    except Exception:
        return "–"


def _fallback_experience(text: str) -> list[dict]:
    patterns = [
        r'(\d+)\+?\s+years?\s+(?:of\s+)?experience',
        r'experience[:\s]+(\d+)\+?\s+years?',
    ]
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            return [{"title": "Industry experience", "start": "–", "end": "–", "duration": f"{m.group(1)}yr+"}]
    return []


# Whole-word degree patterns. Plain substrings caused false hits such as "will be responsible"
# (matched "be ") or "mastered Python" (matched "master").
_DEGREE_RE = re.compile(
    r"\b(ph\.?\s?d|doctorate|master'?s?|m\.?\s?sc|mba|bachelor'?s?|b\.?\s?sc|b\.s\.|b\.?\s?eng|b\.?\s?tech|associate(?:'s)? (?:degree|of))(?![\w])",
    re.IGNORECASE,
)
# Short degree codes: upper case only (so the verb "be" never matches), and M.S./M.A. only with
# dots (so "MS Excel" never matches).
_DEGREE_CODE_RE = re.compile(r"\b(?:B\.?E|B\.?A)\b|\bM\.[SA]\.")


def extract_education(text: str) -> list[dict]:
    """Extract education entries."""
    results = []
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if _DEGREE_RE.search(line) or _DEGREE_CODE_RE.search(line):
            year_match = re.search(r'20\d{2}|19\d{2}', line)
            year = year_match.group() if year_match else ""
            uni_line = lines[i+1].strip() if i+1 < len(lines) else ""
            results.append({
                "degree": line.strip()[:80],
                "institution": uni_line[:60] if len(uni_line) < 80 else "",
                "year": year,
            })
    return results[:3]


def load_spacy_model():
    """Load spaCy model, falling back to blank if not installed."""
    import spacy
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        return spacy.blank("en")


def extract_named_entities(text: str, nlp) -> dict:
    """Run spaCy NER on text."""
    doc = nlp(text[:10000])
    entities = {"ORG": [], "PERSON": [], "GPE": [], "DATE": []}
    for ent in doc.ents:
        if ent.label_ in entities:
            val = ent.text.strip()
            if val and val not in entities[ent.label_]:
                entities[ent.label_].append(val)
    for key in entities:
        entities[key] = entities[key][:8]
    return entities


def parse_resume(uploaded_file, nlp) -> dict:
    """Full resume parsing pipeline."""
    raw_text = extract_text_from_pdf(uploaded_file)
    clean_text = extract_text_from_string(raw_text)
    return {
        "raw_text": clean_text,
        "skills": extract_skills(clean_text),
        "experience": extract_experience_sections(clean_text),
        "education": extract_education(clean_text),
        "entities": extract_named_entities(clean_text, nlp),
        "word_count": len(clean_text.split()),
    }


def parse_job_description(text: str, nlp) -> dict:
    """Parse a job description string."""
    clean_text = extract_text_from_string(text)
    return {
        "raw_text": clean_text,
        "required_skills": extract_skills(clean_text),
        "entities": extract_named_entities(clean_text, nlp),
        "word_count": len(clean_text.split()),
    }
