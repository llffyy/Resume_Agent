# Backend

FastAPI 后端服务，负责文件上传、任务创建、多 Agent 工作流执行、结果查询和 Markdown / Word 文件下载。

## 启动

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

接口文档：

```text
http://127.0.0.1:8000/docs
```

## 环境变量

参考 `.env.example`：

```env
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
DATABASE_URL=sqlite:///./data/app.db
UPLOAD_DIR=./uploads
OUTPUT_DIR=./outputs
TESSERACT_CMD=
BACKEND_CORS_ORIGINS=*
```

## 说明

- 推荐使用 Python 3.11+。
- 未配置 OpenAI API Key 时，系统会使用本地规则降级生成，效果会弱一些。
- OCR 依赖 Tesseract；如果未安装，可在前端直接粘贴 JD 文本。
- 上传文件、生成结果、SQLite 数据库和 `.env` 都已被 `.gitignore` 忽略。
