# Backend

后端目录包含以下模块：

- `app/` FastAPI 应用代码
- `collector/` 主机、用户、进程数据采集
- `alert_engine/` 告警判定逻辑
- `tests/` 测试目录

## 本地开发

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --app-dir backend
```

