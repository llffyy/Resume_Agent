from __future__ import annotations

from copy import deepcopy

from app.utils.text_utils import dedupe_keep_order


class ProjectGeneratorAgent:
    """Generate JD-oriented projects for multiple resume versions."""

    def run(self, jd: dict, resume: dict, github_refs: list[dict], allow_new_projects: bool = True) -> list[dict]:
        profiles = self.build_version_profiles(jd)
        versions = self.generate_projects_for_versions(jd, resume, profiles)
        return versions[0]["projects"] if versions else []

    def build_version_profiles(self, jd: dict) -> list[dict]:
        jd_text = " ".join(jd.get("keywords", []) + jd.get("tech_stack", []) + [jd.get("job_title", "")]).lower()
        profiles = [
            {
                "version_name": "Version A：AI 应用工程师通用版",
                "positioning": "面向 AI 应用工程师岗位，突出 Python、FastAPI、RAG、LangChain、Agent 和 Docker 的综合应用能力。",
                "focus_keywords": ["Python", "FastAPI", "RAG", "LangChain", "Agent", "Docker"],
            },
            {
                "version_name": "Version B：大模型应用 / RAG 方向版",
                "positioning": "面向大模型应用和知识库问答岗位，突出 RAG、向量数据库、Embedding、Prompt Engineering 和 LangChain/LlamaIndex。",
                "focus_keywords": ["RAG", "向量数据库", "Embedding", "知识库问答", "Prompt Engineering", "LangChain", "LlamaIndex"],
            },
            {
                "version_name": "Version C：AI Agent / 工作流自动化方向版",
                "positioning": "面向 Agent 和自动化工作流岗位，突出 Dify、LangGraph、多智能体、工具调用和工作流编排。",
                "focus_keywords": ["Agent", "Dify", "LangGraph", "多智能体", "工具调用", "工作流编排"],
            },
        ]
        if any(word in jd_text for word in ["backend", "后端", "fastapi", "api", "redis", "postgresql", "mysql"]):
            profiles.append({
                "version_name": "Version D：AI 后端工程化版",
                "positioning": "面向 AI 后端工程化岗位，突出 API 服务、任务队列、数据库、缓存、部署和可观测性。",
                "focus_keywords": ["FastAPI", "PostgreSQL", "Redis", "Docker", "任务队列", "API 服务", "工程化"],
            })
        if any(word in jd_text for word in ["视觉", "cv", "opencv", "遥感", "图像", "检测", "分割", "pytorch"]):
            profiles.append({
                "version_name": "Version E：AI 视觉 / 遥感智能解译版",
                "positioning": "面向 AI 视觉和遥感智能解译岗位，突出 PyTorch、OpenCV、语义分割、目标检测和遥感数据处理。",
                "focus_keywords": ["PyTorch", "OpenCV", "语义分割", "目标检测", "遥感", "深度学习", "模型评估"],
            })
        return profiles

    def generate_projects_for_versions(
        self,
        jd_structured: dict,
        resume_structured: dict,
        version_profiles: list[dict],
        required_total_projects: int = 8,
        required_new_projects: int = 3,
    ) -> list[dict]:
        versions = []
        base_projects = self._base_rewritten_projects(jd_structured, resume_structured)
        for profile in version_profiles:
            rewritten = deepcopy(base_projects)[: required_total_projects - required_new_projects]
            new_projects = self._new_projects_for_profile(profile, jd_structured)[:required_new_projects]
            projects = rewritten + new_projects
            versions.append({
                "version_name": profile["version_name"],
                "positioning": profile["positioning"],
                "project_strategy": (
                    f"保留并重写 {len(rewritten)} 个真实科研/实践基础项目，"
                    f"新增 {len(new_projects)} 个与 JD 强匹配、可复现的项目。"
                ),
                "projects": projects,
            })
        return versions

    def _base_rewritten_projects(self, jd: dict, resume: dict) -> list[dict]:
        techs = self._techs(jd)
        raw_text = resume.get("raw_text", "")
        projects = [
            self._project(
                "TTPA-Unet 遥感滑坡智能解译项目",
                False,
                "original_rewritten",
                ["深度学习", "计算机视觉", "遥感", "语义分割"],
                "科研项目",
                "2025.06 - 2026.03",
                "面向复杂地形下群发滑坡自动解译需求，基于遥感影像、DEM 和坡度等地理信息数据，构建滑坡语义分割与滑源区识别模型。",
                ["Python", "PyTorch", "OpenCV", "UNet", "语义分割", "遥感", "DEM"] + techs[:2],
                ["负责数据标注与预处理", "负责模型结构改良与训练验证", "负责对比实验、指标统计和论文项目成果整理"],
                ["遥感影像与地形因子预处理", "TTPA-Unet 模型训练与推理", "滑坡边界像素级识别", "SegNet/DeepLabv3+ 对比实验"],
                ["融合光学影像、DEM、Slope 等多源数据", "引入地形纹理先验注意力和物理门控思路", "将科研结果转化为可复现实验流程"],
                self._ttpa_results(raw_text),
                ["准备公开遥感滑坡数据", "安装 PyTorch/OpenCV 依赖", "运行训练、预测和评估脚本", "输出 mask、MIoU 和 Precision 指标"],
                ["remote sensing landslide segmentation UNet PyTorch", "DeepLabv3 SegNet UNet remote sensing"],
                "保留真实科研基础，匹配 JD 中 AI、深度学习、计算机视觉和数据处理能力要求。",
            ),
            self._project(
                "Docker + Ollama 私有化大模型部署项目",
                False,
                "original_rewritten",
                ["Docker", "Ollama", "本地大模型", "API 服务"],
                "AI 应用项目",
                "2025.12 - 2026.02",
                "面向本地化、离线化大模型应用场景，使用 Docker 和 Ollama 搭建开源大模型推理服务，并封装 API 供上层应用调用。",
                ["Docker", "Ollama", "Qwen", "Python", "FastAPI", "Linux", "RESTful API"] + techs[:2],
                ["负责模型服务容器化部署", "负责端口、资源和接口配置", "负责 API 联调、异常排查和部署文档整理"],
                ["Ollama 本地模型拉取与启动", "Docker 容器化部署", "FastAPI 封装模型调用接口", "显存和并发问题排查"],
                ["容器化降低环境差异", "量化模型适配单机显存资源", "本地模型封装为可复用 API 服务"],
                self._ollama_results(raw_text),
                ["安装 Docker 和 Ollama", "拉取 Qwen/Llama 开源模型", "编写 FastAPI 调用接口", "使用 curl/Postman 验证输出"],
                ["Ollama Docker FastAPI local LLM", "Qwen Ollama API server"],
                "匹配 JD 中大模型部署、Docker、API 服务和 AI 工程化能力要求。",
            ),
            self._project(
                "Dify + 本地大模型智能工作流项目",
                False,
                "original_rewritten",
                ["Dify", "Agent", "工作流", "Prompt Engineering"],
                "AI 应用项目",
                "2025.12 - 2026.02",
                "基于 Dify 接入本地 Ollama 大模型，搭建自动化业务工作流，用于文本解析、任务分发、结果生成和人工确认。",
                ["Dify", "Agent", "Ollama", "Docker", "Prompt Engineering", "HTTP API", "Python"] + techs[:2],
                ["负责工作流节点设计", "负责提示词配置和模型接入", "负责接口联调、异常分支和使用文档整理"],
                ["Dify 工作流节点编排", "本地大模型接入", "多步骤任务处理", "失败重试与人工确认"],
                ["本地 LLM 与可视化工作流结合", "Prompt 模板控制输出格式", "Agent 任务拆分为解析、生成、审查和导出环节"],
                ["完成本地智能工作流 Demo", "支持样例输入到结构化输出验证", "整理工作流配置和排错说明"],
                ["启动 Ollama 模型服务", "部署 Dify", "配置本地模型 Endpoint", "搭建并运行样例工作流"],
                ["Dify Ollama workflow local LLM", "Dify agent workflow Docker"],
                "匹配 JD 中 Agent、Dify、工作流编排和大模型应用落地要求。",
            ),
            self._project(
                "遥感影像语义分割实验与可视化平台",
                False,
                "research_extension",
                ["PyTorch", "OpenCV", "语义分割", "可视化"],
                "科研延展项目",
                "2026.01 - 2026.03",
                "基于原有遥感滑坡研究，延展为可复现的语义分割实验平台，支持训练配置、指标评估和预测结果可视化。",
                ["Python", "PyTorch", "OpenCV", "Matplotlib", "语义分割", "遥感"] + techs[:2],
                ["负责训练脚本整理", "负责评估指标统计", "负责预测结果可视化和 README 复现说明"],
                ["数据切片与增强", "模型训练与验证", "MIoU/Precision 指标统计", "预测 mask 可视化"],
                ["训练配置文件化", "公开数据集可复现", "结果图像和指标表统一输出"],
                ["完成公开样例数据实验", "输出预测图和评估表", "整理训练与推理步骤"],
                ["准备公开遥感数据", "生成训练切片", "运行训练和预测脚本", "查看可视化结果"],
                ["remote sensing semantic segmentation PyTorch", "UNet visualization segmentation"],
                "补足 AI 视觉和实验复现能力，也可服务视觉/遥感方向 JD。",
            ),
            self._project(
                "AI 求职多 Agent 工作流平台",
                False,
                "personal_practice_rewritten",
                ["FastAPI", "多智能体", "简历生成", "docx 导出"],
                "个人项目",
                "2026.03 - 2026.04",
                "面向日常岗位投递场景，构建 JD 驱动的多 Agent 平台，实现 JD 解析、简历匹配、多版本项目生成、面试题和复现指南输出。",
                ["Python", "FastAPI", "Pydantic", "SQLite", "python-docx", "Jinja2", "Agent"] + techs[:2],
                ["负责多 Agent 工作流设计", "负责任务接口、结果持久化和导出模块", "负责前端展示和多版本简历生成"],
                ["任务创建与状态管理", "JD/简历结构化解析", "多版本项目生成", "Markdown/docx 导出"],
                ["result.json 保存完整 Agent 输出", "个人信息 immutable 保护", "多版本差异化项目策略"],
                ["完成本地可运行 MVP", "支持多版本简历和 docx 导出", "支持面试题、学习路线和复现指南生成"],
                ["安装依赖", "配置 .env", "启动 FastAPI", "上传样例简历和 JD 文本运行完整流程"],
                ["AI resume optimizer FastAPI multi agent", "JD resume matching LLM"],
                "匹配 JD 中 Python、FastAPI、Agent、文档生成和 AI 应用产品化能力要求。",
            ),
        ]
        return projects

    def _new_projects_for_profile(self, profile: dict, jd: dict) -> list[dict]:
        name = profile["version_name"]
        if "Version B" in name:
            return self._version_b_new(jd)
        if "Version C" in name:
            return self._version_c_new(jd)
        if "Version D" in name:
            return self._version_d_new(jd)
        if "Version E" in name:
            return self._version_e_new(jd)
        return self._version_a_new(jd)

    def _version_a_new(self, jd: dict) -> list[dict]:
        return [
            self._new("RAG 企业知识库问答系统", ["RAG", "FastAPI", "LangChain"], "个人项目 / 开源复现项目", "2026.04 - 2026.05", "基于公开文档构建企业知识库问答 Demo，支持文档导入、检索增强问答和引用溯源。"),
            self._new("AI 简历优化智能体平台", ["OCR", "JD 解析", "多智能体", "FastAPI"], "个人项目 / Demo 系统项目", "2026.04 - 2026.05", "围绕岗位投递场景，构建 OCR、JD 解析、简历匹配、多版本简历生成和 docx 导出的智能体平台。"),
            self._new("FastAPI 大模型接口服务平台", ["FastAPI", "OpenAI API", "Docker", "Redis"], "个人项目", "2026.05 - 2026.06", "封装统一大模型调用接口，支持流式输出、任务记录、失败重试和 Docker 本地部署。"),
        ]

    def _version_b_new(self, jd: dict) -> list[dict]:
        return [
            self._new("多源文档 RAG 知识库系统", ["RAG", "LangChain", "向量数据库", "Embedding"], "开源复现项目", "2026.04 - 2026.05", "支持 PDF、Markdown、TXT 多源文档接入，完成切分、向量化、检索和引用回答。"),
            self._new("向量数据库语义检索评测平台", ["Embedding", "向量数据库", "检索评测", "Python"], "学习项目", "2026.05 - 2026.06", "比较不同 Embedding、chunk size 和检索阈值对召回质量的影响，输出评测报告。"),
            self._new("PDF 文档问答助手", ["PDF 解析", "RAG", "Prompt Engineering", "LlamaIndex"], "Demo 系统项目", "2026.05 - 2026.06", "面向论文、制度和手册类 PDF，构建文档问答、摘要生成和引用定位功能。"),
        ]

    def _version_c_new(self, jd: dict) -> list[dict]:
        return [
            self._new("Dify 智能客服工作流", ["Dify", "Agent", "工作流", "知识库"], "Demo 系统项目", "2026.04 - 2026.05", "基于 Dify 搭建客服问答、意图识别、工单分流和人工兜底工作流。"),
            self._new("LangGraph 多智能体任务调度系统", ["LangGraph", "多智能体", "工具调用", "Python"], "学习项目 / 开源复现项目", "2026.05 - 2026.06", "构建规划、检索、执行、审查多 Agent 协作流程，支持工具调用和状态流转。"),
            self._new("JD 简历匹配 Agent 平台", ["Agent", "JD 解析", "简历匹配", "FastAPI"], "个人项目", "2026.05 - 2026.06", "实现 JD Parser、Resume Parser、Matching Agent 和 Review Agent 串联，输出匹配度和优化建议。"),
        ]

    def _version_d_new(self, jd: dict) -> list[dict]:
        return [
            self._new("AI 任务队列与异步处理平台", ["FastAPI", "Celery", "Redis", "PostgreSQL"], "个人项目", "2026.04 - 2026.05", "将 OCR、LLM 调用和 docx 导出改造成异步任务，支持状态查询和失败重试。"),
            self._new("大模型网关与调用审计系统", ["FastAPI", "OpenAI API", "日志", "限流"], "Demo 系统项目", "2026.05 - 2026.06", "封装多模型调用、额度统计、错误重试、调用日志和成本记录。"),
            self._new("AI 应用 Docker Compose 部署模板", ["Docker", "Nginx", "FastAPI", "PostgreSQL"], "开源复现项目", "2026.05 - 2026.06", "整理 AI 应用常见后端、数据库、缓存和文件存储的一键启动模板。"),
        ]

    def _version_e_new(self, jd: dict) -> list[dict]:
        return [
            self._new("遥感目标检测 Demo 系统", ["PyTorch", "YOLO", "OpenCV", "遥感"], "科研延展项目", "2026.04 - 2026.05", "基于公开遥感图像完成目标检测训练、推理和结果可视化。"),
            self._new("滑坡影像数据标注与增强工具", ["OpenCV", "数据增强", "遥感", "Python"], "个人项目", "2026.05 - 2026.06", "实现遥感影像裁剪、mask 检查、增强预览和数据集划分。"),
            self._new("视觉模型评估与报告生成平台", ["PyTorch", "评估指标", "可视化", "FastAPI"], "Demo 系统项目", "2026.05 - 2026.06", "统计 MIoU、Precision、Recall 等指标，自动生成模型评估 Markdown 报告。"),
        ]

    def _new(self, project_name: str, jd_keywords: list[str], project_type: str, time: str, background: str) -> dict:
        tech_stack = dedupe_keep_order(jd_keywords + ["Python", "FastAPI", "Docker"])
        return self._project(
            project_name,
            True,
            "generated_from_jd",
            jd_keywords,
            project_type,
            time,
            background,
            tech_stack,
            ["负责需求拆解和技术方案设计", "负责核心模块开发、接口联调和测试验证", "负责 README、复现步骤和项目讲解材料整理"],
            ["数据/文件上传与解析", "核心业务流程处理", "结构化结果输出", "本地 Demo 运行和测试"],
            ["围绕 JD 技术栈设计可复现闭环", "使用 FastAPI 提供接口服务", "通过 Docker/README 降低复现门槛"],
            ["完成本地可运行 Demo", "使用样例数据完成核心流程验证", "整理接口示例和复现文档"],
            ["准备公开样例数据", "安装 requirements.txt", "配置 .env", "启动 FastAPI 服务", "运行样例请求并检查输出"],
            [f"{project_name} GitHub", " ".join(jd_keywords + ["FastAPI", "Python"])],
            f"该项目覆盖 {', '.join(jd_keywords)}，能直接回应 JD 对 AI 应用落地、工程实现和可复现项目经验的要求。",
        )

    def _project(
        self,
        project_name: str,
        is_new: bool,
        source: str,
        jd_keywords: list[str],
        project_type: str,
        time: str,
        background: str,
        tech_stack: list[str],
        responsibilities: list[str],
        core_features: list[str],
        highlights: list[str],
        results: list[str],
        reproduction_steps: list[str],
        github_keywords: list[str],
        why: str,
    ) -> dict:
        return {
            "project_name": project_name,
            "name": project_name,
            "is_new": is_new,
            "source": source,
            "jd_match_keywords": dedupe_keep_order(jd_keywords),
            "project_type": project_type,
            "time": time,
            "project_time": time,
            "background": background,
            "tech_stack": dedupe_keep_order(tech_stack),
            "my_responsibilities": responsibilities,
            "my_role": "；".join(responsibilities),
            "core_features": core_features,
            "technical_highlights": highlights,
            "quantified_results": results,
            "measurable_results": results,
            "reproduction_steps": reproduction_steps,
            "github_search_keywords": github_keywords,
            "why_match_jd": why,
        }

    def _techs(self, jd: dict) -> list[str]:
        fallback = ["Python", "FastAPI", "RAG", "LangChain", "Docker", "Agent"]
        return dedupe_keep_order(jd.get("tech_stack", []) + jd.get("keywords", []) + fallback)[:10]

    def _ttpa_results(self, raw_text: str) -> list[str]:
        results = ["完成遥感影像样例数据训练、预测和可视化结果输出。"]
        if "83.5" in raw_text:
            results.insert(0, "原实验记录中改进模型 MIoU 达 83.5%。")
        if "86.1" in raw_text:
            results.insert(1, "原实验记录中精确率达 86.1%。")
        return results

    def _ollama_results(self, raw_text: str) -> list[str]:
        results = ["完成本地大模型推理服务 Demo，支持 HTTP API 调用和离线环境验证。"]
        if "60%" in raw_text:
            results.append("原项目记录包含显存占用降低 60% 的量化优化经验。")
        if "70%" in raw_text:
            results.append("原项目记录包含部署交付周期缩短 70% 的工程优化经验。")
        return results
