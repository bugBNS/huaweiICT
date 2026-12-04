<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api } from '../api'
import type { Counterfactual } from '../types'

const result = ref<Counterfactual | null>(null)
const comment = ref('')
const reviewState = ref('')
const reviewError = ref('')

const labels: Record<string, string> = {
  KEEP: '保持', F_SLOW_75: '减速 75%', F_SLOW_50: '减速 50%', F_STOP: '停车',
  P_YIELD: '行人等待', DETOUR: '叉车绕行',
}

onMounted(async () => { result.value = await api.counterfactual() })

async function review(decision: 'confirm' | 'reject') {
  reviewError.value = ''
  if (decision === 'reject' && !comment.value.trim()) {
    reviewError.value = '驳回必须填写理由'
    return
  }
  try {
    await api.review('job_demo_001', decision, comment.value || '接受仿真建议')
    reviewState.value = decision === 'confirm' ? '已确认（写入复核记录）' : '已驳回（写入复核记录）'
  } catch (e) {
    reviewError.value = e instanceof Error ? e.message : '复核失败'
  }
}

function fmt(value: number | null | undefined, suffix = '') {
  return value === null || value === undefined ? '—' : `${value.toFixed(2)}${suffix}`
}
</script>

<template>
  <section>
    <div class="row" style="margin-bottom: 16px">
      <div>
        <h1>反事实策略对比</h1>
        <p class="small">同一初始状态下比较 KEEP / 减速 / 停车 / 等待 / 绕行；推荐需要人工确认。</p>
      </div>
      <span class="spacer" />
      <span class="tag simulation">仿真推演</span>
      <span class="tag review">人工复核</span>
    </div>

    <div v-if="result" class="grid cols-2" style="margin-bottom: 16px">
      <div class="card recommend">
        <div class="card-head"><h2>推荐策略</h2><span class="badge ok">仿真建议</span></div>
        <div class="kpi green">{{ result.recommended_strategy ? (labels[result.recommended_strategy] || result.recommended_strategy) : '无可行策略' }}</div>
        <p class="small">{{ result.explanation }}</p>
        <div class="row">
          <button class="btn primary" @click="review('confirm')">确认建议</button>
          <button class="btn danger" @click="review('reject')">驳回</button>
          <input v-model="comment" class="btn" style="flex:1; min-width: 180px" placeholder="驳回理由/复核备注" />
        </div>
        <p v-if="reviewState" class="small" style="color: var(--green)">{{ reviewState }}</p>
        <p v-if="reviewError" class="error small">{{ reviewError }}</p>
      </div>
      <div class="card">
        <div class="card-head"><h2>约束</h2><span class="badge warn">risk cap 0.45</span></div>
        <p class="small">
          硬约束优先：风险指数超过上限的策略不会进入推荐；无可行解时明确返回
          “无可行策略”，前端不自行挑一个。所有结果都标注“仿真建议，需人工确认”。
        </p>
      </div>
    </div>

    <div class="card">
      <div class="card-head"><h2>候选策略</h2><span class="small muted">{{ result?.outcomes.length || 0 }} 个策略</span></div>
      <table v-if="result" class="table">
        <thead><tr><th>策略</th><th>可行</th><th>风险指数</th><th>延误</th><th>绕路</th><th>说明</th></tr></thead>
        <tbody>
          <tr v-for="outcome in result.outcomes" :key="outcome.strategy_id" :style="{ opacity: outcome.feasible ? 1 : 0.45 }">
            <td>{{ labels[outcome.strategy_id] || outcome.strategy_id }}</td>
            <td><span class="badge" :class="outcome.feasible ? 'ok' : 'bad'">{{ outcome.feasible ? '可行' : '不可行' }}</span></td>
            <td>{{ fmt(outcome.scene_risk_index) }}</td>
            <td>{{ fmt(outcome.delay_s, ' s') }}</td>
            <td>{{ fmt(outcome.extra_path_m, ' m') }}</td>
            <td class="small muted">{{ outcome.infeasible_reason || (outcome.strategy_id === 'KEEP' ? '对照基线' : '—') }}</td>
          </tr>
        </tbody>
      </table>
      <div v-else class="empty">策略数据未返回</div>
    </div>
  </section>
</template>
