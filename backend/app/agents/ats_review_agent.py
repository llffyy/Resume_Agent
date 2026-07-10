from __future__ import annotations


class ATSReviewAgent:
    def run(self, jd: dict, markdown_resume: str) -> dict:
        return self._review_one(jd, markdown_resume, [])

    def run_versions(self, jd: dict, resume_versions: list[dict]) -> list[dict]:
        reviewed = []
        for version in resume_versions:
            version["ats_review"] = self._review_one(jd, version.get("resume_markdown", ""), version.get("projects", []))
            reviewed.append(version)
        return reviewed

    def _review_one(self, jd: dict, markdown_resume: str, projects: list[dict]) -> dict:
        keywords = list(dict.fromkeys(jd.get("keywords", []) + jd.get("tech_stack", [])))
        covered = [kw for kw in keywords if kw and kw.lower() in markdown_resume.lower()]
        missing = [kw for kw in keywords if kw and kw not in covered]
        new_count = sum(1 for project in projects if project.get("is_new"))
        project_score = min(100, 50 + len(projects) * 4 + new_count * 6)
        coverage_score = int(len(covered) / max(len(keywords), 1) * 100) if keywords else 80
        score = min(95, int(coverage_score * 0.5 + project_score * 0.5))
        risks = []
        if len(projects) != 8:
            risks.append("项目数量不是 8 个")
        if new_count != 3:
            risks.append("新增项目数量不是 3 个")
        if "精通" in markdown_resume:
            risks.append("出现“精通”表述，建议改为熟悉/了解")
        return {
            "ats_score": score,
            "score": score,
            "keyword_coverage": {
                "covered": covered,
                "missing": missing,
                "coverage_rate": coverage_score,
            },
            "project_match_score": project_score,
            "format_issues": [],
            "risks": risks,
            "keyword_stuffing_risk": "low",
            "exaggeration_risk": "medium" if any("生产" in project.get("background", "") for project in projects) else "low",
            "suggestions": [
                "保持每个项目的技术栈、职责、功能、亮点、成果和复现步骤完整。",
                "优先在项目职责和技术亮点中自然覆盖 JD 关键词。",
                "避免使用无法证明的商业化上线、营收或大规模用户表述。",
            ],
        }
