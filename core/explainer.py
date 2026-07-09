"""
core/explainer.py
Generates natural-language explanations for match results.
Uses OpenAI if API key is set, otherwise falls back to rule-based templates.
"""

import os
import json


def _rule_based_explanation(resume_data: dict, jd_data: dict, scores: dict, skill_match: dict) -> dict:
    """Generate explanation without an LLM — deterministic, always available."""
    overall_pct = round(scores["overall"] * 100)
    skill_pct = round(scores["skills"] * 100)
    cloud_pct = round(scores["cloud_infra"] * 100)
    exp_pct = round(scores["experience"] * 100)

    matched = [m["job_skill"] for m in skill_match.get("matched", [])]
    gaps = [g["job_skill"] for g in skill_match.get("gaps", [])]
    partial = [p["job_skill"] for p in skill_match.get("partial", [])]

    # Verdict
    if overall_pct >= 80:
        verdict = "Strong match"
        verdict_detail = "Candidate profile closely aligns with the job requirements."
        recommendation = "Recommend for technical screen."
    elif overall_pct >= 60:
        verdict = "Moderate match"
        verdict_detail = "Candidate meets many core requirements with some skill gaps."
        recommendation = "Consider for screen with awareness of gaps."
    else:
        verdict = "Weak match"
        verdict_detail = "Significant gaps exist between candidate profile and job requirements."
        recommendation = "Not recommended for this role without upskilling."

    # Strengths
    strengths = []
    if matched:
        top = matched[:4]
        strengths.append(f"Direct skill matches on {', '.join(top)}{'...' if len(matched) > 4 else ''}.")
    if skill_pct >= 75:
        strengths.append(f"Core technical skills coverage at {skill_pct}%.")
    if exp_pct >= 60:
        strengths.append(f"Demonstrated work experience with {len(resume_data.get('experience', []))} role(s) on record.")
    if scores["semantic"] >= 0.6:
        strengths.append("Resume narrative aligns semantically with the job description.")

    # Gaps
    gap_notes = []
    if gaps:
        gap_notes.append(f"Missing required skills: {', '.join(gaps[:4])}{'...' if len(gaps) > 4 else ''}.")
    if cloud_pct < 50:
        gap_notes.append(f"Cloud/infrastructure experience is weak ({cloud_pct}% match).")
    if partial:
        gap_notes.append(f"Partial overlap on {', '.join([p for p in partial[:3]])} — may need verification.")

    # Summary sentence (like the mockup)
    summary_parts = []
    if matched:
        summary_parts.append(f"Candidate matches {skill_pct}% of core skills")
    if gaps:
        summary_parts.append(f"lacks {gaps[0]}" + (f" and {gaps[1]}" if len(gaps) > 1 else ""))
    summary = (". ".join(summary_parts) + ".").capitalize() if summary_parts else f"Overall match: {overall_pct}%."

    return {
        "verdict": verdict,
        "verdict_detail": verdict_detail,
        "summary": summary,
        "strengths": strengths,
        "gaps": gap_notes,
        "recommendation": recommendation,
        "source": "rule-based",
    }


def _openai_explanation(resume_data: dict, jd_data: dict, scores: dict, skill_match: dict, api_key: str) -> dict:
    """Generate explanation using OpenAI GPT."""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        matched_skills = [m["job_skill"] for m in skill_match.get("matched", [])]
        gap_skills = [g["job_skill"] for g in skill_match.get("gaps", [])]
        partial_skills = [p["job_skill"] for p in skill_match.get("partial", [])]

        prompt = f"""You are an expert technical recruiter. Analyse this resume-job match and return JSON only.

SCORES:
- Overall match: {round(scores['overall']*100)}%
- Skills match: {round(scores['skills']*100)}%
- Experience score: {round(scores['experience']*100)}%
- Cloud/infrastructure: {round(scores['cloud_infra']*100)}%
- Semantic alignment: {round(scores['semantic']*100)}%

MATCHED SKILLS: {', '.join(matched_skills[:10]) or 'none'}
PARTIAL MATCHES: {', '.join(partial_skills[:5]) or 'none'}
SKILL GAPS: {', '.join(gap_skills[:10]) or 'none'}

CANDIDATE EXPERIENCE:
{json.dumps(resume_data.get('experience', [])[:3], indent=2)}

Return ONLY valid JSON with this exact structure:
{{
  "verdict": "Strong match|Moderate match|Weak match",
  "verdict_detail": "one sentence",
  "summary": "2-3 sentence narrative like: Candidate matches 80% of core skills — strong NLP and RAG alignment. Primary gap is cloud infrastructure.",
  "strengths": ["strength 1", "strength 2", "strength 3"],
  "gaps": ["gap 1", "gap 2"],
  "recommendation": "one clear action sentence",
  "source": "openai"
}}"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=600,
        )
        raw = response.choices[0].message.content.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except Exception as e:
        result = _rule_based_explanation(resume_data, jd_data, scores, skill_match)
        result["source"] = "rule-based (openai error)"
        result["error"] = str(e)
        return result


def generate_explanation(
    resume_data: dict,
    jd_data: dict,
    scores: dict,
    skill_match: dict,
    openai_api_key: str = "",
) -> dict:
    """Main entry point — uses OpenAI if key provided, else rule-based."""
    if openai_api_key and openai_api_key.startswith("sk-"):
        return _openai_explanation(resume_data, jd_data, scores, skill_match, openai_api_key)
    return _rule_based_explanation(resume_data, jd_data, scores, skill_match)
