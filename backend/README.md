# Backend

FastAPI 后端服务，提供任务创建、工作流执行、结果查询和文件下载接口。

## 安装

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

## 启动

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

如果你的默认 `python` 低于 3.11，请先切换到 Python 3.11+，再安装依赖和启动服务。

## 访问接口文档

```text
http://127.0.0.1:8000/docs
```

## 说明

- 未配置 OpenAI API Key 时，系统会使用本地规则化降级结果。
- OCR 依赖 Tesseract。若未安装，OCR Agent 会给出错误提示，任务仍会尽量继续。
- 个人信息在 Resume Parser Agent 中标记为 `immutable`，Resume Rewrite Agent 会使用原始个人信息覆盖输出，防止改写。
