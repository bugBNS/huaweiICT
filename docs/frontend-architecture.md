# 前端架构（C-02）

- Vue 3 + Vite + TypeScript；
- `apps/web/src/views/`：总览、视频分析、风险推演、策略对比、事件与实验；
- `components/Warehouse3D.vue`：Three.js 原生几何，场景 JSON 驱动；货架、行人、叉车、历史轨迹、预测分支、风险热区；
- `components/RiskGrid.vue`：1 m 风险网格 2D 热图；
- `api.ts`：优先请求 `/v1`，失败时落到 `mock.ts`；页面显示“演示数据”；
- 坐标统一从场景/轨迹读取 `GROUND_METRIC`；不在前端伪造算法结果。

构建：

```bash
cd apps/web
npm install
npm run build
```

部署：ECS + Nginx 托管 `dist/`，`/v1` 反代到 API；或 OBS 静态网站 + 后端 API。

边界：3D 是简化数字孪生，不追求写实；风险指数不是事故概率。
