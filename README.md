# Usage Monitoring System

服务器资源监管 Web 系统项目骨架。

## 目录结构

- `backend/` FastAPI 后端、采集器、告警引擎
- `frontend/` React 前端
- `deploy/` Nginx 与 systemd 部署模板
- `docs/` 设计与补充文档
- `requirements.md` 需求文档

## 当前状态

当前仓库已完成项目初始化骨架，包含：

- 后端 API 入口与路由骨架
- 采集器与告警引擎入口
- 前端页面、布局与接口封装骨架
- 部署配置模板

## 建议启动顺序

1. 完善后端采集与聚合逻辑
2. 实现前端总览与用户列表页面数据联调
3. 接入 PostgreSQL、Redis 与定时任务
4. 接入告警规则和 cgroup 配额读取

