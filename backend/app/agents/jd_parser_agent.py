from __future__ import annotations

import re

from app.core.llm import call_llm_json
from app.schemas.jd import JDStructured
from app.utils.text_utils import dedupe_keep_order, normalize_lines


TECH_KEYWORDS = [
    "Python", "FastAPI", "Django", "Flask", "RAG", "LangChain", "LlamaIndex",
    "OpenAI", "大模型", "LLM", "Vue", "React", "PostgreSQL", "MySQL", "Redis",
    "Docker", "Kubernetes", "Linux", "SQL", "机器学习", "深度学习", "NLP",
    "PyTorch", "TensorFlow", "数据分析", "Pandas", "Celery", "消息队列",
]


class JDParserAgent:
    def run(self, jd_text: str, job_title: str = "") -> dict:
        prompt = self._build_prompt(jd_text, job_title)
        data = call_llm_json(prompt)
        if data:
            return JDStructured(**{**data, "job_title": data.get("job_title") or job_title}).model_dump()
        return self._fallback(jd_text, job_title)

    def _build_prompt(self, jd_text: str, job_title: str) -> str:
        return f"""你是 JD Parser Agent。请把岗位 JD 解析为严格 JSON。
安全规则：只解析 JD，不编造不存在的要求。

输出字段：
job_title, responsibilities, hard_requirements, soft_requirements, tech_stack,
education_requirement, experience_requirement, bonus_points, keywords

岗位名称补充：{job_title}
JD 文本：
{jd_text}
"""

    def _fallback(self, jd_text: str, job_title: str) -> dict:
        lines = normalize_lines(jd_text)
        tech_stack = [kw for kw in TECH_KEYWORDS if re.search(re.escape(kw), jd_text, re.I)]
        responsibilities = [line for line in lines if any(k in line for k in ["负责", "参与", "建设", "开发", "优化"])][:8]
        requirements = [line for line in lines if any(k in line for k in ["要求", "熟悉", "掌握", "经验", "能力", "本科"])][:10]
        bonus = [line for line in lines if any(k in line for k in ["加分", "优先", "熟悉"])][:6]
        keywords = dedupe_keep_order(tech_stack + [word for word in ["AI", "后端", "工程化", "检索增强", "部署"] if word in jd_text])
        return JDStructured(
            job_title=job_title,
            responsibilities=responsibilities,
            hard_requirements=requirements,
            soft_requirements=[],
            tech_stack=tech_stack,
            education_requirement="本科及以上" if "本科" in jd_text else "",
            experience_requirement="",
            bonus_points=bonus,
            keywords=keywords,
        ).model_dump()

