# B-09 Worker

```bash
REDIS_URL=redis://:<password>@<dcs-private-ip>:6379/0 \
DATABASE_URL=mysql+pymysql://... \
python -m services.worker.main
```

队列 key：`zhixun:analysis:queue`（Redis List）。Worker 当前执行确定性 demo pipeline；接入真实
OBS/ModelArts 时，把 `services/worker/pipeline.py` 中的 demo 替换为“下载/推理/风险/策略/写回”链路。

云端 RDS/Redis 联调尚未在本仓库留下证据；不要把 mock 运行写成真实云端结果。
