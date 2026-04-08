# Architecture Notes

## 组件

- `frontend`：控制台 UI
- `backend/app`：REST API
- `backend/collector`：系统与用户指标采集
- `backend/alert_engine`：告警规则计算

## 下一步

- 接入 PostgreSQL 与 Redis
- 引入 SQLAlchemy 模型和 Alembic
- 将采集结果写入缓存与历史表
- 将前端占位数据替换为真实 API 请求

