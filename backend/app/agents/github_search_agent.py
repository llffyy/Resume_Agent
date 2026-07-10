from __future__ import annotations


class GitHubSearchAgent:
    """Generate project-specific GitHub reference directions.

    V3 MVP does not call GitHub API yet, but it must produce concrete search
    directions that help the user find reproducible open-source references.
    """

    def run(self, jd: dict) -> list[dict]:
        techs = jd.get("tech_stack", []) or jd.get("keywords", [])
        common = " ".join(techs[:4])
        return [
            {
                "project_name": "TTPA-Unet 遥感滑坡智能解译项目",
                "github_search_keywords": "remote sensing landslide segmentation UNet PyTorch",
                "project_usage": "参考遥感语义分割、滑坡识别、UNet/DeepLabv3+ 训练与评估代码结构。",
                "resume_reason": "可以支撑用户原有科研背景，并转写为计算机视觉/深度学习 AI 项目表达。",
                "recommended_readme_focus": ["数据集准备", "模型训练", "指标评估", "预测结果可视化"],
            },
            {
                "project_name": "Docker + Ollama 私有化大模型部署项目",
                "github_search_keywords": "Ollama Docker FastAPI local LLM API server",
                "project_usage": "参考 Ollama 本地模型服务、Docker Compose、FastAPI 封装调用接口。",
                "resume_reason": "直接匹配 AI 应用工程师常见的大模型部署、接口服务和工程化能力。",
                "recommended_readme_focus": ["模型拉取", "容器启动", "API 调用", "显存/延迟记录"],
            },
            {
                "project_name": "Dify + 本地大模型智能工作流项目",
                "github_search_keywords": "Dify Ollama workflow agent Docker",
                "project_usage": "参考 Dify 工作流编排、本地模型接入、Agent 节点配置和示例应用。",
                "resume_reason": "突出 Agent、工作流、Prompt 编排和低代码 AI 应用落地能力。",
                "recommended_readme_focus": ["工作流截图", "节点说明", "模型接口配置", "样例输入输出"],
            },
            {
                "project_name": "RAG 企业知识库问答系统",
                "github_search_keywords": f"LangChain RAG FastAPI vector database Docker {common}",
                "project_usage": "参考文档解析、文本切分、向量库、检索增强问答和引用溯源实现。",
                "resume_reason": "RAG 是 AI 应用工程岗位高频项目，适合作为新增个人/开源复现项目。",
                "recommended_readme_focus": ["文档导入", "向量索引", "问答接口", "引用溯源", "效果评测"],
            },
            {
                "project_name": "AI 简历优化智能体平台",
                "github_search_keywords": "AI resume optimizer job matching multi agent FastAPI OpenAI",
                "project_usage": "参考简历解析、JD 匹配、多 Agent 工作流、docx 导出和任务历史保存。",
                "resume_reason": "与当前平台本身一致，可作为个人项目展示 AI Agent 产品化和全栈能力。",
                "recommended_readme_focus": ["系统架构", "Agent 流程", "接口列表", "导出结果", "安全规则"],
            },
            {
                "project_name": "招聘助手 Agent / 数据分析 Agent / 客服 Agent",
                "github_search_keywords": "LLM agent FastAPI workflow RAG assistant",
                "project_usage": "根据 JD 关键词扩展一个业务 Agent，参考分类、问答、报告生成或任务编排项目。",
                "resume_reason": "作为第 6 个可选项目，用来补足业务场景化 Agent 能力。",
                "recommended_readme_focus": ["业务场景", "Agent 角色", "输入输出", "异常兜底", "部署步骤"],
            },
        ]
