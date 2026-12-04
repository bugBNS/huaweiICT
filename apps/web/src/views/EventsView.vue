<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api } from '../api'

const experiments = ref<any>(null)
const demoVideo = '/media/zhixun_demo_full.mp4?v=3'

onMounted(async () => { experiments.value = await api.experiments() })

const events = [
  { id: 'EV-0042', title: '主通道人车交叉', state: '待复核', risk: '0.91', strategy: 'F_SLOW_50' },
  { id: 'EV-0041', title: '货架出口行人横穿', state: '已确认', risk: '0.42', strategy: 'P_YIELD' },
  { id: 'EV-0040', title: '叉车会车', state: '已驳回', risk: '0.31', strategy: 'KEEP' },
]
</script>

<template>
  <section>
    <div class="row" style="margin-bottom: 16px">
      <div>
        <h1>事件与实验</h1>
        <p class="small">事件复核 + 实验指标；演示数据与真实算法输出分开标注。</p>
      </div>
      <span class="spacer" />
      <span class="badge mock">演示数据</span>
    </div>

    <div class="grid cols-2">
      <div class="card">
        <div class="card-head"><h2>事件列表</h2><span class="tag review">人工复核</span></div>
        <table class="table">
          <thead><tr><th>事件</th><th>场景</th><th>风险</th><th>策略</th><th>状态</th></tr></thead>
          <tbody>
            <tr v-for="event in events" :key="event.id">
              <td class="mono small">{{ event.id }}</td>
              <td>{{ event.title }}</td>
              <td>{{ event.risk }}</td>
              <td>{{ event.strategy }}</td>
              <td><span class="badge" :class="event.state === '已确认' ? 'ok' : event.state === '已驳回' ? 'bad' : 'warn'">{{ event.state }}</span></td>
            </tr>
          </tbody>
        </table>
        <p class="small" style="margin-top: 12px">
          复核确认/驳回会写 RDS；当前演示页展示的是样例记录，不把 mock 记录当真实运维事件。
        </p>
      </div>

      <div class="card">
        <div class="card-head"><h2>实验指标</h2><span class="badge warn">单 run smoke</span></div>
        <div class="grid cols-2">
          <div class="card"><div class="muted small">ADE</div><div class="kpi cyan">{{ experiments?.metrics?.ade_m ?? '—' }} m</div></div>
          <div class="card"><div class="muted small">FDE</div><div class="kpi cyan">{{ experiments?.metrics?.fde_m ?? '—' }} m</div></div>
          <div class="card"><div class="muted small">风险降低</div><div class="kpi green">{{ experiments?.risk_reduction == null ? '未验证' : (experiments.risk_reduction * 100).toFixed(0) + '%' }}</div></div>
          <div class="card"><div class="muted small">场景数</div><div class="kpi amber">{{ experiments?.metrics?.scenario_count ?? '—' }}</div></div>
        </div>
        <p class="small" style="margin-top: 12px">{{ experiments?.note }}</p>
      </div>
    </div>

    <div class="card" style="margin-top: 16px">
      <div class="card-head"><h2>完整演示视频</h2><span class="tag simulation">仿真推演</span></div>
      <video class="video-player" controls preload="metadata" :src="demoVideo">
        浏览器不支持视频播放。
      </video>
      <p class="small" style="margin-top: 10px">
        25 秒完整链路：真实 SDG 视频检测/跟踪/历史轨迹/2 秒预测/风险 HUD/策略建议 + 总览/策略页/视频页截图。
      </p>
    </div>

    <div class="card" style="margin-top: 16px">
      <div class="card-head"><h2>演示脚本（3–5 分钟）</h2><span class="tag simulation">仿真推演</span></div>
      <ol class="small" style="line-height: 1.9; color: var(--muted)">
        <li>总览：说明这是仓储叉车—行人混行场景，风险指数不是事故概率。</li>
        <li>视频分析：选样例视频 → 创建任务 → 查看轨迹与预测分支。</li>
        <li>风险推演：展示 1 m 风险网格、TTC/间距和场景风险指数。</li>
        <li>策略对比：比较 KEEP / 减速 / 停车 / 等待 / 绕行，说明推荐需人工确认。</li>
        <li>人工复核：确认或驳回，强调不向真实设备发控制命令。</li>
      </ol>
    </div>
  </section>
</template>
