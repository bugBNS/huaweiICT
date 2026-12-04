# 端到端 Runbook（B-07 / B-08 / B-09）

## 本地（不依赖华为云）

```bash
python -m pip install -r services/api/requirements.txt
python -m uvicorn services.api.main:app --host 127.0.0.1 --port 8000
cd apps/web && npm install && npm run dev
```

默认数据库是 `sqlite:///./data/api.db`，API 首次启动会写入一个 `run_0042` 演示运行。
前端 Vite 代理 `/v1` 到 `127.0.0.1:8000`；后端不可用时自动落到 `src/mock.ts` 并显示“演示数据”。

## 测试

```bash
python -m pytest -q
python -m sim.batch_experiment --count 100 --out reports/e2e-experiment.json
```

当前覆盖：场景可复现、运动学、风险几何、策略排序、API 任务/结果/复核、S-01 schema。批量实验是 100 个合成场景，不是 500，也不是真实事故统计。

## RDS / Redis（云端）

1. RDS MySQL 8.0 建库 `zhixun`，执行 `infra/db/migrations/001_init.sql`；
2. 设置 `DATABASE_URL=mysql+pymysql://zhixun_app:<password>@<rds-private-ip>:3306/zhixun`；
3. Redis 设置 `REDIS_URL=redis://:<password>@<dcs-private-ip>:6379/0`；
4. API/Worker 只放在 ECS 内网，RDS/Redis 不开公网；
5. Worker 用 `services.worker.queue` 的 List 队列，`services.worker.main` 消费。

## ModelArts

A-08 镜像 `swr.cn-east-3.myhuaweicloud.com/zhixun/inference:0.1`，端口 8080，健康检查 `/health`。
ECS 通过 ModelArts 服务地址调用 `/predict`；API 侧只保存结果 URI，不在前端暴露 AK/SK。

## 证据

- RDS CRUD、Redis LPUSH/LPOP、OBS 上传下载、ECS 公网健康检查、ModelArts `/predict` 截图；
- 仓库不提交 AK/SK、模型权重、原始视频；
- 费用/清理见 `infra/huaweicloud/cost-and-cleanup.md`。

## 当前边界

- 云端 RDS/Redis/ModelArts 的联调需要账号权限和费用；本地只验证了 mock/SQLite 链路；
- 不能把 mock 结果写成真实云端证据。
