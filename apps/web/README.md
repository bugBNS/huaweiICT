# 智巡卫士 Web（C-02~C-08）

Vue 3 + Vite + TypeScript + Three.js。

```bash
npm install
npm run dev      # http://127.0.0.1:5173，/v1 代理到 8000
npm run build    # dist/
```

后端启动见 `docs/e2e-runbook.md`。后端不可用时页面自动使用 `src/mock.ts`，并显示“演示数据”。

页面：总览、视频分析、风险推演、策略对比、事件与实验。3D 场景由 `MapScenario` 驱动；风险网格由 `RiskField.grid` 驱动；策略表由 `CounterfactualResult.outcomes` 驱动。
