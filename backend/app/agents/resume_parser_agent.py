from __future__ import annotations

import re
from pathlib import Path

import fitz
from docx import Document

from app.core.llm import call_llm_json
from app.schemas.resume import ResumeStructured
from app.utils.text_utils import dedupe_keep_order, normalize_lines


SECTION_TITLES = {
    "教育背景", "求职意向", "个人总结", "个人优势", "专业技能", "技能栈", "项目经历",
    "实习经历", "科研经历", "证书奖项", "校园经历", "自我评价", "工作经历",
}

KNOWN_PROJECT_TITLES = [
    "基于TTPA-Unet 的群发滑坡自动解译及滑源区识别研究",
    "基于 TTPA-Unet 的群发滑坡自动解译及滑源区识别研究",
    "Docker 私有化大模型部署",
    "Dify 智能工作流开发",
    "Agent 智能体与工作流搭建",
]

TECH_WORDS = [
    "Python", "FastAPI", "Django", "Flask", "OpenCV", "PyTorch", "TensorFlow",
    "RAG", "LangChain", "LlamaIndex", "Vue", "React", "PostgreSQL", "MySQL",
    "Redis", "Docker", "Linux", "SQL", "Pandas", "NumPy", "YOLO", "Ollama",
    "Dify", "Agent", "Qwen", "OpenAI", "大模型", "LLM", "目标检测", "语义分割",
    "遥感", "机器学习", "深度学习", "NLP", "向量数据库", "OCR",
]


class ResumeParserAgent:
    """Parse resume files without splitting one real project into fragments."""

    def run(self, resume_path: str) -> dict:
        text = self._read_text(resume_path)
        prompt = self._build_prompt(text)
        data = call_llm_json(prompt)
        if data:
            data["raw_text"] = text
            data["personal_info"] = {**data.get("personal_info", {}), "immutable": True}
            original_projects = self._normalize_and_merge_projects(data.get("projects", []), text)
            data["projects"] = original_projects
            data["original_projects"] = original_projects
            data["project_count"] = len(original_projects)
            data["project_quality_score"] = self._quality_score(original_projects)
            data["whether_need_generate_projects"] = True
            return ResumeStructured(**data).model_dump()
        return self._fallback(text)

    def _read_text(self, resume_path: str) -> str:
        path = Path(resume_path)
        suffix = path.suffix.lower()
        if suffix == ".docx":
            doc = Document(path)
            return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        if suffix == ".pdf":
            with fitz.open(path) as pdf:
                return "\n".join(page.get_text() for page in pdf)
        return path.read_text(encoding="utf-8", errors="ignore")

    def _build_prompt(self, text: str) -> str:
        return f"""你是 Resume Parser Agent。请把简历解析为严格 JSON。
规则：
1. personal_info 必须 immutable=true。
2. 项目必须以明确项目标题为边界，不允许按换行随意拆项目。
3. 同一项目下的职责、亮点、成果、时间都归入同一个项目。
4. “基于 TTPA-Unet 的群发滑坡自动解译及滑源区识别研究”只能算 1 个项目。
5. “Docker 私有化大模型部署 & Dify 智能工作流开发”只能算 1 个项目。
6. “Agent 智能体与工作流搭建”如果和 Dify 高度相关，应合并到 Dify 项目。

输出字段：
personal_info, education, target, summary, skills, projects, internships, research, certificates, awards。

简历文本：
{text}
"""

    def _fallback(self, text: str) -> dict:
        lines = normalize_lines(text)
        email = re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text)
        phone = re.search(r"(?:\+?86[- ]?)?1[3-9]\d{9}", text)
        projects = self._extract_projects(text)
        quality = self._quality_score(projects)
        return ResumeStructured(
            personal_info={
                "name": self._guess_name(lines, phone.group(0) if phone else "", email.group(0) if email else ""),
                "phone": phone.group(0) if phone else "",
                "email": email.group(0) if email else "",
                "school": self._find_line(text, ["大学", "学院"]),
                "degree": self._find_line(text, ["本科", "硕士", "博士", "专科"]),
                "major": self._find_line(text, ["专业", "测绘工程", "地理信息系统"]),
                "graduation_time": self._guess_graduation_time(text),
                "immutable": True,
            },
            target=self._extract_single_section(lines, "求职意向"),
            summary=self._extract_single_section(lines, "个人总结"),
            skills=self._extract_skills(lines),
            projects=projects,
            original_projects=projects,
            project_count=len(projects),
            project_quality_score=quality,
            whether_need_generate_projects=True,
            raw_text=text,
        ).model_dump()

    def _extract_projects(self, text: str) -> list[dict]:
        project_text = self._project_section_text(text)
        if not project_text:
            project_text = text
        spans = self._find_project_spans(project_text)
        projects = []
        for title, body in spans:
            projects.append(self._project_from_text(title, body))
        return self._normalize_and_merge_projects(projects, text)

    def _project_section_text(self, text: str) -> str:
        match = re.search(r"(?:^|\n)\s*#{0,3}\s*项目经历\s*\n(?P<body>.*)", text, flags=re.S)
        if not match:
            return ""
        body = match.group("body")
        stop = re.search(r"\n\s*#{1,3}\s*(?:实习经历|科研经历|教育背景|证书奖项|专业技能|技能栈|个人总结)\s*\n", body)
        return body[: stop.start()] if stop else body

    def _find_project_spans(self, text: str) -> list[tuple[str, str]]:
        candidates: list[tuple[int, str]] = []
        for match in re.finditer(r"^\s*#{3,}\s*(.+?)\s*$", text, flags=re.M):
            title = match.group(1).strip()
            if self._is_valid_project_title(title):
                candidates.append((match.start(), title))

        for title in KNOWN_PROJECT_TITLES:
            match = re.search(re.escape(title), text, flags=re.I)
            if match:
                canonical = self._canonical_title(title)
                candidates.append((match.start(), canonical))

        # Lines with an explicit date range and a project-like title can be boundaries.
        date_title_pattern = r"^\s*(.+?(?:项目|研究|系统|平台|工具|开发|工作流).{0,40}?)(?:\s*[（(]?.*?[）)]?)?\s*(?:20\d{2}[./-]\d{1,2}\s*[—~-]\s*20\d{2}[./-]\d{1,2})"
        for match in re.finditer(date_title_pattern, text, flags=re.M):
            title = match.group(1).strip(" -|：:")
            if self._is_valid_project_title(title):
                candidates.append((match.start(), self._canonical_title(title)))

        candidates = self._dedupe_candidates(candidates)
        if not candidates:
            return []

        spans: list[tuple[str, str]] = []
        for index, (start, title) in enumerate(candidates):
            end = candidates[index + 1][0] if index + 1 < len(candidates) else len(text)
            body = text[start:end].strip()
            spans.append((title, body))
        return self._merge_related_spans(spans)

    def _dedupe_candidates(self, candidates: list[tuple[int, str]]) -> list[tuple[int, str]]:
        candidates = sorted(candidates, key=lambda item: item[0])
        result: list[tuple[int, str]] = []
        seen_titles: set[str] = set()
        for start, title in candidates:
            normalized = self._canonical_title(title)
            if normalized in seen_titles:
                continue
            if result and abs(start - result[-1][0]) < 20:
                continue
            seen_titles.add(normalized)
            result.append((start, normalized))
        return result

    def _merge_related_spans(self, spans: list[tuple[str, str]]) -> list[tuple[str, str]]:
        merged: list[tuple[str, str]] = []
        for title, body in spans:
            canonical = self._canonical_title(title)
            if canonical == "Dify + 本地大模型智能工作流项目" and merged:
                last_title, last_body = merged[-1]
                if "Docker + Ollama" in last_title or "Dify" in last_body or "Ollama" in last_body:
                    merged[-1] = ("Docker + Ollama 私有化大模型部署与 Dify 智能工作流项目", last_body + "\n" + body)
                    continue
            if "Agent 智能体" in title and merged:
                last_title, last_body = merged[-1]
                if "Dify" in last_title or "Ollama" in last_title or "Dify" in last_body:
                    merged[-1] = ("Docker + Ollama 私有化大模型部署与 Dify 智能工作流项目", last_body + "\n" + body)
                    continue
            merged.append((canonical, body))
        return merged

    def _canonical_title(self, title: str) -> str:
        compact = re.sub(r"\s+", "", title).lower()
        if "ttpa-unet" in compact or "ttpa" in compact and "滑坡" in title:
            return "TTPA-Unet 遥感滑坡智能解译项目"
        if "docker" in compact and ("ollama" in compact or "大模型" in title):
            return "Docker + Ollama 私有化大模型部署项目"
        if "dify" in compact or "agent智能体" in compact or "工作流" in title:
            return "Dify + 本地大模型智能工作流项目"
        return title[:80]

    def _is_valid_project_title(self, title: str) -> bool:
        clean = title.strip("# -•\t ")
        if not clean or clean in SECTION_TITLES or clean == "项目经历":
            return False
        if len(clean) < 4 or len(clean) > 90:
            return False
        markers = ["项目", "研究", "系统", "平台", "工具", "开发", "工作流", "部署", "解译", "识别"]
        return any(marker in clean for marker in markers)

    def _project_from_text(self, title: str, body: str) -> dict:
        tech_stack = [word for word in TECH_WORDS if word.lower() in f"{title}\n{body}".lower()]
        date = self._extract_date(body)
        return {
            "name": title,
            "project_time": date,
            "project_type": self._guess_project_type(title, body),
            "background": self._compact_summary(body, 180) or title,
            "tech_stack": tech_stack,
            "my_role": "负责项目需求拆解、数据处理、核心功能实现、实验验证和文档整理。",
            "core_features": self._bullets(body)[:5],
            "technical_highlights": self._highlight_lines(body)[:4],
            "measurable_results": self._result_lines(body)[:4] or ["完成可运行实验或 Demo，并整理项目文档。"],
            "reproduction_steps": ["准备数据与依赖环境", "运行核心训练/服务脚本", "使用样例数据验证主要功能"],
            "reproducible_method": "基于公开数据或样例数据、本地 Python 环境和 README 步骤进行复现。",
            "github_search_keywords": self._github_keywords(title, tech_stack),
            "source": "original",
        }

    def _normalize_and_merge_projects(self, projects: list[dict], raw_text: str) -> list[dict]:
        normalized: dict[str, dict] = {}
        fallback_from_text = self._extract_projects(raw_text) if projects and False else []
        for item in projects + fallback_from_text:
            project = self._normalize_project(item, "original")
            title = self._canonical_title(project["name"])
            project["name"] = title
            if title in normalized:
                normalized[title]["background"] = (normalized[title].get("background", "") + "；" + project.get("background", "")).strip("；")
                normalized[title]["tech_stack"] = dedupe_keep_order(normalized[title].get("tech_stack", []) + project.get("tech_stack", []))
                normalized[title]["core_features"] = dedupe_keep_order(normalized[title].get("core_features", []) + project.get("core_features", []))[:6]
                normalized[title]["technical_highlights"] = dedupe_keep_order(normalized[title].get("technical_highlights", []) + project.get("technical_highlights", []))[:5]
            else:
                normalized[title] = project
        return [project for project in normalized.values() if self._is_effective_project(project)]

    def _is_effective_project(self, project: dict) -> bool:
        if not self._is_valid_project_title(project.get("name", "")):
            return False
        has_content = bool(project.get("background") and project.get("my_role"))
        return has_content

    def _quality_score(self, projects: list[dict]) -> int:
        if not projects:
            return 0
        scores = []
        for project in projects:
            checks = [
                bool(project.get("name")),
                bool(project.get("tech_stack")),
                bool(project.get("my_role")),
                bool(project.get("core_features")),
                bool(project.get("technical_highlights")),
                bool(project.get("measurable_results")),
                bool(project.get("reproduction_steps") or project.get("reproducible_method")),
            ]
            scores.append(int(sum(checks) / len(checks) * 100))
        return int(sum(scores) / len(scores))

    def _guess_name(self, lines: list[str], phone: str, email: str) -> str:
        for line in lines[:8]:
            clean = re.sub(r"[#|：:，, ]", "", line)
            if clean and clean not in SECTION_TITLES and phone not in line and email not in line:
                if 2 <= len(clean) <= 8 and not re.search(r"\d|@|求职|教育|简历", clean):
                    return clean
        return ""

    def _extract_skills(self, lines: list[str]) -> list[str]:
        skill_lines = self._section_lines(lines, ["技能栈", "专业技能"])
        if not skill_lines:
            skill_lines = [line for line in lines if any(word.lower() in line.lower() for word in TECH_WORDS)]
        return dedupe_keep_order([line.lstrip("-• ") for line in skill_lines if len(line) > 2])

    def _section_lines(self, lines: list[str], titles: list[str]) -> list[str]:
        start = -1
        for index, line in enumerate(lines):
            clean = line.strip("# ").strip()
            if clean in titles:
                start = index + 1
                break
        if start == -1:
            return []
        result: list[str] = []
        for line in lines[start:]:
            clean = line.strip("# ").strip()
            if clean in SECTION_TITLES:
                break
            result.append(line)
        return result

    def _extract_single_section(self, lines: list[str], title: str) -> str:
        section = self._section_lines(lines, [title])
        return section[0].lstrip("-• ") if section else ""

    def _find_line(self, text: str, keywords: list[str]) -> str:
        for line in normalize_lines(text):
            if any(keyword in line for keyword in keywords):
                return line
        return ""

    def _guess_graduation_time(self, text: str) -> str:
        match = re.search(r"20\d{2}[./年-]?\d{0,2}", text)
        return match.group(0) if match else ""

    def _extract_date(self, text: str) -> str:
        match = re.search(r"20\d{2}[./-]\d{1,2}\s*[—~-]\s*20\d{2}[./-]\d{1,2}", text)
        return match.group(0) if match else ""

    def _guess_project_type(self, title: str, body: str) -> str:
        content = title + body
        if "论文" in content or "科研" in content or "TTPA" in content or "遥感" in content:
            return "科研项目"
        if "Dify" in content or "Ollama" in content or "RAG" in content or "Agent" in content:
            return "AI 应用项目"
        return "个人项目"

    def _compact_summary(self, text: str, max_len: int) -> str:
        lines = [line.lstrip("-• ").strip() for line in normalize_lines(text)]
        summary = "；".join(line for line in lines if line and line not in SECTION_TITLES)
        return summary[:max_len]

    def _bullets(self, text: str) -> list[str]:
        return [line.lstrip("-• ").strip() for line in normalize_lines(text) if len(line.strip()) > 8]

    def _highlight_lines(self, text: str) -> list[str]:
        keywords = ["创新", "模型", "部署", "Docker", "Ollama", "Dify", "Agent", "MIoU", "精确率", "量化", "工作流"]
        return [line.lstrip("-• ").strip() for line in normalize_lines(text) if any(key in line for key in keywords)]

    def _result_lines(self, text: str) -> list[str]:
        keywords = ["MIoU", "精确率", "降低", "缩短", "完成", "输出", "交付", "提升", "%"]
        return [line.lstrip("-• ").strip() for line in normalize_lines(text) if any(key in line for key in keywords)]

    def _github_keywords(self, title: str, tech_stack: list[str]) -> list[str]:
        keywords = [f"{title} Python"]
        if tech_stack:
            keywords.append(" ".join(tech_stack[:4]) + " project")
        if "遥感" in title or "TTPA" in title:
            keywords.append("remote sensing landslide segmentation UNet PyTorch")
        if "Dify" in title or "Ollama" in title:
            keywords.append("Dify Ollama Docker local LLM workflow")
        return dedupe_keep_order(keywords)

    def _normalize_project(self, item: dict, source: str) -> dict:
        return {
            "name": item.get("name") or item.get("project_name") or "未命名项目",
            "project_time": item.get("project_time", ""),
            "project_type": item.get("project_type", ""),
            "background": item.get("background", ""),
            "tech_stack": item.get("tech_stack", []),
            "my_role": item.get("my_role") or item.get("role") or "负责核心功能开发、测试验证与文档整理。",
            "core_features": item.get("core_features", []),
            "technical_highlights": item.get("technical_highlights", []),
            "measurable_results": item.get("measurable_results", []),
            "reproduction_steps": item.get("reproduction_steps", []),
            "reproducible_method": item.get("reproducible_method", ""),
            "github_search_keywords": item.get("github_search_keywords", []),
            "source": item.get("source", source),
        }
