from __future__ import annotations

from app.core.llm import call_llm_json, dumps_for_prompt


class ReproductionGuideAgent:
    def run(self, projects: list[dict]) -> list[dict]:
        data = call_llm_json(f"""你是 Reproduction Guide Agent。为每个最终简历项目生成复现指南。
输出严格 JSON：{{"guides":[...]}}

每个指南必须包含：
project_name, project_intro, architecture, environment_dependencies,
directory_structure, core_modules, data_preparation, startup_steps,
api_design, test_method, github_search_keywords, resume_writing_advice。

项目：
{dumps_for_prompt(projects)}
""")
        guides = data.get("guides", []) if data else []
        if len(guides) >= len(projects):
            return guides
        return [self._guide_for(project) for project in projects]

    def run_versions(self, resume_versions: list[dict]) -> dict:
        return {
            version["version_name"]: self.run(version.get("projects", []))
            for version in resume_versions
        }

    def _guide_for(self, project: dict) -> dict:
        name = project.get("name", "")
        techs = project.get("tech_stack", [])
        lower = name.lower()
        if "rag" in lower or "知识库" in name:
            architecture = "前端/接口层 -> 文档解析 -> 文本切分 -> Embedding -> 向量库 -> 检索召回 -> LLM 生成 -> 引用展示"
            data = "准备公开 PDF、Markdown 或产品手册，构建 20-50 条样例问答用于验证。"
            api = ["POST /documents/upload", "POST /knowledge-base/index", "POST /chat/query", "GET /chat/history"]
        elif "ollama" in lower or "大模型部署" in name:
            architecture = "Docker/Ollama 模型服务 -> FastAPI 代理接口 -> 调用日志与错误处理 -> 前端或工作流调用"
            data = "准备开源模型名称、测试 Prompt、显存/响应耗时记录表。"
            api = ["GET /health", "POST /llm/chat", "POST /llm/generate", "GET /metrics"]
        elif "dify" in lower or "工作流" in name:
            architecture = "Dify 输入节点 -> Prompt/LLM 节点 -> 条件判断节点 -> API 工具节点 -> 输出节点"
            data = "准备 3-5 个业务样例输入、期望输出和失败兜底样例。"
            api = ["Dify workflow run API", "Ollama /api/chat", "FastAPI custom tool endpoint"]
        elif "ttpa" in lower or "遥感" in name:
            architecture = "遥感数据 -> 切片/增强 -> 模型训练 -> 预测 mask -> 指标评估 -> 可视化输出"
            data = "准备公开遥感滑坡数据、标签 mask、DEM/Slope 样例数据或小规模自建样例。"
            api = ["python train.py", "python predict.py", "python evaluate.py", "python visualize.py"]
        else:
            architecture = "Web 前端 -> FastAPI 任务接口 -> 多 Agent 服务层 -> SQLite/文件存储 -> Markdown/docx 导出"
            data = "准备样例简历、JD 文本、JD 图片和预期输出结果。"
            api = ["POST /api/tasks/create", "POST /api/tasks/{id}/run", "GET /api/tasks/{id}/result", "GET /api/tasks/{id}/download/docx"]

        return {
            "project_name": name,
            "project_intro": project.get("background", ""),
            "architecture": architecture,
            "environment_dependencies": ["Python 3.11+", "FastAPI", "Docker 可选"] + techs[:8],
            "directory_structure": [
                "README.md",
                "app/main.py",
                "app/services/",
                "app/agents/ 或 app/modules/",
                "data/samples/",
                "outputs/",
                "tests/",
            ],
            "core_modules": project.get("core_features", []),
            "data_preparation": data,
            "startup_steps": project.get("reproduction_steps", []),
            "api_design": api,
            "test_method": [
                "准备 3-5 条样例输入",
                "验证接口状态码和 JSON 结构",
                "检查核心输出是否符合预期",
                "记录失败样例和修复方式",
            ],
            "github_search_keywords": project.get("github_search_keywords", []),
            "resume_writing_advice": [
                "写成个人项目、科研项目或开源复现项目，不写公司生产上线。",
                "突出个人职责、技术栈、可复现步骤和合理成果。",
                "用 Demo、公开数据集、README、接口测试等证据支撑项目真实性。",
            ],
        }
