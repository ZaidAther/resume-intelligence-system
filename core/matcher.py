"""
core/matcher.py
Sentence-transformer embeddings + FAISS vector search for semantic resume-job matching.
All heavy imports (faiss, sentence_transformers, numpy) are lazy — only loaded when
the functions are actually called, so the app starts without crashing if not installed yet.
"""

MODEL_NAME = "all-MiniLM-L6-v2"
_model_cache = None


def get_embedding_model():
    global _model_cache
    if _model_cache is None:
        from sentence_transformers import SentenceTransformer
        _model_cache = SentenceTransformer(MODEL_NAME)
    return _model_cache


def embed_texts(texts):
    """Return L2-normalised embeddings for a list of texts."""
    import numpy as np
    import faiss
    model = get_embedding_model()
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
    embeddings = embeddings.astype("float32")
    faiss.normalize_L2(embeddings)
    return embeddings


def cosine_similarity(vec_a, vec_b):
    """Cosine similarity between two normalised vectors."""
    import numpy as np
    return float(np.dot(vec_a, vec_b))


def match_skills(candidate_skills, job_skills, threshold_match=0.82, threshold_partial=0.65):
    """
    For each job skill, find best matching candidate skill via semantic similarity.
    Returns categorised skills and a normalised score.
    """
    if not job_skills:
        return {"matched": [], "partial": [], "gaps": [], "score": 0.0}
    if not candidate_skills:
        return {"matched": [], "partial": [], "gaps": [{"job_skill": s, "score": 0.0} for s in job_skills], "score": 0.0}

    import faiss  # heavy imports only once there is real work to do
    import numpy as np

    job_embs  = embed_texts(job_skills)
    cand_embs = embed_texts(candidate_skills)

    index = faiss.IndexFlatIP(cand_embs.shape[1])
    index.add(cand_embs)

    matched, partial, gaps = [], [], []
    similarity_scores = []

    for i, job_skill in enumerate(job_skills):
        query = job_embs[i:i+1]
        distances, indices = index.search(query, k=min(3, len(candidate_skills)))
        best_score = float(distances[0][0])
        best_match = candidate_skills[int(indices[0][0])]
        similarity_scores.append(best_score)

        if best_score >= threshold_match:
            matched.append({"job_skill": job_skill, "candidate_skill": best_match, "score": best_score})
        elif best_score >= threshold_partial:
            partial.append({"job_skill": job_skill, "candidate_skill": best_match, "score": best_score})
        else:
            gaps.append({"job_skill": job_skill, "score": best_score})

    raw_score = float(np.mean(similarity_scores)) if similarity_scores else 0.0
    normalised = min(1.0, (raw_score - 0.3) / 0.7) if raw_score > 0.3 else 0.0

    return {
        "matched":   matched,
        "partial":   partial,
        "gaps":      gaps,
        "score":     round(normalised, 3),
        "raw_score": round(raw_score,  3),
    }


def compute_semantic_similarity(text_a, text_b):
    """Overall cosine similarity between two texts."""
    embs = embed_texts([text_a[:2000], text_b[:2000]])
    return round(cosine_similarity(embs[0], embs[1]), 3)


def compute_dimension_scores(resume_data, jd_data, skill_match):
    """Compute sub-scores: skills, experience, semantic alignment, cloud/infra."""
    n_job  = len(jd_data.get("required_skills", [])) or 1
    n_match = len(skill_match.get("matched", []))
    n_part  = len(skill_match.get("partial",  []))
    skill_score = min(1.0, (n_match + 0.5 * n_part) / n_job)

    exp_score = min(1.0, len(resume_data.get("experience", [])) * 0.25 + 0.1)

    semantic_score = compute_semantic_similarity(
        resume_data.get("raw_text", ""),
        jd_data.get("raw_text", ""),
    )

    cloud_kw = ["aws", "gcp", "azure", "ec2", "s3", "lambda", "bigquery",
                "databricks", "kubernetes", "k8s", "terraform"]
    jd_cloud   = [k for k in cloud_kw if k in jd_data.get("raw_text", "").lower()]
    cand_cloud = [k for k in jd_cloud  if k in resume_data.get("raw_text", "").lower()]
    cloud_score = (len(cand_cloud) / len(jd_cloud)) if jd_cloud else 0.85

    overall = round(
        0.40 * skill_score +
        0.25 * semantic_score +
        0.20 * exp_score +
        0.15 * cloud_score,
        3,
    )
    return {
        "overall":    overall,
        "skills":     round(skill_score,    3),
        "experience": round(exp_score,      3),
        "semantic":   round(semantic_score, 3),
        "cloud_infra":round(cloud_score,    3),
    }
