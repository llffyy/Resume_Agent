from __future__ import annotations


class HRReviewAgent:
    def run(self, jd: dict, matching: dict, markdown_resume: str) -> dict:
        return self._review_one({"version_name": "默认版本", "projects": []}, matching)

    def run_versions(self, jd: dict, matching: dict, resume_versions: list[dict]) -> list[dict]:
        reviewed = []
        for version in resume_versions:
            version["hr_review"] = self._review_one(version, matching)
            reviewed.append(version)
        return reviewed

    def _review_one(self, version: dict, matching: dict) -> dict:
        name = version.get("version_name", "")
        projects = version.get("projects", [])
        new_count = sum(1 for project in projects if project.get("is_new"))
        if "RAG" in name:
            job_types = ["大模型应用工程师", "RAG 工程师", "知识库问答工程师"]
        elif "Agent" in name:
            job_types = ["AI Agent 工程师", "Dify 工作流工程师", "自动化工作流工程师"]
        elif "后端" in name:
            job_types = ["AI 后端工程师", "Python 后端工程师", "大模型平台工程师"]
        elif "视觉" in name:
            job_types = ["计算机视觉工程师", "遥感智能解译工程师", "AI 算法应用工程师"]
        else:
            job_types = ["AI 应用工程师", "大模型应用开发", "Python AI 工程师"]
        risks = matching.get("risk_items", [])[:]
        if len(projects) != 8:
            risks.append("项目数不符合 8 个版本规则")
        if new_count != 3:
            risks.append("新增项目数不符合 3 个版本规则")
        return {
            "first_impression": "项目结构完整，既保留真实科研基础，也补充了与 JD 强相关的可复现 AI 应用项目。",
            "invite_recommendation": "建议约面" if not risks else "建议修改后约面",
            "strengths": [
                "个人信息和教育背景稳定可信",
                "项目数量和结构符合 ATS 阅读习惯",
                "新增项目以个人/开源复现/Demo 口径描述，风险较低",
            ],
            "risks": risks,
            "suitable_job_types": job_types,
            "suggestions": [
                "面试前准备每个新增项目的 GitHub 参考、复现步骤和接口截图。",
                "重点讲清原科研项目与 AI 应用工程岗位之间的迁移关系。",
            ],
        }
