<script setup lang="ts">
import { onMounted, ref } from 'vue'
import Warehouse3D from '../components/Warehouse3D.vue'
import { api } from '../api'
import type { DashboardSummary, RiskField, Scenario, TrackSequence } from '../types'

const summary = ref<DashboardSummary | null>(null)
const scenario = ref<Scenario | null>(null)
const tracks = ref<TrackSequence | null>(null)
const risk = ref<RiskField | null>(null)

onMounted(async () => {
  summary.value = await api.summary()
  scenario.value = await api.scenario()
  tracks.value = await api.tracks()
  risk.value = await api.risk()
})
</script>

<template>
  <section>
    <div class="row" style="margin-bottom: 16px">
      <div>
        <h1>风险推演总览</h1>
        <p class="small">场景 {{ summary?.scenario_id || '—' }} · 运行 {{ summary?.run_id || '—' }}</p>
      </div>
      <span class="spacer" />
      <span class="badge mock">演示数据 / 仿真结果</span>
    </div>

    <div class="grid cols-4" style="margin-bottom: 16px">
      <div class="card">
        <div class="muted small">场景风险指数</div>
        <div class="kpi red">{{ summary?.risk_index?.toFixed(2) ?? '—' }}</div>
        <div class="small muted">风险指数，非事故发生概率</div>
      </div>
      <div class="card">
        <div class="muted small">推荐策略</div>
        <div class="kpi amber">{{ summary?.recommended_strategy || '无可行策略' }}</div>
        <div class="small muted">仿真建议，需人工确认</div>
      </div>
      <div class="card">
        <div class="muted small">跟踪对象</div>
        <div class="kpi cyan">{{ summary?.n_tracks ?? '—' }}</div>
        <div class="small muted">person + forklift</div>
      </div>
      <div class="card">
        <div class="muted small">风险网格</div>
        <div class="kpi green">{{ summary?.n_risk_cells ?? '—' }}</div>
        <div class="small muted">1 m × 1 m 地面网格</div>
      </div>
    </div>

    <div class="grid cols-2">
      <div class="card">
        <div class="card-head">
          <h2>仓库数字孪生</h2>
          <span class="tag simulation">仿真推演</span>
        </div>
        <Warehouse3D :scenario="scenario" :tracks="tracks" :risk="risk" />
      </div>
      <div class="card">
        <div class="card-head"><h2>链路状态</h2><span class="badge ok">API / 模拟</span></div>
        <table class="table">
          <tbody>
            <tr><td>视频/场景</td><td>aisle_cross_0042</td><td><span class="tag detection">检测事实</span></td></tr>
            <tr><td>轨迹</td><td>2 条 GROUND_METRIC</td><td><span class="tag detection">检测事实</span></td></tr>
            <tr><td>预测</td><td>CV baseline / 1 branch</td><td><span class="tag prediction">模型预测</span></td></tr>
            <tr><td>风险</td><td>risk-v0.1</td><td><span class="tag simulation">仿真推演</span></td></tr>
            <tr><td>策略</td><td>6 个候选，1 个推荐</td><td><span class="tag simulation">仿真推演</span></td></tr>
            <tr><td>复核</td><td>待人工确认</td><td><span class="tag review">人工复核</span></td></tr>
          </tbody>
        </table>
        <p class="small" style="margin-top: 14px">
          本页展示的是仿真数据；风险指数、延误和策略结果不能写成真实事故率。
        </p>
      </div>
    </div>
  </section>
</template>
