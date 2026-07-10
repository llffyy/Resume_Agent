# AI Job Agent Platform

一个面向日常投递的 V3 版 AI 求职智能体平台。用户上传自己的简历模板和岗位 JD 图片后，系统会自动识别 JD、解析岗位要求、分析简历匹配度、生成多版本定制简历，并输出面试题、学习路线和项目复现指南。

> 当前版本适合个人本地使用，也保留了后续扩展成 SaaS 的目录结构、任务模型和多 Agent 工作流。

![平台工作台示意图](docs/images/ui-workbench.svg)

## 核心能力

- 支持上传简历模板：`docx`、`pdf`、`markdown`、`txt`
- 支持上传一张或多张 JD 图片：`png`、`jpg`、`jpeg`
- 支持直接粘贴 JD 文本，避免本机未安装 OCR 时卡住
- 自动解析 JD：岗位职责、硬性要求、技术栈、加分项、关键词
- 自动解析简历：个人信息、教育经历、技能、项目、实习、科研、证书
- 个人信息与教育背景标记为不可修改，避免模型改写姓名、电话、邮箱、学校等基础信息
- 默认生成多份简历版本：
  - Version A：AI 应用工程师通用版
  - Version B：大模型应用 / RAG 方向版
  - Version C：AI Agent / 工作流自动化方向版
  - Version D：AI 后端工程化版，JD 偏后端时生成
  - Version E：AI 视觉 / 遥感智能解译版，JD 偏视觉时生成
- 每份简历包含 8 个项目，其中 3 个为 JD 强匹配新增项目
- 导出 Markdown 和 Word docx
- 如果上传的是 Word 模板，docx 导出会优先复用原模板样式
- 额外输出 ATS 评分、HR 评价、50 道面试题、7/30/100 天学习路线、项目复现指南

## 工作流

![V3 多智能体工作流](docs/images/workflow.svg)

执行顺序：

1. 保存上传文件
2. OCR Agent 识别 JD 图片，或使用用户粘贴的 JD 文本
3. JD Parser Agent 结构化岗位要求
4. Resume Parser Agent 结构化原简历，并锁定个人信息
5. Matching Agent 输出匹配度、缺失技能、风险项
6. GitHub Search Agent 生成开源项目参考方向
7. Project Generator Agent 为不同版本生成 8 个项目
8. Resume Rewrite Agent 生成多版本 Markdown 简历
9. ATS Review Agent 和 HR Review Agent 分别审查每个版本
10. Interviewer Agent 生成面试题
11. Learning Roadmap Agent 生成学习路线
12. Reproduction Guide Agent 生成项目复现指南
13. Export Agent 导出 Markdown 和 docx
14. 前端展示多版本结果并提供下载

## 项目结构

```text
ai-job-agent-platform/
├── backend/
│   ├── app/
│   │   ├── main.py                      # FastAPI 入口
│   │   ├── core/                        # 配置、数据库、LLM 封装
│   │   ├── agents/                      # 多智能体模块
│   │   ├── models/                      # SQLAlchemy 模型
│   │   ├── schemas/                     # Pydantic 数据结构
│   │   ├── services/                    # 文件、工作流、导出服务
│   │   ├── prompts/                     # LLM 提示词
│   │   └── utils/                       # JSON 与文本工具
│   ├── uploads/                         # 上传文件，已被 git 忽略
│   ├── outputs/                         # 生成结果，已被 git 忽略
│   ├── data/                            # SQLite 数据库，已被 git 忽略
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html                       # 静态页面
│   ├── app.js
│   └── style.css
├── docs/
│   └── images/                          # README 配图
└── README.md
```

## 输出文件

![输出结构](docs/images/outputs.svg)

一次任务完成后，结果会保存在：

```text
backend/outputs/<task_id>/
```

常见文件：

```text
result.json
version_a_resume.md
version_a_resume.docx
version_b_resume.md
version_b_resume.docx
version_c_resume.md
version_c_resume.docx
```

`result.json` 会保存完整 Agent 输出，包括 JD 解析、匹配度、项目列表、ATS、HR、面试题、学习路线和复现指南。

## 环境要求

| 软件 | 版本建议 | 说明 |
| --- | --- | --- |
| Python | 3.11+ | 后端运行环境 |
| Tesseract OCR | 可选 | 如果只粘贴 JD 文本，可以先不安装 |
| OpenAI API Key | 可选但推荐 | 未配置时会使用本地降级逻辑，效果会弱很多 |
| 浏览器 | Chrome / Edge | 打开静态前端页面 |

Windows 用户建议使用 PowerShell。

## 快速启动

### 1. 克隆项目

```powershell
git clone https://github.com/llffyy/Resume_Agent.git
cd Resume_Agent\backend
```

如果你已经在本机开发目录中：

```powershell
cd F:\codex_project\简历助手\ai-job-agent-platform\backend
```

### 2. 创建虚拟环境

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

如果你的默认 Python 版本低于 3.11，请改用自己的 Python 3.11/3.12 路径创建虚拟环境。

### 3. 安装依赖

```powershell
pip install -r requirements.txt
```

如果某些镜像源找不到指定版本，可以先升级 pip：

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. 创建环境变量文件

```powershell
Copy-Item .env.example .env
```

编辑 `backend/.env`：

```env
OPENAI_API_KEY=你的 OpenAI API Key
OPENAI_MODEL=gpt-4.1-mini
DATABASE_URL=sqlite:///./data/app.db
UPLOAD_DIR=./uploads
OUTPUT_DIR=./outputs
TESSERACT_CMD=
BACKEND_CORS_ORIGINS=*
```

如果暂时没有 OpenAI API Key，也可以先运行平台，但生成质量会下降。

### 5. 启动后端

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

看到下面内容说明启动成功：

```text
Uvicorn running on http://127.0.0.1:8000
Application startup complete.
```

接口文档地址：

```text
http://127.0.0.1:8000/docs
```

### 6. 打开前端

直接用浏览器打开：

```text
frontend/index.html
```

也可以在项目根目录启动一个简单静态服务：

```powershell
cd ..\frontend
python -m http.server 5173
```

然后访问：

```text
http://127.0.0.1:5173
```

## 使用教程

### 第一步：准备文件

建议准备：

1. 一份 Word 简历模板：优先 `docx`
2. 一张或多张 JD 截图：`png`、`jpg`、`jpeg`
3. 可选：把 JD 文本复制出来，粘贴到前端的 JD 文本框

> 想保留原简历的字体和排版时，请上传 `docx`。如果上传 PDF，系统只能读取内容，不能复用 Word 模板。

### 第二步：创建任务

在页面左侧填写：

- 简历模板
- JD 图片
- 岗位名称
- 公司名称
- 投递方向
- 目标风格
- 是否允许新增项目

点击“创建任务”。

### 第三步：运行任务

点击“运行任务”。系统会依次执行 OCR、JD 解析、简历解析、匹配分析、项目生成、简历改写、ATS/HR 审查和导出。

### 第四步：查看多版本结果

结果页会出现多个 Tab：

- Version A：通用 AI 应用工程师版
- Version B：RAG 方向版
- Version C：Agent 工作流版
- Version D/E：根据 JD 自动扩展

每个版本会展示：

- 版本定位
- 8 个项目
- 3 个新增项目标记
- Markdown 简历预览
- ATS 评分
- HR 评价
- 面试题
- 学习路线
- 项目复现指南
- Markdown / Word 下载按钮

### 第五步：下载简历

推荐优先下载 Word：

```text
version_a_resume.docx
version_b_resume.docx
version_c_resume.docx
```

如果你上传的是 `docx` 模板，Word 文件会尽量复用原模板样式。

## API 接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/tasks/create` | 上传简历和 JD 图片，创建任务 |
| GET | `/api/tasks/{task_id}` | 查看任务状态 |
| POST | `/api/tasks/{task_id}/run` | 执行完整工作流 |
| GET | `/api/tasks/{task_id}/result` | 获取完整结果 JSON |
| GET | `/api/tasks/{task_id}/download/markdown?version_index=0` | 下载指定版本 Markdown |
| GET | `/api/tasks/{task_id}/download/docx?version_index=0` | 下载指定版本 Word |

## Tesseract OCR 配置

如果你需要识别 JD 图片，请安装 Tesseract。

Windows 常见安装路径：

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

然后在 `.env` 中配置：

```env
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

如果没有安装 Tesseract，也可以把 JD 文字复制到“JD 文本”输入框，系统会优先使用你粘贴的文本。

## 数据安全规则

本项目默认遵守这些简历生成约束：

- 不修改姓名、电话、邮箱、学校、学历、专业、毕业时间等个人基础信息
- 不虚构公司实习经历
- 不虚构真实商业上线成果
- 不写“服务百万用户”“提升营收”“带领团队”等无证据表述
- 允许生成个人项目、学习项目、开源复现项目、Demo 系统项目、科研延展项目
- 新增项目必须可复现，且适合应届生或转行 AI 求职者完成
- 正式简历正文不写“可复现方式”“GitHub 搜索关键词”“为什么适合 JD”等内部辅助字段

## 常见问题

### 1. 运行 `uvicorn` 提示找不到命令

优先使用：

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

这比直接输入 `uvicorn` 更稳。

### 2. 安装依赖时提示 Python 版本不匹配

请确认 Python 版本：

```powershell
python --version
```

建议使用 Python 3.11 或 3.12。

### 3. 生成的 Word 不像我的模板

请确认上传的是 `.docx`，不是 PDF。PDF 只能抽取文本，不能复用 Word 模板样式。

### 4. OCR 没有效果

检查 Tesseract 是否安装，并确认 `.env` 中 `TESSERACT_CMD` 指向正确路径。临时方案是直接粘贴 JD 文本。

### 5. 生成质量一般

请确认 `.env` 中配置了有效的 `OPENAI_API_KEY`。没有 API Key 时，系统会使用本地规则降级生成，内容会更模板化。

## 开发说明

本项目当前是本地 MVP，但结构按可扩展 SaaS 预留：

- `models/task.py`：任务持久化
- `services/workflow_service.py`：多 Agent 编排
- `agents/`：每个 Agent 独立职责
- `services/version_validator.py`：多版本简历强校验
- `services/docx_service.py`：Word 导出与模板复用
- `frontend/`：无构建工具的静态工作台

后续可扩展方向：

- 登录与用户系统
- 历史版本管理
- 真实 GitHub API 检索
- PDF 导出
- 在线 Word 预览
- 队列任务与异步执行
- SaaS 部署与对象存储

## Git 提交建议

```powershell
git add .
git commit -m "Update README tutorial"
git push
```

注意：`.env`、数据库、上传文件和输出文件已经在 `.gitignore` 中忽略，不要手动强制提交。
