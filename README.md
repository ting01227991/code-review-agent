# CodeReview Agent：智能代码审查助手

本项目是面向软件研发场景的代码审查 Agent。当前已实现 FastAPI 后端 MVP 和 React + Vite + TypeScript 前端。

## 当前目录结构

```text
code-review-agent/
  backend/
    app/
    requirements.txt
    README.md
  frontend/
    src/
    package.json
  README.md
```

## 后端能力

- 上传本地 diff 文件。
- 解析变更文件、语言、行号、增删代码块。
- 检索内置代码规范知识库。
- OpenAI-compatible LLM Client。
- 无 API Key 时自动使用 mock 审查模式。
- 支持通过 `backend/.env` 配置 OpenAI-compatible 大模型 API，包括 OpenAI、DeepSeek、通义千问兼容接口、Moonshot、本地 Ollama 等。
- 生成结构化问题列表和 Markdown 审查报告。
- SQLite 保存 ReviewTask、ReviewIssue、ReviewLog。
- SSE 输出 Agent 执行步骤：planning、fetching_diff、parsing_diff、retrieving_rules、reviewing_code、self_checking、generating_report、final。

## 前端能力

- 输入 GitHub PR / GitLab MR 链接创建审查任务。
- 上传本地 diff 文件创建审查任务。
- 通过 SSE 展示审查执行过程。
- 展示 Markdown 审查报告。
- 展示问题列表，并支持 High / Medium / Low 筛选。
- 展示历史任务列表并查看历史结果。

## 启动后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

更多说明见 `backend/README.md`。

## 启动前端

```bash
cd frontend
npm install
npm run dev
```

默认访问：

```text
http://127.0.0.1:5173
```

前端默认连接：

```text
http://127.0.0.1:8010
```

可通过 `frontend/.env.local` 覆盖：

```bash
VITE_API_BASE_URL=http://127.0.0.1:8010
```
