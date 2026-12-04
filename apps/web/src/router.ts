import { createRouter, createWebHashHistory } from 'vue-router'
import OverviewView from './views/OverviewView.vue'
import AnalysisView from './views/AnalysisView.vue'
import RiskView from './views/RiskView.vue'
import StrategyView from './views/StrategyView.vue'
import EventsView from './views/EventsView.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', redirect: '/overview' },
    { path: '/overview', component: OverviewView, meta: { title: '总览' } },
    { path: '/analysis', component: AnalysisView, meta: { title: '视频分析' } },
    { path: '/risk', component: RiskView, meta: { title: '风险推演' } },
    { path: '/strategies', component: StrategyView, meta: { title: '策略对比' } },
    { path: '/events', component: EventsView, meta: { title: '事件与实验' } },
  ],
})

export default router
