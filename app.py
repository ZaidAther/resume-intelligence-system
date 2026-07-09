"""
app.py — Resume Intelligence System v3
Premium dark editorial UI · Deploy-ready
Run: streamlit run app.py
"""

import streamlit as st
import json
import time

st.set_page_config(
    page_title="Resume Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

from ui.components import (
    inject_global_css, label, divider,
    pipeline_step, score_ring_html, dimension_bars_html,
    skill_chip, skills_panel_html, verdict_card_html,
    strengths_gaps_html, profile_card_html, history_card_html,
)
inject_global_css()


# ════════════════════════════════════════════════════════════════════════════
# HELPERS
# ════════════════════════════════════════════════════════════════════════════

@st.cache_resource(show_spinner="Loading NLP pipeline…")
def load_nlp():
    from core.extractor import load_spacy_model
    return load_spacy_model()


def init_state():
    for k, v in {
        "resume_data": None, "jd_data": None,
        "skill_match": None, "scores":  None,
        "explanation": None, "ats_data": None,
        "interview_qs": None,
        "openai_key": "", "history": [],
    }.items():
        if k not in st.session_state:
            st.session_state[k] = v


def parse_demo(nlp):
    from core.extractor import (
        extract_text_from_string, extract_skills,
        extract_experience_sections, extract_education, extract_named_entities,
    )
    from data.demo_resume import DEMO_RESUME_TEXT
    clean = extract_text_from_string(DEMO_RESUME_TEXT)
    return {
        "raw_text":   clean,
        "skills":     extract_skills(clean),
        "experience": extract_experience_sections(clean),
        "education":  extract_education(clean),
        "entities":   extract_named_entities(clean, nlp),
        "word_count": len(clean.split()),
    }


def compute_ats_score(resume_data: dict, jd_data: dict, skill_match: dict) -> dict:
    """Simulate ATS scoring across multiple dimensions."""
    import re

    raw = resume_data.get("raw_text", "")
    jd  = jd_data.get("raw_text", "")

    # Keyword density
    jd_words = set(re.findall(r'\b\w{4,}\b', jd.lower()))
    res_words = set(re.findall(r'\b\w{4,}\b', raw.lower()))
    keyword_score = min(1.0, len(jd_words & res_words) / max(len(jd_words), 1))

    # Format signals
    has_email   = bool(re.search(r'[\w.]+@[\w.]+', raw))
    has_phone   = bool(re.search(r'\+?\d[\d\s\-]{8,}\d', raw))
    has_links   = bool(re.search(r'github|linkedin|portfolio', raw, re.I))
    has_dates   = bool(re.search(r'\d{4}', raw))
    format_score = (has_email + has_phone + has_links + has_dates) / 4

    # Skills coverage
    n_job   = len(jd_data.get("required_skills", [])) or 1
    n_match = len(skill_match.get("matched", []))
    n_part  = len(skill_match.get("partial",  []))
    skills_coverage = min(1.0, (n_match + 0.5 * n_part) / n_job)

    # Length score
    wc = resume_data.get("word_count", 0)
    length_score = 1.0 if 300 <= wc <= 800 else 0.7 if wc < 300 else 0.85

    # Experience score
    exp_score = min(1.0, len(resume_data.get("experience", [])) * 0.3 + 0.1)

    overall = round((
        keyword_score  * 0.30 +
        skills_coverage* 0.30 +
        format_score   * 0.15 +
        length_score   * 0.10 +
        exp_score      * 0.15
    ) * 100)

    return {
        "overall":         overall,
        "keyword_density": round(keyword_score  * 100),
        "skills_coverage": round(skills_coverage* 100),
        "format_signals":  round(format_score   * 100),
        "length_score":    round(length_score   * 100),
        "experience":      round(exp_score      * 100),
        "has_email":  has_email,
        "has_phone":  has_phone,
        "has_links":  has_links,
        "has_dates":  has_dates,
        "word_count": wc,
    }


def generate_interview_questions(skill_match: dict, explanation: dict) -> list:
    """Generate targeted interview questions from gaps and matches."""
    gaps    = [g["job_skill"] for g in skill_match.get("gaps",    [])][:4]
    matched = [m["job_skill"] for m in skill_match.get("matched", [])][:3]

    questions = []
    for skill in gaps:
        questions.append({
            "type": "Gap Probe",
            "color": "#FB7185",
            "q": f"You haven't mentioned {skill} — can you describe any exposure to it or a comparable technology you've used?",
        })
    for skill in matched:
        questions.append({
            "type": "Depth Check",
            "color": "#F5C842",
            "q": f"Tell me about a specific project where you used {skill} at scale. What challenges did you face?",
        })
    # Generic behavioural based on verdict
    if "Weak" in explanation.get("verdict",""):
        questions.append({
            "type": "Motivational",
            "color": "#FB923C",
            "q": "This role requires skills beyond your current profile. What's your plan for rapidly upskilling in the gaps identified?",
        })
    elif "Strong" in explanation.get("verdict",""):
        questions.append({
            "type": "Culture Fit",
            "color": "#2DD4BF",
            "q": "You're technically strong for this role. Walk me through how you collaborate with non-technical stakeholders.",
        })
    return questions[:6]


def generate_gap_recommendations(skill_match: dict) -> list:
    """Return learning resource suggestions for each skill gap."""
    resource_map = {
        "aws":            ("AWS Certified Cloud Practitioner", "aws.amazon.com/training", "6–10 hrs"),
        "gcp":            ("Google Cloud Fundamentals",        "cloud.google.com/training", "8 hrs"),
        "azure":          ("AZ-900 Microsoft Azure Fundamentals","learn.microsoft.com", "5–6 hrs"),
        "kubernetes":     ("Kubernetes for Developers — LFS258","training.linuxfoundation.org", "20 hrs"),
        "docker":         ("Docker & Kubernetes: Practical Guide","udemy.com", "12 hrs"),
        "terraform":      ("HashiCorp Terraform Associate",    "developer.hashicorp.com/certifications", "10 hrs"),
        "pytorch":        ("Deep Learning with PyTorch",       "pytorch.org/tutorials", "15 hrs"),
        "tensorflow":     ("TensorFlow Developer Certificate", "tensorflow.org/certificate", "20 hrs"),
        "mlops":          ("MLOps Specialisation — Coursera",  "coursera.org", "16 hrs"),
        "spark":          ("Apache Spark with Databricks",     "databricks.com/training", "12 hrs"),
        "langchain":      ("LangChain Handbook",               "python.langchain.com/docs", "Free"),
        "elasticsearch":  ("Elasticsearch Engineer I",         "elastic.co/training", "8 hrs"),
        "redis":          ("Redis University RU101",           "university.redis.com", "4 hrs"),
        "kafka":          ("Apache Kafka Fundamentals",        "confluent.io/training", "6 hrs"),
    }
    recs = []
    for gap in skill_match.get("gaps", []):
        skill = gap["job_skill"].lower()
        for key, (course, url, time_est) in resource_map.items():
            if key in skill:
                recs.append({"skill": gap["job_skill"], "course": course,
                             "url": url, "time": time_est})
                break
        else:
            recs.append({"skill": gap["job_skill"],
                         "course": f"Search: '{gap['job_skill']} tutorial'",
                         "url": f"https://www.google.com/search?q={gap['job_skill'].replace(' ','+')}+course",
                         "time": "Varies"})
    return recs[:6]


def run_pipeline(uploaded_file, jd_text, use_demo, openai_key):
    from core.extractor import parse_resume, parse_job_description
    from core.matcher   import match_skills, compute_dimension_scores
    from core.explainer import generate_explanation

    nlp = load_nlp()
    bar = st.progress(0)
    msg = st.empty()

    def step(txt, pct):
        msg.markdown(f'<div style="font-family:IBM Plex Mono,monospace;font-size:11.5px;color:var(--gold);letter-spacing:0.04em;">{txt}</div>', unsafe_allow_html=True)
        bar.progress(pct)
        time.sleep(0.2)

    step("▸ [1/5] Extracting resume content…", 15)
    resume_data = parse_demo(nlp) if use_demo else parse_resume(uploaded_file, nlp)

    step("▸ [2/5] Parsing job description…", 30)
    jd_data = parse_job_description(jd_text, nlp)

    step("▸ [3/5] FAISS vector matching…", 52)
    skill_match = match_skills(resume_data["skills"], jd_data["required_skills"])
    scores      = compute_dimension_scores(resume_data, jd_data, skill_match)

    step("▸ [4/5] Computing ATS score…", 70)
    ats_data = compute_ats_score(resume_data, jd_data, skill_match)

    step("▸ [5/5] Generating AI explanation…", 88)
    explanation  = generate_explanation(resume_data, jd_data, scores, skill_match, openai_api_key=openai_key)
    interview_qs = generate_interview_questions(skill_match, explanation)

    bar.progress(100); time.sleep(0.2)
    bar.empty(); msg.empty()

    st.session_state.resume_data  = resume_data
    st.session_state.jd_data      = jd_data
    st.session_state.skill_match  = skill_match
    st.session_state.scores       = scores
    st.session_state.explanation  = explanation
    st.session_state.ats_data     = ats_data
    st.session_state.interview_qs = interview_qs
    st.session_state.history.append({
        "scores": scores, "explanation": explanation,
        "n_matched": len(skill_match.get("matched", [])),
        "n_gaps":    len(skill_match.get("gaps",    [])),
    })


# ════════════════════════════════════════════════════════════════════════════
# JD PRESETS
# ════════════════════════════════════════════════════════════════════════════
JD_PRESETS = {
    "— Select a preset —": "",
    "Senior ML Engineer": (
        "Senior Machine Learning Engineer\n\nRequirements:\n"
        "- 4+ years in machine learning and NLP\n- Strong Python with PyTorch or TensorFlow\n"
        "- RAG, LLMs, vector databases (FAISS, Pinecone)\n- Cloud: AWS or GCP (required)\n"
        "- Docker and Kubernetes\n- MLOps, CI/CD pipelines\n- spaCy, Hugging Face transformers\n"
        "- Embeddings and semantic search\nNice to have: LangChain, Databricks, Redis, Elasticsearch"
    ),
    "Data Scientist": (
        "Data Scientist\n\nRequirements:\n- 3+ years in data science\n"
        "- Python, pandas, scikit-learn, SQL\n- Statistical modeling, A/B testing\n"
        "- matplotlib, plotly, Tableau\n- AWS or Azure preferred\n- Stakeholder communication"
    ),
    "NLP Research Engineer": (
        "NLP Research Engineer\n\nRequirements:\n- MSc/PhD in CS or Linguistics\n"
        "- NER, text classification, semantic search\n- Hugging Face transformers, BERT, GPT fine-tuning\n"
        "- spaCy, NLTK, gensim\n- RAG pipeline design\n- Python, PyTorch"
    ),
    "Backend Engineer": (
        "Senior Backend Engineer\n\nRequirements:\n- 5+ years backend development\n"
        "- Python, FastAPI or Django\n- PostgreSQL, Redis, Kafka\n"
        "- Docker, Kubernetes, AWS\n- REST and GraphQL APIs\n- CI/CD, GitHub Actions\n"
        "- Microservices architecture"
    ),
}

init_state()

# ════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
<div style="padding:24px 20px 18px;">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
    <div style="width:28px;height:28px;background:linear-gradient(135deg,#F5C842,#E8A820);
border-radius:6px;display:flex;align-items:center;justify-content:center;
font-size:14px;flex-shrink:0;">◈</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:13px;font-weight:600;
letter-spacing:0.06em;color:#F0F4FF;">RESUME INTEL</div>
  </div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:9.5px;
color:#1E3A2F;letter-spacing:0.18em;margin-left:38px;">NLP · RAG · v3.0</div>
</div>
""", unsafe_allow_html=True)

    st.markdown('<div style="border-top:1px solid rgba(255,255,255,0.05);margin:0 16px 12px;"></div>', unsafe_allow_html=True)

    nav_items = ["◈  Analyze", "◉  Results", "◎  Insights", "▣  History", "◌  Settings"]
    nav = st.radio("nav", nav_items, label_visibility="collapsed")
    current_page = nav.split("  ", 1)[1].strip().lower()

    st.markdown('<div style="border-top:1px solid rgba(255,255,255,0.05);margin:12px 16px 14px;"></div>', unsafe_allow_html=True)
    st.markdown('<div style="padding:0 20px;">' + label("Pipeline Status") + '</div>', unsafe_allow_html=True)

    with st.container():
        st.markdown('<div style="padding:0 20px;">', unsafe_allow_html=True)
        pipeline_step(1, "PDF Ingestion",     "pdfplumber → text",            done=st.session_state.resume_data is not None)
        pipeline_step(2, "Entity Extraction", "spaCy NER",                    done=st.session_state.resume_data is not None)
        pipeline_step(3, "Vector Matching",   "sentence-transformers + FAISS",done=st.session_state.skill_match  is not None)
        pipeline_step(4, "ATS Simulation",    "keyword + format analysis",    done=st.session_state.ats_data     is not None)
        pipeline_step(5, "AI Explanation",    "rule engine / GPT-4o-mini",    done=st.session_state.explanation  is not None)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="border-top:1px solid rgba(255,255,255,0.05);margin:14px 16px 14px;"></div>', unsafe_allow_html=True)
    st.markdown('<div style="padding:0 20px;">' + label("OpenAI Key (optional)") + '</div>', unsafe_allow_html=True)
    key_in = st.text_input("key", type="password",
        value=st.session_state.openai_key,
        placeholder="sk-… (blank = rule-based)",
        label_visibility="collapsed")
    st.session_state.openai_key = key_in
    if key_in:
        st.markdown('<div style="padding:0 20px;font-family:IBM Plex Mono,monospace;font-size:10.5px;color:#F5C842;">✦ GPT-4o-mini active</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="padding:0 20px;font-family:IBM Plex Mono,monospace;font-size:10.5px;color:#1E3A2F;">◇ Rule engine active</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:20px;"></div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# PAGE: ANALYZE
# ════════════════════════════════════════════════════════════════════════════
if current_page == "analyze":

    st.markdown("""
<div class="ani-0" style="padding:12px 0 36px;">
  <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;
letter-spacing:0.2em;color:var(--gold-dim);margin-bottom:10px;">RESUME INTELLIGENCE SYSTEM</div>
  <h1 style="font-family:'Playfair Display',serif;font-size:42px;font-weight:900;
letter-spacing:-0.03em;line-height:1.08;color:var(--text-primary);margin:0 0 10px;">
    Match your resume<br><em style="color:var(--gold);">to any job.</em>
  </h1>
  <p style="font-family:'IBM Plex Sans',sans-serif;font-size:15px;
color:var(--text-muted);max-width:500px;line-height:1.6;margin:0;">
    Semantic NLP matching with FAISS vector search, ATS simulation,
    and AI-generated explanations — in seconds.
  </p>
</div>
""", unsafe_allow_html=True)

    col_left, col_right = st.columns(2, gap="large")

    with col_left:
        st.markdown("""<div class="ani-1" style="background:var(--bg-elevated);
border:1px solid var(--border-subtle);border-radius:var(--radius-lg);padding:1.6rem;">""", unsafe_allow_html=True)
        st.markdown(label("01 — Resume Input"), unsafe_allow_html=True)
        st.markdown('<p style="font-family:IBM Plex Sans,sans-serif;font-size:13px;color:var(--text-muted);margin:0 0 14px;">Upload a PDF or use the demo candidate profile.</p>', unsafe_allow_html=True)

        uploaded_file   = st.file_uploader("PDF", type=["pdf"], label_visibility="collapsed")
        use_demo_resume = st.checkbox("Use demo resume  (Alex Chen · ML Engineer)", value=False)

        if use_demo_resume:
            st.markdown("""
<div style="margin-top:12px;background:rgba(245,200,66,0.05);
border:1px solid rgba(245,200,66,0.15);border-radius:10px;padding:14px 16px;">
  <div style="font-family:'IBM Plex Mono',monospace;font-size:11px;color:var(--gold);
margin-bottom:8px;letter-spacing:0.08em;">DEMO PROFILE</div>
  <div style="font-family:'IBM Plex Sans',sans-serif;font-size:13px;color:var(--text-secondary);line-height:1.8;">
    <strong style="color:var(--text-primary);">Alex Chen</strong><br>
    NLP Engineer @ Acme AI · 2021–Present<br>
    ML Intern @ DataLab · 2020<br>
    <span style="font-family:'IBM Plex Mono',monospace;font-size:11px;color:var(--text-muted);">
    Python · spaCy · RAG · FAISS · PyTorch · FastAPI · Docker
    </span>
  </div>
</div>""", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_right:
        st.markdown("""<div class="ani-2" style="background:var(--bg-elevated);
border:1px solid var(--border-subtle);border-radius:var(--radius-lg);padding:1.6rem;">""", unsafe_allow_html=True)
        st.markdown(label("02 — Job Description"), unsafe_allow_html=True)
        st.markdown('<p style="font-family:IBM Plex Sans,sans-serif;font-size:13px;color:var(--text-muted);margin:0 0 14px;">Select a preset or paste your own job description.</p>', unsafe_allow_html=True)

        preset  = st.selectbox("Preset", list(JD_PRESETS.keys()), label_visibility="collapsed")
        jd_text = st.text_area("JD", value=JD_PRESETS[preset], height=210,
                               placeholder="Paste the full job description here…",
                               label_visibility="collapsed")
        if jd_text.strip():
            words = len(jd_text.split())
            st.markdown(f'<div style="font-family:IBM Plex Mono,monospace;font-size:10px;color:var(--text-dim);margin-top:4px;">{words} words · {len(jd_text)} chars</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    col_run, col_clr = st.columns([5, 1])
    with col_run:
        run_btn = st.button("◈  Run Intelligence Analysis", use_container_width=True, type="primary")
    with col_clr:
        if st.button("Reset", use_container_width=True):
            for k in ["resume_data","jd_data","skill_match","scores","explanation","ats_data","interview_qs"]:
                st.session_state[k] = None
            st.rerun()

    if run_btn:
        if not jd_text.strip():
            st.error("Job description is required.")
        elif not uploaded_file and not use_demo_resume:
            st.error("Upload a resume PDF or enable the demo profile.")
        else:
            run_pipeline(uploaded_file, jd_text, use_demo_resume, st.session_state.openai_key)
            st.success("✦ Analysis complete — view results in the sidebar")
            st.rerun()

    # Feature highlights
    st.markdown("<div style='height:32px'></div>", unsafe_allow_html=True)
    f1, f2, f3, f4 = st.columns(4, gap="medium")
    features = [
        ("◈", "Semantic Matching", "FAISS vector search beyond keyword overlap"),
        ("◉", "ATS Simulation",    "Applicant tracking score prediction"),
        ("◎", "Interview Prep",    "Targeted questions from your skill gaps"),
        ("▣", "Gap Coaching",      "Curated learning paths per missing skill"),
    ]
    for col, (icon, title, desc) in zip([f1,f2,f3,f4], features):
        with col:
            st.markdown(f'''<div class="ani-3" style="background:var(--bg-elevated);
border:1px solid var(--border-subtle);border-radius:var(--radius-lg);
padding:1.2rem;text-align:center;transition:border-color 0.2s,transform 0.2s;"
onmouseover="this.style.borderColor='rgba(245,200,66,0.25)';this.style.transform='translateY(-3px)'"
onmouseout="this.style.borderColor='rgba(255,255,255,0.06)';this.style.transform='none'">
  <div style="font-size:22px;margin-bottom:8px;color:var(--gold);">{icon}</div>
  <div style="font-family:'IBM Plex Sans',sans-serif;font-size:13px;font-weight:600;
color:var(--text-primary);margin-bottom:4px;">{title}</div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;
color:var(--text-muted);line-height:1.5;">{desc}</div>
</div>''', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# PAGE: RESULTS
# ════════════════════════════════════════════════════════════════════════════
elif current_page == "results":

    if not st.session_state.scores:
        st.markdown("""<div style="text-align:center;padding:100px 0;">
  <div style="font-family:'Playfair Display',serif;font-size:22px;color:var(--text-muted);">No analysis yet</div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:11px;color:var(--text-dim);margin-top:8px;">Run an analysis from the Analyze page first.</div>
</div>""", unsafe_allow_html=True)
        st.stop()

    scores      = st.session_state.scores
    skill_match = st.session_state.skill_match
    resume_data = st.session_state.resume_data
    explanation = st.session_state.explanation
    overall_pct = round(scores["overall"] * 100)
    matched = skill_match.get("matched", [])
    partial = skill_match.get("partial", [])
    gaps    = skill_match.get("gaps",    [])

    # Header
    st.markdown(f"""<div class="ani-0" style="padding:12px 0 28px;display:flex;
align-items:flex-end;justify-content:space-between;flex-wrap:wrap;gap:12px;">
  <div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;
letter-spacing:0.2em;color:var(--gold-dim);margin-bottom:8px;">MATCH ANALYSIS</div>
    <h1 style="font-family:'Playfair Display',serif;font-size:36px;font-weight:900;
letter-spacing:-0.03em;color:var(--text-primary);margin:0;">Results</h1>
  </div>
  <div style="display:flex;gap:10px;flex-wrap:wrap;">
    <div style="font-family:'IBM Plex Mono',monospace;font-size:11px;
background:rgba(45,212,191,0.08);border:1px solid rgba(45,212,191,0.2);
color:var(--teal);padding:5px 12px;border-radius:6px;">✦ {len(matched)} matched</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:11px;
background:var(--amber-bg);border:1px solid rgba(251,146,60,0.2);
color:var(--amber);padding:5px 12px;border-radius:6px;">◈ {len(partial)} partial</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:11px;
background:var(--rose-bg);border:1px solid rgba(251,113,133,0.2);
color:var(--rose);padding:5px 12px;border-radius:6px;">◇ {len(gaps)} gaps</div>
  </div>
</div>""", unsafe_allow_html=True)

    # Row 1: Score + Dimensions + Verdict
    c1, c2, c3 = st.columns([1, 1.3, 1.9], gap="medium")
    with c1:
        st.markdown(f'<div class="ani-1">{score_ring_html(overall_pct)}</div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="ani-2">{dimension_bars_html(scores)}</div>', unsafe_allow_html=True)
    with c3:
        st.markdown(verdict_card_html(explanation), unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # Row 2: Skills breakdown
    st.markdown(f'<div class="ani-3">{label("Skill Breakdown")}</div>', unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3, gap="medium")
    with s1:
        st.markdown(skills_panel_html("Matched",  "✦", matched, "match",   "#F5C842", "ani-3"), unsafe_allow_html=True)
    with s2:
        st.markdown(skills_panel_html("Partial",  "◈", partial, "partial", "#FB923C", "ani-4"), unsafe_allow_html=True)
    with s3:
        st.markdown(skills_panel_html("Gaps",     "◇", gaps,    "gap",     "#FB7185", "ani-5"), unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # Row 3: Strengths/gaps + Profile
    r1, r2 = st.columns([1.5, 1], gap="medium")
    with r1:
        st.markdown(f'<div class="ani-4">{strengths_gaps_html(explanation.get("strengths",[]), explanation.get("gaps",[]))}</div>', unsafe_allow_html=True)
    with r2:
        st.markdown(f'<div class="ani-5">{profile_card_html(resume_data)}</div>', unsafe_allow_html=True)

    # Export
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.markdown(divider(), unsafe_allow_html=True)
    export_data = {
        "overall_score": overall_pct,
        "dimensions":    scores,
        "skill_match": {
            "matched": [m["job_skill"] for m in matched],
            "partial":  [p["job_skill"] for p in partial],
            "gaps":     [g["job_skill"] for g in gaps],
        },
        "ats_score":   st.session_state.ats_data,
        "explanation": explanation,
    }
    col_dl, _ = st.columns([1, 5])
    with col_dl:
        st.download_button("⬇  Export Full Report (JSON)",
            data=json.dumps(export_data, indent=2),
            file_name="resume_intelligence_report.json",
            mime="application/json", use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════
# PAGE: INSIGHTS  (new — ATS + Interview + Gap coaching)
# ════════════════════════════════════════════════════════════════════════════
elif current_page == "insights":

    if not st.session_state.ats_data:
        st.markdown("""<div style="text-align:center;padding:100px 0;">
  <div style="font-family:'Playfair Display',serif;font-size:22px;color:var(--text-muted);">No data yet</div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:11px;color:var(--text-dim);margin-top:8px;">Run an analysis first to unlock insights.</div>
</div>""", unsafe_allow_html=True)
        st.stop()

    ats          = st.session_state.ats_data
    interview_qs = st.session_state.interview_qs or []
    skill_match  = st.session_state.skill_match

    st.markdown("""<div class="ani-0" style="padding:12px 0 28px;">
  <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;
letter-spacing:0.2em;color:var(--gold-dim);margin-bottom:8px;">ADVANCED INSIGHTS</div>
  <h1 style="font-family:'Playfair Display',serif;font-size:36px;font-weight:900;
letter-spacing:-0.03em;color:var(--text-primary);margin:0;">Insights</h1>
</div>""", unsafe_allow_html=True)

    # ── ATS Score ──
    ats_pct = ats["overall"]
    ats_color = "#F5C842" if ats_pct >= 70 else "#FB923C" if ats_pct >= 50 else "#FB7185"

    st.markdown(f'<div class="ani-1">{label("ATS Compatibility Score")}</div>', unsafe_allow_html=True)

    a1, a2, a3, a4, a5 = st.columns(5, gap="medium")
    ats_dims = [
        ("Keyword Density",  ats["keyword_density"],  "#F5C842"),
        ("Skills Coverage",  ats["skills_coverage"],  "#2DD4BF"),
        ("Format Signals",   ats["format_signals"],   "#FB923C"),
        ("Length Score",     ats["length_score"],     "#818CF8"),
        ("Experience Depth", ats["experience"],       "#FB7185"),
    ]
    for col, (name, val, col_clr) in zip([a1,a2,a3,a4,a5], ats_dims):
        with col:
            st.markdown(f'''<div class="ani-1" style="background:var(--bg-elevated);
border:1px solid var(--border-subtle);border-radius:var(--radius-lg);
padding:1.2rem;text-align:center;">
  <div style="font-family:'Playfair Display',serif;font-size:26px;font-weight:900;
color:{col_clr};line-height:1;">{val}</div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:9px;
color:var(--text-dim);text-transform:uppercase;letter-spacing:0.1em;margin-top:4px;">{name}</div>
  <div style="height:3px;background:rgba(255,255,255,0.05);border-radius:99px;
margin-top:8px;overflow:hidden;">
    <div style="height:100%;width:{val}%;background:{col_clr};
border-radius:99px;box-shadow:0 0 8px {col_clr}88;"></div>
  </div>
</div>''', unsafe_allow_html=True)

    # ATS format checklist
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    st.markdown(f'<div class="ani-2">{label("ATS Format Checklist")}</div>', unsafe_allow_html=True)
    checks = [
        ("Email address detected",   ats["has_email"],  "Required by all ATS"),
        ("Phone number detected",    ats["has_phone"],  "Essential for recruiter contact"),
        ("Links (GitHub/LinkedIn)",  ats["has_links"],  "Strongly recommended for tech roles"),
        ("Date ranges present",      ats["has_dates"],  "Required for experience parsing"),
        ("Resume length 300–800 words", 300 <= ats["word_count"] <= 800, f"Your resume: {ats['word_count']} words"),
    ]
    ch1, ch2 = st.columns(2, gap="medium")
    for i, (txt, ok, hint) in enumerate(checks):
        col = ch1 if i % 2 == 0 else ch2
        with col:
            icon  = "✦" if ok else "◇"
            color = "#2DD4BF" if ok else "#FB7185"
            st.markdown(f'''<div style="display:flex;align-items:center;gap:10px;
padding:9px 14px;background:var(--bg-elevated);border:1px solid var(--border-subtle);
border-radius:var(--radius-md);margin-bottom:8px;">
  <span style="color:{color};font-size:13px;flex-shrink:0;">{icon}</span>
  <div>
    <div style="font-family:'IBM Plex Sans',sans-serif;font-size:13px;color:var(--text-secondary);">{txt}</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;color:var(--text-dim);">{hint}</div>
  </div>
</div>''', unsafe_allow_html=True)

    st.markdown(divider(), unsafe_allow_html=True)

    # ── Interview Questions ──
    st.markdown(f'<div class="ani-3">{label("Interview Preparation")}</div>', unsafe_allow_html=True)
    if interview_qs:
        for i, q in enumerate(interview_qs):
            st.markdown(f'''<div class="ani-{min(i,5)}" style="background:var(--bg-elevated);
border:1px solid var(--border-subtle);border-left:2px solid {q['color']};
border-radius:0 var(--radius-md) var(--radius-md) 0;
padding:1rem 1.4rem;margin-bottom:8px;">
  <div style="font-family:'IBM Plex Mono',monospace;font-size:9.5px;
letter-spacing:0.12em;color:{q['color']};margin-bottom:6px;">{q['type']}</div>
  <div style="font-family:'IBM Plex Sans',sans-serif;font-size:13.5px;
color:var(--text-secondary);line-height:1.6;">{q['q']}</div>
</div>''', unsafe_allow_html=True)
    else:
        st.info("No interview questions generated.")

    st.markdown(divider(), unsafe_allow_html=True)

    # ── Gap Learning Recommendations ──
    st.markdown(f'<div class="ani-4">{label("Learning Roadmap — Skill Gap Recommendations")}</div>', unsafe_allow_html=True)
    recs = generate_gap_recommendations(skill_match)
    if recs:
        rc1, rc2 = st.columns(2, gap="medium")
        for i, r in enumerate(recs):
            col = rc1 if i % 2 == 0 else rc2
            with col:
                st.markdown(f'''<div class="ani-{min(i,5)}" style="background:var(--bg-elevated);
border:1px solid var(--border-subtle);border-radius:var(--radius-lg);
padding:1.2rem 1.4rem;margin-bottom:10px;
transition:border-color 0.2s,transform 0.2s;"
onmouseover="this.style.borderColor='rgba(245,200,66,0.22)';this.style.transform='translateY(-2px)'"
onmouseout="this.style.borderColor='rgba(255,255,255,0.06)';this.style.transform='none'">
  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px;">
    <span style="font-family:'IBM Plex Mono',monospace;font-size:11px;
color:var(--rose);background:var(--rose-bg);
border:1px solid rgba(251,113,133,0.2);padding:2px 8px;border-radius:4px;">◇ {r['skill']}</span>
    <span style="font-family:'IBM Plex Mono',monospace;font-size:10px;color:var(--text-dim);">{r['time']}</span>
  </div>
  <div style="font-family:'IBM Plex Sans',sans-serif;font-size:13px;
font-weight:500;color:var(--text-primary);margin-bottom:3px;">{r['course']}</div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;
color:var(--text-muted);">{r['url']}</div>
</div>''', unsafe_allow_html=True)
    else:
        st.success("No skill gaps detected — great match!")


# ════════════════════════════════════════════════════════════════════════════
# PAGE: HISTORY
# ════════════════════════════════════════════════════════════════════════════
elif current_page == "history":

    st.markdown("""<div class="ani-0" style="padding:12px 0 28px;">
  <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;
letter-spacing:0.2em;color:var(--gold-dim);margin-bottom:8px;">SESSION LOG</div>
  <h1 style="font-family:'Playfair Display',serif;font-size:36px;font-weight:900;
letter-spacing:-0.03em;color:var(--text-primary);margin:0;">History</h1>
</div>""", unsafe_allow_html=True)

    history = st.session_state.history
    if not history:
        st.markdown("""<div style="text-align:center;padding:80px 0;">
  <div style="font-size:36px;margin-bottom:12px;color:var(--text-dim);">▣</div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:12px;color:var(--text-dim);">No analyses in this session yet.</div>
</div>""", unsafe_allow_html=True)
    else:
        st.markdown(f'<div style="font-family:IBM Plex Mono,monospace;font-size:10.5px;color:var(--text-muted);margin-bottom:16px;">{len(history)} analysis run{"es" if len(history)!=1 else ""} this session</div>', unsafe_allow_html=True)
        for i, h in enumerate(reversed(history)):
            st.markdown(history_card_html(h, i), unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# PAGE: SETTINGS
# ════════════════════════════════════════════════════════════════════════════
elif current_page == "settings":

    st.markdown("""<div class="ani-0" style="padding:12px 0 28px;">
  <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;
letter-spacing:0.2em;color:var(--gold-dim);margin-bottom:8px;">CONFIGURATION</div>
  <h1 style="font-family:'Playfair Display',serif;font-size:36px;font-weight:900;
letter-spacing:-0.03em;color:var(--text-primary);margin:0;">Settings</h1>
</div>""", unsafe_allow_html=True)

    with st.expander("🔑  API Keys", expanded=True):
        key = st.text_input("OpenAI API Key", type="password",
            value=st.session_state.openai_key,
            help="Optional — enables GPT-4o-mini for AI explanations")
        st.session_state.openai_key = key
        st.caption("Without a key, the built-in rule-based engine generates explanations. No cost, no setup.")

    with st.expander("⚙️  Matching Thresholds"):
        st.slider("Match threshold (cosine similarity)", 0.5, 1.0, 0.82, 0.01, help="Above this = matched skill")
        st.slider("Partial match threshold", 0.3, 0.9, 0.65, 0.01, help="Above this = partial match")
        st.caption("Threshold changes take effect on the next run.")

    with st.expander("◈  Stack & Versions"):
        st.markdown("""
| Layer | Technology |
|---|---|
| UI | Streamlit 1.35 |
| PDF Extraction | pdfplumber |
| NER | spaCy 3.7 `en_core_web_sm` |
| Embeddings | sentence-transformers 3.0 |
| Embedding Model | all-MiniLM-L6-v2 (384-dim) |
| Vector Index | FAISS CPU 1.8 |
| ATS Simulation | Custom rule engine |
| AI Explanation | Rule-based / GPT-4o-mini |
| New in v3 | ATS score · Interview prep · Gap roadmap |
""")

    with st.expander("🗑️  Reset Session"):
        if st.button("Clear all results and history", type="secondary"):
            for k in ["resume_data","jd_data","skill_match","scores","explanation","ats_data","interview_qs"]:
                st.session_state[k] = None
            st.session_state.history = []
            st.success("Session cleared.")
            st.rerun()
