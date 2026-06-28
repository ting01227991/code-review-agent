# CodeReview Agent Frontend

React + Vite + TypeScript 前端，连接 FastAPI 后端完成代码审查演示。

## 环境变量

默认后端地址是：

```text
http://127.0.0.1:8010
```

如需修改，创建 `.env.local`：

```bash
VITE_API_BASE_URL=http://127.0.0.1:8010
```

## 启动

```bash
cd frontend
npm install
npm run dev
```

访问：

```text
http://127.0.0.1:5173
```

## 构建与测试

```bash
npm test
npm run build
```
