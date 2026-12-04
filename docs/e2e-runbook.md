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
python -m sim.batch_experiment --count 500 --out reports/e2e-experiment.json
```

当前覆盖：场景可复现、运动学、风险几何、策略排序、API 任务/结果/复核、S-01 schema。批量实验是 500 个合成场景，不是真实事故统计。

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

## 2026-12-04 云端实测

- ECS `ecs-6d22`（Ubuntu 22.04，1C1G）已运行 `zhixun-api` systemd 服务 + Nginx；
- 前端：`http://60.204.175.190/`；
- 视频检测回放：`http://60.204.175.190/media/zhixun_sample_annotated.mp4`（SDG 视频 + YOLO11n + IoU，见 `reports/annotated_video.md`）；
- 完整演示视频：`http://60.204.175.190/media/zhixun_demo_full.mp4`（24 s，见 `reports/full-demo-video.md`）；
- API：`http://60.204.175.190/v1/health`；
- RDS MySQL `zhixun` 已建表，创建任务/复核写入成功；
- Redis LPUSH/LPOP 成功；
- OBS `ping.txt` 上传/下载 200；
- ModelArts `service-a16c` 状态 RUNNING，但公网 endpoint 从本地/ECS 访问超时，**未验证 `/predict`**。

## 当前边界

- 云端 RDS/Redis 已实测；ModelArts 公网调用仍未验证；
- API 当前返回确定性 demo run，不是实时视频推理结果；
- 不能把 mock 结果写成真实云端证据。
