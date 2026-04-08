# 环境初始化方案文档

## 1. 文档目的

本文档用于指导 `Usage_Monitoring_System` 项目的运行环境初始化，解决当前默认 `python3` 环境不适合本项目的问题，并为后续开发、联调、部署提供统一的环境基线。

本文档聚焦以下目标：

- 为项目建立独立、稳定、可维护的 Python 运行环境
- 避免污染现有业务环境
- 为 `FastAPI`、采集器、告警引擎提供一致的解释器和依赖来源
- 为后续 `systemd` 部署提供明确的路径约束

## 2. 当前环境现状

根据当前机器检查结果：

- 当前默认 `python3` 路径为：`/data/software/miniconda3/envs/prot/bin/python3`
- 该解释器为：`GraalPy / GraalVM Python 3.10`
- 当前环境下 `psutil` 导入失败，错误表现为本地扩展模块 `_psutil_linux` 无法正常加载
- 系统 Python `/usr/bin/python3` 可用，但尚未安装 `psutil`

结论：

- 当前默认 `prot` 环境不适合作为本项目的长期运行环境
- 不建议在 `prot` 环境中直接修补或追加本项目全部依赖
- 应为本项目创建独立运行环境

## 3. 环境建设原则

### 3.1 独立性

本项目必须使用独立环境，不与其他项目或现有业务环境混用。

### 3.2 稳定性

必须使用标准 `CPython`，避免使用 GraalPy 这类对 C 扩展兼容性不稳定的解释器作为生产运行环境。

### 3.3 可复现性

所有依赖应通过项目内文件统一管理，避免“手工安装了什么自己也说不清”的状态。

### 3.4 可部署性

部署配置和 `systemd` 必须显式指定本项目环境中的解释器路径，不能依赖 shell 默认环境。

## 4. 推荐方案

## 4.1 总体结论

建议新建一个专用于本项目的 conda 环境，名称建议为：

- `usage-monitoring`

建议使用：

- Python `3.10` 或 `3.11`
- 标准 `CPython`

推荐优先级：

1. 新建独立 conda 环境
2. 在该环境中安装后端依赖
3. 固定 `systemd` 使用该环境中的解释器
4. 前端使用独立 Node.js 依赖管理

## 4.2 不推荐方案

不建议直接在 `prot` 环境中继续安装或修复本项目依赖，原因如下：

- `prot` 当前解释器为 GraalPy，不是标准 CPython
- `psutil` 已表现出兼容性问题
- 后续项目还会继续引入多个 Python 依赖
- 混用环境会增加后期维护和排障成本
- 可能影响现有依赖该环境的其他项目

## 5. 推荐环境结构

建议采用如下结构：

### 5.1 Python 环境

- 环境类型：Conda
- 环境名称：`usage-monitoring`
- Python 版本：`3.10` 或 `3.11`

### 5.2 前端环境

- 使用系统已有 Node.js 或单独安装的 Node.js
- 前端依赖由 [package.json](/data/home/admin/Project/Usage_Monitoring_System/frontend/package.json) 管理

### 5.3 项目目录中的关键依赖文件

- 后端依赖文件：[backend/requirements.txt](/data/home/admin/Project/Usage_Monitoring_System/backend/requirements.txt)
- 后端环境示例：[backend/.env.example](/data/home/admin/Project/Usage_Monitoring_System/backend/.env.example)
- 部署模板目录：[deploy/systemd](/data/home/admin/Project/Usage_Monitoring_System/deploy/systemd)

## 6. 环境初始化实施步骤

以下为推荐的初始化流程。

### 6.1 第一步：创建独立 conda 环境

目标：

- 建立项目专用 Python 运行环境

建议：

- 环境名称固定为 `usage-monitoring`
- Python 版本固定为 `3.10` 或 `3.11`

说明：

- 如果服务器已有多个 Python 项目，统一按“项目一个环境”的原则管理

### 6.2 第二步：激活环境并安装后端依赖

目标：

- 将后端运行所需依赖全部安装到专用环境中

依赖来源：

- [backend/requirements.txt](/data/home/admin/Project/Usage_Monitoring_System/backend/requirements.txt)

安装后应至少满足以下模块可导入：

- `fastapi`
- `uvicorn`
- `psutil`
- `pydantic`
- `pydantic-settings`
- `sqlalchemy`
- `redis`

### 6.3 第三步：准备后端环境变量文件

目标：

- 提供本地开发和部署的一致配置入口

建议操作：

- 基于 [backend/.env.example](/data/home/admin/Project/Usage_Monitoring_System/backend/.env.example) 生成 `.env`

至少确认以下配置：

- API 监听地址和端口
- Redis 地址
- PostgreSQL 地址
- 采集周期
- 告警评估周期

### 6.4 第四步：验证解释器与关键依赖

目标：

- 确认当前解释器和关键依赖来自新环境，而不是旧环境

需要验证的要点：

- `python` 或 `python3` 路径应指向 `usage-monitoring` 环境
- `psutil` 能正常导入
- `fastapi` 能正常导入
- `uvicorn` 能正常导入

这一阶段建议先只做导入验证，不启动项目服务。

### 6.5 第五步：前端依赖初始化

目标：

- 准备前端开发环境

依赖来源：

- [frontend/package.json](/data/home/admin/Project/Usage_Monitoring_System/frontend/package.json)

说明：

- 前端依赖独立于 Python 环境管理
- Node.js 版本建议尽量使用现代 LTS 版本

## 7. systemd 调整方案

当前部署模板已经按模块方式组织，但在真正部署前，需要将解释器路径固定为新环境中的可执行文件。

### 7.1 API 服务

文件：

- [usage-monitoring-api.service](/data/home/admin/Project/Usage_Monitoring_System/deploy/systemd/usage-monitoring-api.service)

调整原则：

- `ExecStart` 中的 `uvicorn` 必须来自 `usage-monitoring` 环境
- `WorkingDirectory` 保持与项目部署目录一致

### 7.2 Collector 服务

文件：

- [usage-monitoring-collector.service](/data/home/admin/Project/Usage_Monitoring_System/deploy/systemd/usage-monitoring-collector.service)

调整原则：

- `ExecStart` 中的 `python` 必须来自 `usage-monitoring` 环境
- 使用模块方式运行 `collector.main`

### 7.3 Alert Engine 服务

文件：

- [usage-monitoring-alert-engine.service](/data/home/admin/Project/Usage_Monitoring_System/deploy/systemd/usage-monitoring-alert-engine.service)

调整原则：

- `ExecStart` 中的 `python` 必须来自 `usage-monitoring` 环境
- 使用模块方式运行 `alert_engine.main`

### 7.4 总体要求

- 所有 `systemd` 服务都必须明确指定解释器路径
- 不能依赖 `source activate` 这类交互式 shell 行为
- 不能依赖当前登录用户的默认 `PATH`

## 8. 开发环境与部署环境建议

### 8.1 开发环境建议

- 使用 `usage-monitoring` conda 环境
- 在项目目录中通过 `.env` 控制开发参数
- API 和前端本地联调时分别启动

### 8.2 部署环境建议

- 使用同样的 `usage-monitoring` 环境
- 使用 `systemd` 管理 API、collector、alert-engine
- 使用 `nginx` 托管前端构建产物并反代 API

### 8.3 版本一致性要求

- 开发环境和部署环境的 Python 主版本应一致
- `backend/requirements.txt` 应作为唯一的 Python 依赖入口

## 9. 风险控制建议

### 9.1 避免误用旧环境

风险：

- 启动命令误走 `prot` 环境，导致 `psutil` 再次异常

控制措施：

- 明确记录解释器绝对路径
- 所有部署脚本和服务文件写死路径

### 9.2 避免环境漂移

风险：

- 手工安装依赖后环境状态不可复现

控制措施：

- 统一从 [backend/requirements.txt](/data/home/admin/Project/Usage_Monitoring_System/backend/requirements.txt) 安装
- 新增依赖后及时回写依赖文件

### 9.3 避免混入其他项目依赖

风险：

- 其他项目共用环境导致依赖冲突

控制措施：

- 严格一项目一环境

## 10. 建议的执行顺序

推荐按以下顺序实施：

1. 创建 `usage-monitoring` conda 环境
2. 安装 [backend/requirements.txt](/data/home/admin/Project/Usage_Monitoring_System/backend/requirements.txt) 中的依赖
3. 基于 [backend/.env.example](/data/home/admin/Project/Usage_Monitoring_System/backend/.env.example) 生成 `.env`
4. 验证 `psutil`、`fastapi`、`uvicorn` 导入是否正常
5. 安装前端依赖
6. 修改 `systemd` 中解释器路径
7. 再进入项目启动与联调阶段

## 11. 初始化完成后的验收标准

环境初始化完成后，应满足以下条件：

- 项目使用独立 conda 环境运行
- 当前解释器为标准 CPython，而不是 GraalPy
- `psutil` 可以正常导入
- `fastapi` 和 `uvicorn` 可以正常导入
- `systemd` 服务文件中的解释器路径已明确指向新环境
- 前端依赖能够正常安装

## 12. 后续衔接建议

完成环境初始化后，建议立即进入以下步骤：

1. 启动后端 API 服务并验证 `/health`
2. 触发一次实时采集，确认整机、用户、进程 API 可返回真实数据
3. 启动前端并联调总览页、用户页
4. 再继续完成 V1 第一批剩余页面和接口

## 13. 最终结论

本项目应采用独立 `conda` 环境方案，不应继续使用当前 `prot` GraalPy 环境。

推荐基线为：

- 独立环境名：`usage-monitoring`
- Python：标准 `CPython 3.10/3.11`
- 后端依赖统一从 [backend/requirements.txt](/data/home/admin/Project/Usage_Monitoring_System/backend/requirements.txt) 安装
- 部署时所有服务显式指定该环境中的解释器路径

该方案能够最大限度降低环境兼容性风险，并为后续开发和部署提供稳定基础。

