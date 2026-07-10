from __future__ import annotations

from app.core.llm import call_llm_json, dumps_for_prompt


class LearningRoadmapAgent:
    def run(self, matching: dict) -> dict:
        data = call_llm_json(f"""你是 Learning Roadmap Agent。输出严格 JSON。
必须包含 seven_days, thirty_days, hundred_days。
每一天都要包含 day, learning_goal, practice_task, deliverable, resume_improvement。

Matching:
{dumps_for_prompt(matching)}
""")
        if self._valid(data):
            return data
        return {
            "seven_days": self._build_plan(7, "冲刺"),
            "thirty_days": self._build_plan(30, "提升"),
            "hundred_days": self._build_plan(100, "求职项目"),
        }

    def run_versions(self, matching: dict, resume_versions: list[dict]) -> dict:
        result = {}
        for version in resume_versions:
            result[version["version_name"]] = self._roadmap_for_version(version)
        return result

    def _roadmap_for_version(self, version: dict) -> dict:
        positioning = version.get("positioning", "")
        base = self.run({})
        for bucket in ["seven_days", "thirty_days", "hundred_days"]:
            for item in base[bucket]:
                item["learning_goal"] = f"{item['learning_goal']}（{positioning}）"
                item["resume_improvement"] = f"{item['resume_improvement']}，服务于 {version.get('version_name', '')}"
        return base

    def _valid(self, data: dict) -> bool:
        return bool(data and len(data.get("seven_days", [])) >= 7 and len(data.get("thirty_days", [])) >= 30 and len(data.get("hundred_days", [])) >= 100)

    def _build_plan(self, days: int, stage: str) -> list[dict]:
        topics = [
            ("Python 工程基础", "整理虚拟环境、依赖、配置、日志和异常处理", "一个可运行的 Python 项目骨架", "强化 Python 工程化能力"),
            ("FastAPI 后端接口", "实现上传、任务创建、状态查询和结果获取接口", "FastAPI 接口 Demo 与接口文档", "补强后端开发关键词"),
            ("SQLite/PostgreSQL 数据建模", "设计 tasks、files、results 表并完成增删查改", "数据库表结构和 ORM 模型", "补强数据库与任务持久化经验"),
            ("Docker 部署", "编写 Dockerfile/docker-compose 并启动服务", "可一键启动的本地部署说明", "补强 Docker 和部署能力"),
            ("Ollama 本地大模型", "部署本地模型并通过 API 调用", "本地 LLM 服务 Demo", "补强私有化大模型部署经验"),
            ("Dify 工作流", "搭建输入、LLM、条件判断和输出节点", "Dify 工作流截图与配置说明", "补强 Agent/工作流经验"),
            ("RAG 知识库", "完成文档切分、向量入库、检索问答", "RAG 问答 Demo 和引用示例", "补强 RAG 项目经验"),
            ("Prompt 与结构化输出", "设计 JSON 输出 Prompt 并加入解析失败修复", "Prompt 模板和测试样例", "补强 LLM 应用工程能力"),
            ("遥感语义分割复盘", "整理 TTPA-Unet 项目数据、模型、指标和可视化", "科研项目 README 与结果图", "把科研经历改写成 AI 项目"),
            ("简历项目表达", "按 JD 重写 5 个项目并准备讲解稿", "新版 Markdown 简历和项目问答", "提升 ATS 和面试表达"),
        ]
        plan = []
        for day in range(1, days + 1):
            topic, task, deliverable, improvement = topics[(day - 1) % len(topics)]
            if days == 100 and day % 10 == 0:
                topic = "阶段复盘与投递迭代"
                task = "复盘本阶段项目、投递反馈和面试问题，更新简历版本"
                deliverable = "一份简历迭代记录和问题清单"
                improvement = "形成持续优化的求职闭环"
            plan.append({
                "day": day,
                "learning_goal": f"{stage}阶段：{topic}",
                "practice_task": task,
                "deliverable": deliverable,
                "resume_improvement": improvement,
            })
        return plan
