# CodeReview Agent Frontend

React + Vite + TypeScript 前端，连接 FastAPI 后端完成代码审查演示。

页面顶部会展示大模型状态：

- `Mock 模式`：当前使用后端模拟审查。
- `API 已配置`：已读取 API 配置，但未测试连接。
- `API 调用成功`：点击“测试连接”后真实调用成功。
- `API 调用失败`：点击“测试连接”后真实调用失败。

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
