# TypeScript / JavaScript 代码规范

TypeScript 代码应优先使用明确类型，避免滥用 `any`。异步调用需要处理 rejected promise，并给用户或调用方返回可理解的错误。

前端和 Node 服务都不应在日志中打印密码、Token、Cookie 或 Authorization header。接口调用需要处理超时、取消、重试和错误状态码。
