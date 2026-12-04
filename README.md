# 智巡卫士 2.0

仓库骨架与 S-01 契约已放在 `schemas/`、`samples/`、`docs/api-contract.md`。

## 代码模块

| 目录 | 负责 | 内容 |
|---|---|---|
| `ml/` | A | 数据、检测、跟踪、标定、CV/CA 预测、A-06/A-07 脚手架 |
| `services/inference/` | A | A-08 ModelArts / 本地推理服务 |
| `sim/` | B | B-02 场景、B-03 动力学、B-04 风险、B-05 策略、B-06 排序、B-09 批量实验 |
| `services/api/`、`services/worker/` | B | B-07 FastAPI + SQLite/MySQL + Redis 队列 |
| `apps/web/` | C | C-02~C-08 Vue 3 + Vite + Three.js 工作台 |
| `docs/`、`reports/` | 全员 | 契约、运行手册、实验记录 |

```powershell
python -m pip install -r requirements.txt
python -m pip install -r services/api/requirements.txt
python -m pytest -q
cd apps/web; npm install; npm run build
```

---

# 智巡卫士 2.0｜三人 Issue 重构包

> 给三个人各一份，不要混着看：
> **A 读 `A_算法负责人_Issues.md`；B 读 `B_后端云负责人_Issues.md`；C 读 `C_前端产品负责人_Issues.md`。**
> 开工前先一起读 `00_开工前准备.md`，按里面的 6 件事和仓库结构把架子搭起来。

## 文件说明

| 文件 | 给谁 | 内容 |
|---|---|---|
| `00_开工前准备.md` | 三人一起（Day0 看一次） | 一页 30 分钟清单：B 先交 S-01/S-02；A/C 首日任务；GitHub 先传什么 |
| `A_算法负责人_Issues.md` | A | S-03 + A-01~A-08：数据、检测、跟踪、标定、预测、ModelArts 推理 |
| `B_后端云负责人_Issues.md` | B | S-01/S-02 + B-02~B-09：契约、云基座、场景、运动学、风险、策略、API、部署、500 场景 |
| `C_前端产品负责人_Issues.md` | C | C-01~C-08：流程、Vue、3D、视频任务、轨迹、风险场、策略对比、演示 |
| `03_跨人依赖图.drawio` | 三人一起 | 两页：**第1页简版**（3 人框 + 4 条跨人方向箭头 + 谁等谁清单）；**第2页详版**（Issue 级 19 条跨人依赖） |
| `01_三人Issue重构_总表.md` | 队长/指导老师 | 27 条 Issue 的完整总表，便于统一口径 |

## 怎么打开 drawio

1. 浏览器打开 <https://app.diagrams.net> → Open Existing Diagram → 选 `03_跨人依赖图.drawio`；
2. 或 VS Code 装 **Draw.io Integration** 扩展，直接双击；
3. 或 draw.io Desktop。

第 1 页只有 4 条跨人方向箭头（B→A、A→B、A→C、B→C），下面一张“谁等谁”清单；第 2 页才是 Issue 级 19 条跨人箭头。两张图都**不画同人内部箭头**。

第 2 页颜色含义：红色 = 关键路径；橙色 = 感知路径；紫色 = 云资格路径；橙色虚线 = P1。

- 节点里的 `[码道] [OBS] [RDS] [Redis] [ModelArts]` = 该 Issue 要用的华为云服务；
- 同一水平带 ≈ 同一波次，可并行；预览图：`03_跨人依赖图_预览.png`（简版）、`03_跨人依赖图_详版预览.png`（详版）。

## 跨人依赖一句话（和 drawio 一致）

- **A 等 B**：A-02 等 S-01；A-08 等 S-02；A-06（P1）等 B-02。
- **B 等 A**：B-04 等 A-04/A-05；B-08 等 A-08；B-09 等 A-03/A-05/A-08。
- **C 等 A**：C-05 等 A-03/A-05；C-08 等 S-03。
- **C 等 B**：C-02 等 S-01；C-03 等 B-02；C-04 等 B-07；C-06 等 B-04；C-07 等 B-05/B-06/B-07；C-08 等 B-09。
- **没有别的跨人依赖**；同一个人内部的顺序见各自文件。

## 三周波次

| 波次 | A | B | C |
|---|---|---|---|
| W1 | S-03、A-01、A-02 smoke | S-01、S-02、B-02 | C-01、C-02 |
| W2 | A-02、A-03、A-04、A-05 | B-03、B-04、B-07 mock | C-03、C-04 |
| W3 | A-08（A-06/A-07 P1 可选） | B-05、B-06、B-07 真接、B-08 | C-05、C-06、C-07 |
| W4 | 实验报告 | B-09 500 场景、证据链 | C-08 演示/录屏 |

## GitHub Issue 模板

```markdown
## 目标
## 用什么实现
## 华为云关系（服务/用途/证据）
## 交付物
## 验收标准
## 依赖 / 并行
```

标题：`[A-02][P0] RTMDet 人员/叉车检测基线`；依赖只写 `blocked by #别人的Issue`，不要写自己的上一步。

## 最该先改的三处

1. **S-02 资格线前置**：码道、RDS、Redis、部署、开源全部 W1 启动；删掉“Redis 可选/数据库任务表替代”“CodeArts Agent 最后接”。
2. **P1 全部可砍**：Hetero-GRU、不确定性、CVaR 不阻塞 MVP；W2 结束 P0 没闭环就砍。
3. **B-09 500 场景跑批**：这是“反事实有价值”的国奖硬证据；时间不够可降到 200，但 Pareto/消融不能省。
