# AI Job Agent Platform

这是平台项目根目录。后端在 `backend/`，前端在 `frontend/`。

## 启动后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## 使用前端

直接用浏览器打开 `frontend/index.html`，或使用任意静态文件服务器托管该目录。

## 当前版本

V3 MVP：完整多 Agent 工作流、SQLite 任务记录、文件上传、Markdown/docx 导出和简单 Web 页面。

## Python 版本

请使用 Python 3.11+。如果系统默认 Python 较旧，请指定 3.11/3.12 的解释器创建虚拟环境。
