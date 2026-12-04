<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import Warehouse3D from '../components/Warehouse3D.vue'
import { api } from '../api'
import type { Job, PredictionBundle, Scenario, TrackSequence } from '../types'

const scenario = ref<Scenario | null>(null)
const tracks = ref<TrackSequence | null>(null)
const predictions = ref<PredictionBundle | null>(null)
const job = ref<Job | null>(null)
const videoName = ref('demo_cross.mp4')
const timeline = ref(0)
const busy = ref(false)
const error = ref('')
const videoSrc = '/media/zhixun_sample_annotated.mp4?v=2'

const maxFrame = computed(() => Math.max(0, (tracks.value?.tracks[0]?.points.length || 1) - 1))
const statusText = computed(() => ({
  queued: '队列中', running: '分析中', succeeded: '已完成', failed: '失败', paused: '暂停',
}[job.value?.status || ''] || '未分析'))

onMounted(async () => {
  scenario.value = await api.scenario()
  tracks.value = await api.tracks()
  predictions.value = await api.predictions()
})

async function startAnalysis() {
  busy.value = true
  error.value = ''
  try {
    job.value = await api.createJob(`mock://videos/${videoName.value}`)
    timeline.value = 0
  } catch (e) {
    error.value = e instanceof Error ? e.message : '创建任务失败'
  } finally {
    busy.value = false
  }
}

function onFile(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (file) videoName.value = file.name
}
</script>

<template>
  <section>
    <div class="row" style="margin-bottom: 16px">
      <div>
        <h1>视频分析</h1>
        <p class="small">选择样例视频，创建分析任务；时间轴与轨迹同源。</p>
      </div>
      <span class="spacer" />
      <span class="badge mock">演示上传，不传真实视频</span>
    </div>

    <div class="grid cols-2">
      <div class="card">
        <div class="card-head"><h2>任务</h2><span class="badge" :class="job?.status === 'succeeded' ? 'ok' : 'warn'">{{ statusText }}</span></div>
        <div class="row">
          <input type="file" accept="video/*" @change="onFile" />
          <span class="small muted">{{ videoName }}</span>
        </div>
        <div class="row" style="margin-top: 14px">
          <button class="btn primary" :disabled="busy" @click="startAnalysis">
            {{ busy ? '创建中…' : '创建分析任务' }}
          </button>
          <span v-if="job" class="small muted">job_id: {{ job.job_id }}</span>
        </div>
        <p v-if="error" class="error" style="margin-top: 12px">{{ error }}</p>
        <p v-else class="small" style="margin-top: 12px">
          OBS 预签名直传在生产环境启用；当前为 mock，只验证任务/轮询/时间轴链路。
        </p>
      </div>

      <div class="card">
        <div class="card-head"><h2>时间轴</h2><span class="tag detection">检测事实</span></div>
        <div class="timeline">
          <span class="mono small">0</span>
          <input v-model.number="timeline" type="range" min="0" :max="maxFrame" step="1" />
          <span class="mono small">{{ maxFrame }}</span>
        </div>
        <div class="row" style="margin-top: 10px">
          <span class="small muted">当前帧 {{ timeline }} / {{ maxFrame }}</span>
          <span class="spacer" />
          <span class="small muted">对象 {{ tracks?.tracks.length || 0 }} · 预测分支 {{ predictions?.agents.reduce((n, a) => n + a.branches.length, 0) || 0 }}</span>
        </div>
      </div>
    </div>

    <div class="card" style="margin-top: 16px">
      <div class="card-head">
        <h2>仓库与轨迹</h2>
        <div class="row">
          <span class="tag detection">历史轨迹</span>
          <span class="tag prediction">预测分支</span>
        </div>
      </div>
      <Warehouse3D :scenario="scenario" :tracks="tracks" :predictions="predictions" />
    </div>

    <div class="card" style="margin-top: 16px">
      <div class="card-head">
        <h2>真实视频检测回放</h2>
        <span class="tag detection">检测事实</span>
      </div>
      <video class="video-player" controls preload="metadata" :src="videoSrc">
        浏览器不支持视频播放。
      </video>
      <p class="small" style="margin-top: 10px">
        SDG 仓库仿真视频，经 YOLO11n 微调权重 + IoU 跟踪逐帧检测，框和轨迹 ID 直接画在视频上。
        这是离线生成的真实推理结果，不是前端动画；任意上传视频的在线逐帧推理仍待 ModelArts 公网接口恢复。
      </p>
    </div>
  </section>
</template>
