import { ref } from 'vue'
import {
  mockCounterfactual,
  mockExperiments,
  mockPredictions,
  mockRisk,
  mockScenario,
  mockSummary,
  mockTracks,
} from './mock'
import type {
  Counterfactual,
  DashboardSummary,
  Job,
  PredictionBundle,
  RiskField,
  Scenario,
  TrackSequence,
} from './types'

const API_BASE = (import.meta.env.VITE_API_BASE || '/v1').replace(/\/$/, '')
export const usingMock = ref(true)

async function getJson<T>(path: string, fallback: T): Promise<T> {
  try {
    const response = await fetch(`${API_BASE}${path}`)
    if (!response.ok) throw new Error(`${response.status}`)
    usingMock.value = false
    return (await response.json()) as T
  } catch {
    usingMock.value = true
    return fallback
  }
}

export const api = {
  summary: () => getJson<DashboardSummary>('/dashboard/summary', mockSummary),
  scenario: () => getJson<Scenario>('/scenarios/sc_0042', mockScenario),
  tracks: () => getJson<TrackSequence>('/runs/run_0042/tracks', mockTracks),
  predictions: () => getJson<PredictionBundle>('/runs/run_0042/predictions', mockPredictions),
  risk: () => getJson<RiskField>('/runs/run_0042/risk', mockRisk),
  counterfactual: () => getJson<Counterfactual>('/runs/run_0042/counterfactuals', mockCounterfactual),
  experiments: () => getJson('/experiments', mockExperiments),

  async createJob(videoUri: string): Promise<Job> {
    try {
      const response = await fetch(`${API_BASE}/jobs`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ video_uri: videoUri, mock: true }),
      })
      if (!response.ok) throw new Error(`${response.status}`)
      usingMock.value = false
      return (await response.json()) as Job
    } catch {
      usingMock.value = true
      return {
        job_id: `job_local_${Date.now()}`,
        run_id: 'run_0042',
        status: 'succeeded',
        video_uri: videoUri || 'mock://video/demo.mp4',
      }
    }
  },

  async review(jobId: string, decision: 'confirm' | 'reject', comment: string) {
    try {
      const response = await fetch(`${API_BASE}/jobs/${jobId}/reviews`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ decision, reviewer: 'operator_c', comment }),
      })
      if (!response.ok) throw new Error(`${response.status}`)
      usingMock.value = false
      return await response.json()
    } catch {
      usingMock.value = true
      return { decision, comment, mock: true }
    }
  },
}
