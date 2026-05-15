---
alwaysApply: true
---
# 项目规则（仅当前 Django 项目生效）
## 技术栈锁定
- Python==3.11.9
- Django==4.2.16
- mysqlclient==2.2.4
- mcp==1.27.0

## MCP 服务（必须用这些版本）
- Excel MCP：excel-mcp-server==0.1.7（读写 xlsx）
- 联网搜索 MCP：mcp-server-tavily==0.3.3（查资料）
- 网页精读 MCP：mcp-server-fetch==0.2.2（读详情）

## Django 开发规范
- 应用拆分：按功能分 app（users、goods、orders）
- 数据库：使用 ORM，禁止原生 SQL 拼接
- 接口：优先 Django REST Framework，返回 JSON
- 环境：使用 .env 文件管理密钥，不硬编码

## MCP 调用要求
- 在 Django 中调用 MCP 必须用**异步方式**
- 提供完整的 `requirements.txt` 和配置示例
- 所有 MCP 操作必须有**异常处理**