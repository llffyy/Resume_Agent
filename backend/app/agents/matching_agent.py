from __future__ import annotations

from app.core.llm import call_llm_json, dumps_for_prompt


class MatchingAgent:
    def run(self, jd: dict, resume: dict) -> dict:
        prompt = f"""你是 Matching Agent。请对比 JD JSON 和 Resume JSON，输出严格 JSON。
字段：score(0-100), matched_items, missing_items, risk_items, strengthen_suggestions。
注意：不要建议伪造公司经历或夸大商业成果。

JD:
{dumps_for_prompt(jd)}

Resume:
{dumps_for_prompt(resume)}
"""
        data = call_llm_json(prompt)
        if data:
            return data
        return self._fallback(jd, resume)

    def _fallback(self, jd: dict, resume: dict) -> dict:
        jd_keywords = set(jd.get("keywords", []) + jd.get("tech_stack", []))
        resume_text = " ".join(resume.get("skills", [])) + " " + resume.get("raw_text", "")
        matched = [kw for kw in jd_keywords if kw and kw.lower() in resume_text.lower()]
        missing = [kw for kw in jd_keywords if kw and kw not in matched]
        score = int((len(matched) / max(len(jd_keywords), 1)) * 70 + min(len(resume.get("projects", [])), 5) * 6)
        return {
            "score": min(score, 100),
            "matched_items": matched,
            "missing_items": missing,
            "risk_items": ["项目数量或 JD 关键词覆盖可能不足"] if len(resume.get("projects", [])) < 5 else [],
            "strengthen_suggestions": [f"补充与 {item} 相关的可复现项目或技能描述" for item in missing[:8]],
        }

