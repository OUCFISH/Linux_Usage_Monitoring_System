# 环境初始化执行清单

## 1. 目标

为 `Usage_Monitoring_System` 创建独立运行环境，并完成后端、前端、`systemd` 部署前的基础准备。

## 2. 推荐基线

- Conda 环境名：`usage-monitoring`
- Python 版本：`3.10`
- 项目根目录：`/data/home/admin/Project/Usage_Monitoring_System`

说明：

- 本清单只包含环境初始化和联调前准备
- 暂不执行服务启动

## 3. 执行步骤

### 3.1 创建 Conda 环境

```bash
conda create -n usage-monitoring python=3.10 -y
```

### 3.2 激活环境

```bash
source /data/software/miniconda3/etc/profile.d/conda.sh
conda activate usage-monitoring
```

### 3.3 安装后端依赖

```bash
cd /data/home/admin/Project/Usage_Monitoring_System
pip install -r backend/requirements.txt
```

### 3.4 验证解释器和关键依赖

```bash
which python
python -V
python -c "import sys; print(sys.executable)"
python -c "import psutil; print(psutil.__file__)"
python -c "import fastapi, uvicorn; print('backend_deps_ok')"
```

验收结果：

- `python` 路径应指向 `.../envs/usage-monitoring/bin/python`
- `psutil` 不应报错
- 能打印 `backend_deps_ok`

### 3.5 准备后端环境变量

```bash
cd /data/home/admin/Project/Usage_Monitoring_System/backend
cp .env.example .env
```

需要检查并按实际情况修改：

- `HOST`
- `PORT`
- `POSTGRES_DSN`
- `REDIS_DSN`
- `COLLECT_INTERVAL_SECONDS`
- `ALERT_EVALUATE_INTERVAL_SECONDS`

### 3.6 安装前端依赖

```bash
cd /data/home/admin/Project/Usage_Monitoring_System/frontend
npm install
```

### 3.7 验证前端依赖

```bash
cd /data/home/admin/Project/Usage_Monitoring_System/frontend
npm run build
```

验收结果：

- 前端依赖安装成功
- `vite` 构建不报错

## 4. systemd 路径替换点

以下文件在真正部署前需要检查 `ExecStart` 是否明确指向新环境。

### 4.1 API 服务

文件：

- [usage-monitoring-api.service](/data/home/admin/Project/Usage_Monitoring_System/deploy/systemd/usage-monitoring-api.service)

建议目标路径：

```ini
WorkingDirectory=/opt/usage-monitoring
ExecStart=/data/software/miniconda3/envs/usage-monitoring/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --app-dir backend
EnvironmentFile=/opt/usage-monitoring/backend/.env
```

### 4.2 Collector 服务

文件：

- [usage-monitoring-collector.service](/data/home/admin/Project/Usage_Monitoring_System/deploy/systemd/usage-monitoring-collector.service)

建议目标路径：

```ini
WorkingDirectory=/opt/usage-monitoring/backend
ExecStart=/data/software/miniconda3/envs/usage-monitoring/bin/python -m collector.main
EnvironmentFile=/opt/usage-monitoring/backend/.env
```

### 4.3 Alert Engine 服务

文件：

- [usage-monitoring-alert-engine.service](/data/home/admin/Project/Usage_Monitoring_System/deploy/systemd/usage-monitoring-alert-engine.service)

建议目标路径：

```ini
WorkingDirectory=/opt/usage-monitoring/backend
ExecStart=/data/software/miniconda3/envs/usage-monitoring/bin/python -m alert_engine.main
EnvironmentFile=/opt/usage-monitoring/backend/.env
```

## 5. 联调顺序

环境初始化完成后，按以下顺序联调：

### 5.1 后端导入验证

```bash
cd /data/home/admin/Project/Usage_Monitoring_System
PYTHONPATH=backend python -c "from app.main import app; print(app.title)"
```

### 5.2 采集链路导入验证

```bash
cd /data/home/admin/Project/Usage_Monitoring_System
PYTHONPATH=backend python -c "from app.services.monitoring_runtime import runtime; print('runtime_import_ok')"
```

### 5.3 启动后端 API

```bash
cd /data/home/admin/Project/Usage_Monitoring_System
PYTHONPATH=backend uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 5.4 验证后端接口

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/v1/overview/realtime
curl http://127.0.0.1:8000/api/v1/users
curl http://127.0.0.1:8000/api/v1/processes
```

### 5.5 启动前端

```bash
cd /data/home/admin/Project/Usage_Monitoring_System/frontend
npm run dev -- --host 0.0.0.0 --port 5173
```

### 5.6 页面联调检查

需要检查：

- 总览页是否能显示真实 CPU、内存、进程数
- 用户页是否能显示真实用户列表
- API 未启动时页面是否出现错误提示
- 后端启动后页面是否能自动恢复展示

## 6. 最小验收标准

完成本清单后，应满足：

- 项目运行环境不再依赖 `prot`
- 新环境中 `psutil`、`fastapi`、`uvicorn` 可正常导入
- 前端依赖安装成功
- 后端可启动
- `/health` 接口可访问
- `/api/v1/overview/realtime` 可返回真实数据
- `/api/v1/users` 可返回真实用户聚合数据

## 7. 失败时优先排查项

### 7.1 `psutil` 导入失败

优先检查：

- 当前是否真的激活了 `usage-monitoring`
- `which python` 是否仍指向 `prot`
- 当前解释器是否仍是 GraalPy

### 7.2 `uvicorn` 启动失败

优先检查：

- 是否已安装 [backend/requirements.txt](/data/home/admin/Project/Usage_Monitoring_System/backend/requirements.txt)
- `PYTHONPATH=backend` 是否带上
- `.env` 是否存在

### 7.3 前端构建失败

优先检查：

- Node.js 版本是否过低
- `npm install` 是否完整执行
- API 地址配置是否需要通过 `VITE_API_BASE_URL` 覆盖

