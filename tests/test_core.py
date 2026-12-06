"""Unit tests for extraction, scoring and explanation logic.

Embedding calls are replaced with fakes, so the tests need no model downloads and run in seconds.
"""

import pytest

from core import matcher
from core.explainer import _rule_based_explanation, generate_explanation
from core.extractor import (
    _calc_duration,
    _fallback_experience,
    extract_education,
    extract_experience_sections,
    extract_skills,
    extract_text_from_string,
)


# --------------------------------------------------------------------------- #
# Skills
# --------------------------------------------------------------------------- #
def test_extract_skills_basic_and_multiword():
    skills = extract_skills("Built NLP pipelines in Python with PyTorch, deployed on AWS using Docker.")
    assert {"python", "pytorch", "nlp", "aws", "docker"} <= set(skills)


@pytest.mark.parametrize("text", ["Expert in C++ and Rust.", "C++", "Languages: C#, Go"])
def test_extract_skills_symbol_skills(text):
    """Regression: \\b-based matching could never find 'c++' or 'c#'."""
    skills = extract_skills(text)
    assert ("c++" in skills) or ("c#" in skills)


def test_extract_skills_whole_words_only():
    skills = extract_skills("Javascript developer; worked on spark-plug inventory at a garage")
    assert "java" not in skills          # not inside "javascript"
    assert "javascript" in skills


def test_extract_skills_deduplicates():
    assert extract_skills("python python PYTHON").count("python") == 1


# --------------------------------------------------------------------------- #
# Experience
# --------------------------------------------------------------------------- #
def test_calc_duration_months_and_years():
    assert _calc_duration("Jan 2020", "Mar 2022") == "2yr 2mo"
    assert _calc_duration("2019", "2020") == "1yr"
    assert _calc_duration("Jan 2021", "Jan 2021") == "<1mo"
    assert _calc_duration("garbage", "nonsense") == "–"


def test_extract_experience_sections():
    text = "Senior Data Scientist, Acme\nJan 2020 - Mar 2022\nBuilt models.\nML Engineer\n2018 - 2019\n"
    exp = extract_experience_sections(text)
    assert [e["title"] for e in exp] == ["Senior Data Scientist, Acme", "ML Engineer"]
    assert exp[0]["duration"] == "2yr 2mo"


def test_fallback_experience():
    assert _fallback_experience("I have 5+ years of experience in ML")[0]["duration"] == "5yr+"
    assert _fallback_experience("no dates here") == []


# --------------------------------------------------------------------------- #
# Education
# --------------------------------------------------------------------------- #
def test_extract_education_finds_degrees():
    text = "M.Sc. Artificial Intelligence, 2025\nFAU Erlangen\nBachelor of Science in Computer Science 2024\nFCCU"
    edu = extract_education(text)
    assert len(edu) == 2
    assert edu[0]["year"] == "2025" and edu[0]["institution"] == "FAU Erlangen"
    assert edu[1]["year"] == "2024"


@pytest.mark.parametrize(
    "line",
    [
        "You will be responsible for data pipelines",   # 'be ' used to match
        "Mastered Python and SQL",                       # 'master' used to match
        "Proficient in MS Excel and Power BI",          # 'MS' must not match
        "Worked on a big data platform",
    ],
)
def test_extract_education_no_false_positives(line):
    """Regression: substring matching produced fake degrees from ordinary sentences."""
    assert extract_education(line) == []


@pytest.mark.parametrize("line", ["PhD in Physics", "MBA, 2019", "B.Tech Electrical", "BE Mechanical", "Associate of Science"])
def test_extract_education_degree_variants(line):
    assert len(extract_education(line)) == 1


def test_extract_text_from_string_normalises():
    assert extract_text_from_string("  hello\n\n  wörld\t ") == "hello w rld"


# --------------------------------------------------------------------------- #
# Matching and scoring (embeddings faked)
# --------------------------------------------------------------------------- #
def test_match_skills_empty_inputs_need_no_models():
    assert matcher.match_skills(["python"], [])["score"] == 0.0
    res = matcher.match_skills([], ["python", "aws"])
    assert [g["job_skill"] for g in res["gaps"]] == ["python", "aws"]


def test_compute_dimension_scores(monkeypatch):
    monkeypatch.setattr(matcher, "compute_semantic_similarity", lambda a, b: 0.8)
    resume = {"raw_text": "python aws docker", "experience": [{}, {}]}
    jd = {"raw_text": "needs python, aws and gcp", "required_skills": ["python", "aws", "gcp", "docker"]}
    skill_match = {"matched": [{}, {}], "partial": [{}], "gaps": [{}]}
    s = matcher.compute_dimension_scores(resume, jd, skill_match)
    assert s["skills"] == pytest.approx((2 + 0.5) / 4, abs=1e-3)
    assert s["experience"] == pytest.approx(0.6)
    assert s["cloud_infra"] == pytest.approx(0.5)          # has aws, lacks gcp
    expected = 0.40 * 0.625 + 0.25 * 0.8 + 0.20 * 0.6 + 0.15 * 0.5
    assert s["overall"] == pytest.approx(expected, abs=1e-3)


def test_cloud_score_neutral_when_jd_has_no_cloud(monkeypatch):
    monkeypatch.setattr(matcher, "compute_semantic_similarity", lambda a, b: 0.5)
    s = matcher.compute_dimension_scores({"raw_text": ""}, {"raw_text": "python only"}, {})
    assert s["cloud_infra"] == pytest.approx(0.85)


# --------------------------------------------------------------------------- #
# Explanations
# --------------------------------------------------------------------------- #
def _scores(overall):
    return {"overall": overall, "skills": 0.8, "cloud_infra": 0.3, "experience": 0.7, "semantic": 0.7}


@pytest.mark.parametrize(("overall", "verdict"), [(0.85, "Strong match"), (0.65, "Moderate match"), (0.4, "Weak match")])
def test_rule_based_verdicts(overall, verdict):
    match = {"matched": [{"job_skill": "python"}], "gaps": [{"job_skill": "aws"}], "partial": []}
    out = _rule_based_explanation({"experience": [{}]}, {}, _scores(overall), match)
    assert out["verdict"] == verdict and out["source"] == "rule-based"
    assert any("aws" in g for g in out["gaps"])
    assert any("weak" in g.lower() for g in out["gaps"])    # cloud score 30%


def test_generate_explanation_without_key_is_rule_based():
    out = generate_explanation({}, {}, _scores(0.7), {"matched": [], "gaps": [], "partial": []}, openai_api_key="")
    assert out["source"] == "rule-based"
