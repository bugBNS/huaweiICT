<script setup lang="ts">
import { onMounted, ref } from 'vue'
import RiskGrid from '../components/RiskGrid.vue'
import Warehouse3D from '../components/Warehouse3D.vue'
import { api } from '../api'
import type { RiskField, Scenario } from '../types'

const risk = ref<RiskField | null>(null)
const scenario = ref<Scenario | null>(null)

onMounted(async () => {
  risk.value = await api.risk()
  scenario.value = await api.scenario()
})

function fmt(value: number | null | undefined, suffix = '') {
  return value === null || value === undefined ? '不适用' : `${value.toFixed(2)}${suffix}`
}
</script>

<template>
  <section>
    <div class="row" style="margin-bottom: 16px">
      <div>
        <h1>风险推演</h1>
        <p class="small">风险网格来自仿真轨迹与风险规则，不把风险指数写成事故概率。</p>
      </div>
      <span class="spacer" />
      <span class="tag simulation">仿真推演</span>
    </div>

    <div v-if="risk" class="grid cols-4" style="margin-bottom: 16px">
      <div class="card"><div class="muted small">TTC</div><div class="kpi cyan">{{ fmt(risk.metrics.ttc_s, ' s') }}</div></div>
      <div class="card"><div class="muted small">PET</div><div class="kpi">{{ fmt(risk.metrics.pet_s, ' s') }}</div></div>
      <div class="card"><div class="muted small">最小间距</div><div class="kpi amber">{{ fmt(risk.metrics.min_clearance_m, ' m') }}</div></div>
      <div class="card"><div class="muted small">场景风险指数</div><div class="kpi red">{{ risk.metrics.scene_risk_index.toFixed(2) }}</div></div>
    </div>

    <div class="grid cols-2">
      <div class="card">
        <div class="card-head"><h2>地面风险热区</h2><span class="badge warn">risk-v0.1</span></div>
        <RiskGrid v-if="risk" :risk="risk" />
        <div v-else class="empty">风险数据未返回</div>
      </div>
      <div class="card">
        <div class="card-head"><h2>3D 风险图层</h2><span class="tag simulation">仿真推演</span></div>
        <Warehouse3D :scenario="scenario" :risk="risk" />
      </div>
    </div>

    <div class="card" style="margin-top: 16px">
      <div class="card-head"><h2>模型假设</h2><span class="small muted">参数快照随结果保存</span></div>
      <p class="small">
        叉车按矩形、行人按圆形近似；TTC 在无接近趋势时返回 null；PET 没有可靠冲突点时返回 null。
        风险指数是场景内归一化指标，用于比较策略，不是事故发生概率。
      </p>
    </div>
  </section>
</template>
