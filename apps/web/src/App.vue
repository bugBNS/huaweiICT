<script setup lang="ts">
import { usingMock } from './api'
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand">
        <span class="brand-mark">智</span>
        <div>
          <strong>智巡卫士 2.0</strong>
          <small>仓储叉车—行人时空风险推演</small>
        </div>
      </div>
      <nav>
        <router-link to="/overview">总览</router-link>
        <router-link to="/analysis">视频分析</router-link>
        <router-link to="/risk">风险推演</router-link>
        <router-link to="/strategies">策略对比</router-link>
        <router-link to="/events">事件与实验</router-link>
      </nav>
      <span class="mode-pill">{{ usingMock ? '演示数据' : 'API 已连接' }}</span>
    </header>

    <main class="page">
      <div class="label-legend">
        <span class="tag detection">检测事实</span>
        <span class="tag prediction">模型预测</span>
        <span class="tag simulation">仿真推演</span>
        <span class="tag review">人工复核</span>
        <span class="legend-note">风险指数不是事故发生概率；仿真建议不直接控制真实设备。</span>
      </div>
      <router-view />
    </main>

    <footer class="statusbar">
      <span>区域 cn-east-3 · 坐标模式 GROUND_METRIC</span>
      <span>模型 kinematics-cv-0.1 · 风险规则 risk-v0.1</span>
      <span>数据标签：仿真 / 演示</span>
    </footer>
  </div>
</template>
