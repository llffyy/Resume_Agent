from __future__ import annotations

from app.services.markdown_service import render_resume_markdown


class ResumeRewriteAgent:
    def run(self, jd: dict, resume: dict, matching: dict, projects: list[dict], target_style: str) -> dict:
        version = {
            "version_name": "Version A：AI 应用工程师通用版",
            "positioning": target_style or "AI 应用工程师",
            "project_strategy": "单版本兼容输出",
            "projects": projects,
        }
        versions = self.run_versions(jd, resume, matching, [version])
        first = versions["resume_versions"][0]
        return {
            "resume": self._resume_payload(jd, resume, first["projects"], first["target_position"]),
            "markdown": first["resume_markdown"],
            "change_log": first["change_log"],
        }

    def run_versions(self, jd: dict, resume: dict, matching: dict, project_versions: list[dict]) -> dict:
        resume_versions = []
        for project_version in project_versions:
            projects = project_version["projects"]
            target = self._target_position(project_version)
            resume_payload = self._resume_payload(jd, resume, projects, target)
            markdown = render_resume_markdown(resume_payload, projects)
            new_count = sum(1 for project in projects if project.get("is_new"))
            resume_versions.append({
                "version_name": project_version["version_name"],
                "positioning": project_version.get("positioning", ""),
                "target_position": target,
                "project_strategy": project_version.get("project_strategy", ""),
                "projects": projects,
                "resume_markdown": markdown,
                "change_log": self._change_log(resume, matching, project_version, new_count),
                "project_count": len(projects),
                "new_project_count": new_count,
            })
        return {"resume_versions": resume_versions}

    def _resume_payload(self, jd: dict, resume: dict, projects: list[dict], target: str) -> dict:
        focus = self._focus_from_projects(projects)
        return {
            **resume,
            "personal_info": resume.get("personal_info", {}),
            "education": resume.get("education", []),
            "target": target,
            "summary": (
                f"面向{target}，具备 Python 后端、AI 应用开发、大模型/RAG、Agent 工作流和 Docker 部署基础。"
                "保留测绘/GIS 与遥感深度学习科研背景，并通过可复现个人项目补强 JD 所需工程能力。"
            ),
            "skills": [
                "Python/后端：Python、FastAPI、RESTful API、Pydantic、SQLite/PostgreSQL、接口测试。",
                "大模型应用：RAG、LangChain/LlamaIndex、Embedding、Prompt Engineering、OpenAI API/本地模型调用。",
                "Agent/工作流：Dify、Agent 任务拆分、工具调用、工作流编排、结构化输出校验。",
                "部署工程：Docker、Ollama、本地大模型部署、Redis 缓存、README 复现文档。",
                f"版本重点：{focus}。",
            ],
            "projects": projects,
        }

    def _target_position(self, project_version: dict) -> str:
        name = project_version.get("version_name", "")
        if "RAG" in name:
            return "大模型应用 / RAG 工程师"
        if "Agent" in name:
            return "AI Agent / 工作流自动化工程师"
        if "后端" in name:
            return "AI 后端工程师"
        if "视觉" in name:
            return "AI 视觉 / 遥感智能解译工程师"
        return "AI 应用工程师"

    def _focus_from_projects(self, projects: list[dict]) -> str:
        keywords = []
        for project in projects:
            keywords.extend(project.get("jd_match_keywords", []))
        return "、".join(list(dict.fromkeys(keywords))[:10])

    def _change_log(self, resume: dict, matching: dict, project_version: dict, new_count: int) -> list[str]:
        return [
            "个人信息和教育经历保持不变。",
            f"本版本定位：{project_version.get('positioning', '')}",
            f"项目策略：{project_version.get('project_strategy', '')}",
            f"项目总数 {len(project_version.get('projects', []))} 个，其中新增 JD 匹配项目 {new_count} 个。",
            "新增项目均标记为【新增】，并包含 JD 关键词、可复现步骤和 GitHub 搜索关键词。",
            "未虚构公司实习、真实商业上线经历、百万用户或营收成果。",
            f"匹配度补强方向：{', '.join(matching.get('missing_items', [])[:8]) if matching.get('missing_items') else '当前版本已围绕 JD 重点补强'}。",
        ]
