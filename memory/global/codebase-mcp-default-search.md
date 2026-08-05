---
id: __REDACTED__
revision: 1
created_at: "__REDACTED__"
updated_at: "__REDACTED__"
name: codebase-mcp-default-search
title: 默认使用 codebase MCP 搜索代码
description: 所有项目中搜索代码默认优先使用 codebase-memory-mcp（search_code / search_graph），而非普通 grep
metadata:
  type: feedback
  scope: global
---

codebase-memory-mcp 是默认代码索引器（全局生效，适用于所有项目）。

**Why:** 用户明确要求把 codebase MCP 作为默认代码搜索入口；它基于知识图谱（函数/类/路由/调用边），比普通文本 grep 更懂代码结构，结果按结构重要性排序。

**How to apply:** 在任何项目中，凡是查找代码定义、实现、调用关系或按模式搜索代码时，优先调用 `mcp__codebase-memory-mcp__search_code` / `mcp__codebase-memory-mcp__search_graph`（必要时配合 `trace_path` / `get_code_snippet` / `query_graph` / `get_architecture`）。仅当 MCP 不可用、索引未覆盖或需要精确文本匹配时，才退回 `grep`/`glob` 等普通工具。
