# B-07 API

```bash
python -m pip install -r services/api/requirements.txt
python -m uvicorn services.api.main:app --host 0.0.0.0 --port 8000
```

默认 `DATABASE_URL=sqlite:///./data/api.db`；ECS 上设置 MySQL：
`mysql+pymysql://zhixun_app:<password>@<rds-private-ip>:3306/zhixun`。

接口：`/v1/jobs`、`/v1/jobs/{id}`、`/v1/runs/{run_id}/tracks|predictions|risk|counterfactuals`、
`/v1/jobs/{id}/reviews`、`/v1/obs/presign`、`/v1/experiments`。字段遵循 S-01；非法请求 4xx。

当前 `POST /v1/jobs` 走确定性 demo pipeline；真实 OBS/ModelArts 接入见 `docs/e2e-runbook.md`。
