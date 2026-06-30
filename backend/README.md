# CodeReview Agent Backend

FastAPI 后端 MVP，支持上传本地 diff 文件、解析变更文件和行号、检索内置代码规范、调用 OpenAI-compatible LLM 或 mock 模式生成审查意见，并保存审查任务历史。

## 功能范围

- `POST /api/review/upload-diff`：上传 `.diff` / `.patch` / `.txt` 文件，创建后台审查任务。
- `POST /api/review/from-url`：提交 GitHub PR 或 GitLab MR 链接，创建后台审查任务。
- `GET /api/review/stream/{task_id}`：以 SSE 形式输出任务步骤日志。
- `GET /api/review/tasks`：查询历史任务。
- `GET /api/review/tasks/{task_id}`：查询任务详情、问题列表和 Markdown 报告。
- `GET /api/llm/status`：查看当前大模型是 mock 模式还是 API 模式。
- `GET /api/llm/status?probe=true`：真实调用一次大模型 API，测试连接是否成功。
- `GET /health`：健康检查。

## 环境变量

后端启动时会自动读取 `backend/.env`。可以先复制示例文件：

```bash
copy .env.example .env
```

```bash
LLM_PROVIDER=openai_compatible
LLM_API_KEY=your_key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
LLM_CHAT_PATH=/chat/completions
LLM_AUTH_HEADER=Authorization
LLM_AUTH_SCHEME=Bearer
LLM_MOCK_MODE=auto
LLM_REQUIRE_API_KEY=true
LLM_TIMEOUT_SECONDS=60
LLM_TEMPERATURE=0.2
GITHUB_TOKEN=your_github_token
GITLAB_TOKEN=your_gitlab_token
```

如果 `LLM_MOCK_MODE=auto` 且不配置 `LLM_API_KEY`，系统自动进入 mock 模式，仍可通过上传 diff 完成完整演示。

## 常见大模型配置示例

OpenAI：

```bash
LLM_PROVIDER=openai
LLM_API_KEY=sk-...
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

DeepSeek：

```bash
LLM_PROVIDER=deepseek
LLM_API_KEY=sk-...
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

通义千问 OpenAI-compatible：

```bash
LLM_PROVIDER=qwen
LLM_API_KEY=sk-...
LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL=qwen-plus
```

Moonshot：

```bash
LLM_PROVIDER=moonshot
LLM_API_KEY=sk-...
LLM_BASE_URL=https://api.moonshot.cn/v1
LLM_MODEL=moonshot-v1-8k
```

本地 Ollama OpenAI-compatible：

```bash
LLM_PROVIDER=ollama
LLM_MOCK_MODE=false
LLM_REQUIRE_API_KEY=false
LLM_API_KEY=
LLM_BASE_URL=http://127.0.0.1:11434/v1
LLM_MODEL=qwen2.5-coder
LLM_AUTH_SCHEME=
```

如果某个服务使用非标准鉴权头，可改：

```bash
LLM_AUTH_HEADER=X-API-Key
LLM_AUTH_SCHEME=
```

## 大模型状态展示

前端顶部会显示当前大模型状态：

- `Mock 模式`：未调用真实 API，使用本地模拟审查结果。
- `API 已配置`：检测到真实 API 配置，但尚未执行连接测试。
- `API 调用成功`：点击“测试连接”后，后端成功调用大模型 API。
- `API 调用失败`：点击“测试连接”后，后端调用失败，页面会显示失败原因。

也可以直接访问：

```text
http://127.0.0.1:8010/api/llm/status
http://127.0.0.1:8010/api/llm/status?probe=true
```

## 安装与启动

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

如需替换为更重的本地向量模型和 Chroma，可额外安装：

```bash
pip install -r requirements-vector.txt
```

启动后访问：

- API 文档：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

## 使用 diff 文件进行 mock 演示

创建 `sample.diff`：

```diff
diff --git a/app/main.py b/app/main.py
--- a/app/main.py
+++ b/app/main.py
@@ -1,2 +1,4 @@
 import os
+password = "secret"
+eval(user_input)
 print("hello")
```

上传：

```bash
curl -X POST "http://127.0.0.1:8000/api/review/upload-diff" ^
  -F "file=@sample.diff"
```

返回内容包含 `task_id`、`stream_url` 和 `detail_url`：

```json
{
  "task_id": "任务 ID",
  "status": "queued",
  "stream_url": "/api/review/stream/任务 ID",
  "detail_url": "/api/review/tasks/任务 ID"
}
```

随后连接 SSE 查看执行过程：

```bash
curl -N "http://127.0.0.1:8000/api/review/stream/任务 ID"
```

SSE 会依次输出：

```text
planning
fetching_diff
parsing_diff
retrieving_rules
reviewing_code
self_checking
generating_report
final
```

任务完成后查询详情：

```bash
curl "http://127.0.0.1:8000/api/review/tasks/任务 ID"
```

详情中包含结构化 `issues`、步骤 `logs` 和 Markdown `report`。

## 数据存储

默认 SQLite 文件位于：

```text
backend/storage/code_review.db
```

上传文件、向量库和报告缓存目录预留在：

```text
backend/storage/
```

## 说明

当前 MVP 使用标准库实现轻量向量化检索 fallback，可在没有 `sentence-transformers` 或 `chromadb` 的环境下运行。后续可以把 `RuleRetriever` 替换为 Chroma/FAISS 实现，API 和 Agent 工作流不需要改变。
