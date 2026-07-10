from __future__ import annotations

from pathlib import Path
from typing import Any


def save_markdown(content: str, path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return str(path)


def _clean(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _join_items(value: Any, sep: str = "；") -> str:
    if isinstance(value, list):
        return sep.join(_clean(item) for item in value if _clean(item))
    return _clean(value)


def _add_section(lines: list[str], title: str, content: Any) -> None:
    text = _join_items(content)
    if text:
        lines.extend([f"## {title}", text, ""])


def _add_project_line(lines: list[str], label: str, value: Any, sep: str = "；") -> None:
    text = _join_items(value, sep=sep)
    if text:
        lines.append(f"- {label}：{text}")


def render_resume_markdown(resume: dict, projects: list[dict]) -> str:
    """Render ATS-friendly resume Markdown.

    简历正文只保留投递所需内容。复现步骤、GitHub 搜索词和 JD 匹配理由属于内部辅助信息，
    不写入最终简历，避免 Word 输出看起来不像正式简历。
    """
    personal = resume.get("personal_info", {})
    lines: list[str] = []

    lines.append(f"# {_clean(personal.get('name')) or '姓名'}")

    contacts = [_clean(personal.get("phone")), _clean(personal.get("email"))]
    contact_line = " | ".join(item for item in contacts if item)
    if contact_line:
        lines.append(contact_line)

    education_line = " / ".join(
        item
        for item in [
            _clean(personal.get("school")),
            _clean(personal.get("degree")),
            _clean(personal.get("major")),
            _clean(personal.get("graduation_time")),
        ]
        if item
    )
    if education_line:
        lines.append(education_line)
    lines.append("")

    _add_section(lines, "求职意向", resume.get("target"))
    _add_section(lines, "个人总结", resume.get("summary"))

    skills = resume.get("skills") or []
    if skills:
        lines.append("## 技能栈")
        for skill in skills:
            text = _clean(skill)
            if text:
                lines.append(f"- {text}")
        lines.append("")

    lines.append("## 项目经历")
    for project in projects:
        name = _clean(project.get("project_name") or project.get("name")) or "项目"
        marker = "【新增】" if project.get("is_new") else ""
        lines.append(f"### {marker}{name}")

        project_time = project.get("project_time") or project.get("time")
        project_type = project.get("project_type")
        meta = " | ".join(item for item in [_clean(project_time), _clean(project_type)] if item)
        if meta:
            lines.append(f"- 项目信息：{meta}")

        _add_project_line(lines, "项目背景", project.get("background"))
        _add_project_line(lines, "技术栈", project.get("tech_stack"), sep="、")
        responsibilities = project.get("my_responsibilities") or project.get("my_role")
        _add_project_line(lines, "我的职责", responsibilities)
        _add_project_line(lines, "核心功能", project.get("core_features"))
        _add_project_line(lines, "技术亮点", project.get("technical_highlights"))
        results = project.get("quantified_results") or project.get("measurable_results")
        _add_project_line(lines, "可量化成果", results)
        lines.append("")

    internships = resume.get("internships") or []
    if internships:
        lines.append("## 实习经历")
        for item in internships:
            text = _clean(item)
            if text:
                lines.append(f"- {text}")
        lines.append("")

    research = resume.get("research") or []
    if research:
        lines.append("## 科研经历")
        for item in research:
            text = _clean(item)
            if text:
                lines.append(f"- {text}")
        lines.append("")

    honors = (resume.get("certificates") or []) + (resume.get("awards") or [])
    if honors:
        lines.append("## 证书奖项")
        for item in honors:
            text = _clean(item)
            if text:
                lines.append(f"- {text}")
        lines.append("")

    return "\n".join(lines).strip() + "\n"
