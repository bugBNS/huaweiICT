# 华为云证据链（S-02）

截图放到 `evidence/`，本文件只记路径和结果，**不要写 AK/SK/密码**。

## 账号与区域

| 项 | 填写 |
|---|---|
| 区域 | cn-east-3 华东-上海一 |
| 主账号实名 | 是 / 否 |
| 代金券 | 已绑定 / 无 |
| IAM 子用户 | zhixun-a / zhixun-b / zhixun-c |
| 截图 | `evidence/iam-users.png` |

## 网络

| 项 | 填写 |
|---|---|
| VPC | zhixun-vpc `192.168.0.0/16` |
| 子网 | zhixun-subnet `192.168.1.0/24` |
| 安全组 | zhixun-sg |
| 截图 | `evidence/vpc.png` |

## OBS

| 项 | 填写 |
|---|---|
| 桶名 | |
| 是否私有 | 是 |
| 测试对象 | `obs://<bucket>/ping.txt` |
| 截图 | `evidence/obs-put-get.png` |

## RDS

| 项 | 填写 |
|---|---|
| 引擎 | MySQL 8.0 |
| 内网地址 | （只写内网，不写密码） |
| 公网 | 未开启 |
| CRUD 截图 | `evidence/rds-crud.png` |

## Redis

| 项 | 填写 |
|---|---|
| 内网地址 | |
| 公网 | 未开启 |
| 入队出队截图 | `evidence/redis-queue.png` |

## ECS

| 项 | 填写 |
|---|---|
| 规格 / 镜像 | |
| 私有 IP | |
| EIP | 有 / 无（可解绑） |
| SSH 截图 | `evidence/ecs-ssh.png` |

## 码道

| 项 | 填写 |
|---|---|
| 项目名 | 智巡卫士 |
| B 的记录 | `evidence/codearts-b.png` |

## ModelArts

| 项 | 填写 |
|---|---|
| 状态 | 未申请 / 配额中 / 已开通 / W1 用 ECS 容器代替 |
| 说明 | |

## 2026-12-04 实测（cn-east-3）

| 资源 | 实测结果 |
|---|---|
| VPC / 子网 | `zhixun-vpc` / `zhixun-subnet`，`192.168.1.0/24` |
| ECS | `ecs-6d22`，1C1G，Ubuntu 22.04，EIP `60.204.175.190` |
| RDS | `zhixun-mysql`，内网 `192.168.1.112:3306`，库 `zhixun`，表 `analysis_jobs/run_results/reviews` |
| Redis | `zhixun-redis`，内网 `192.168.1.53:6379`，无密码；LPUSH/LPOP 成功 |
| OBS | `zhixun-dev-sunhaoran-2026`，`ping.txt` 上传/下载 200 |
| API | `http://60.204.175.190/v1/health` 200；创建任务/查询/复核写入 RDS |
| 前端 | `http://60.204.175.190/` 200，Nginx 反代 `/v1` |
| ModelArts | `service-a16c` 状态 RUNNING，镜像 `zhixun/inference:0.1`；公网地址从本地/ECS 访问超时，**未验证调用** |

说明：以上是 SDK/API 实测结果；控制台截图仍需补 `evidence/`。ModelArts 公网 endpoint 超时，不能写成“已调用成功”；需要在控制台确认公网访问/安全组或改用内网调用。

前端实测截图：`evidence/frontend-live.png`（总览，API 已连接）、`evidence/strategy-live.png`（策略对比）、`evidence/analysis-video-live.png`（视频检测回放）、`evidence/demo-video-live.png`（完整演示视频）。 

