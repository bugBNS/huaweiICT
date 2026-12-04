import type {
  Counterfactual,
  DashboardSummary,
  PredictionBundle,
  RiskField,
  Scenario,
  TrackSequence,
} from './types'

const runId = 'run_0042'

export const mockScenario: Scenario = {
  schema_version: '1.0.0',
  run_id: runId,
  scenario_id: 'sc_0042',
  name: 'aisle_cross_0042',
  seed: 42,
  split: 'demo',
  width_m: 30,
  height_m: 20,
  coordinate_mode: 'GROUND_METRIC',
  obstacles: [
    { name: 'shelf_1', kind: 'shelf', vertices: [[2, 2], [12, 2], [12, 5], [2, 5]] },
    { name: 'shelf_2', kind: 'shelf', vertices: [[18, 2], [28, 2], [28, 5], [18, 5]] },
    { name: 'shelf_3', kind: 'shelf', vertices: [[2, 15], [12, 15], [12, 18], [2, 18]] },
    { name: 'shelf_4', kind: 'shelf', vertices: [[18, 15], [28, 15], [28, 18], [18, 18]] },
  ],
  wait_lines: [{ name: 'wait_north', kind: 'wait_line', vertices: [[14.4, 8.5], [15.6, 8.5], [15.6, 11.5], [14.4, 11.5]] }],
  agents: [
    { agent_id: 'p1', class: 'person', start: [15, 3.5], goal: [15, 16.5], speed_mps: 1.2, reaction_time_s: 0.5, script: 'cross_aisle' },
    { agent_id: 'f1', class: 'forklift', start: [2.5, 11], goal: [27.5, 11], speed_mps: 1.8, reaction_time_s: 0.8, script: 'main_aisle' },
  ],
}

const personPoints = Array.from({ length: 20 }, (_, i) => ({
  timestamp_ms: i * 400,
  x: 15,
  y: 3.5 + i * 0.68,
  speed_mps: 1.2,
  heading_rad: Math.PI / 2,
  observed: true,
}))
const forkliftPoints = Array.from({ length: 20 }, (_, i) => ({
  timestamp_ms: i * 400,
  x: 2.5 + i * 1.32,
  y: 11,
  speed_mps: 1.8,
  heading_rad: 0,
  observed: true,
}))

export const mockTracks: TrackSequence = {
  schema_version: '1.0.0',
  run_id: runId,
  scenario_id: 'sc_0042',
  model_version: 'kinematics-cv-0.1',
  risk_rule_version: null,
  coordinate_mode: 'GROUND_METRIC',
  timestamp_ms: 7600,
  tracks: [
    { track_id: 'p1', class: 'person', points: personPoints },
    { track_id: 'f1', class: 'forklift', points: forkliftPoints },
  ],
}

const future = (x: number, y: number, dx: number, dy: number) =>
  Array.from({ length: 12 }, (_, i) => ({
    timestamp_ms: 8000 + i * 200,
    x: x + dx * i,
    y: y + dy * i,
    position_unit: 'm',
    speed_mps: Math.hypot(dx, dy) * 5,
  }))

export const mockPredictions: PredictionBundle = {
  run_id: runId,
  scenario_id: 'sc_0042',
  model_version: 'cv-baseline-0.1',
  coordinate_mode: 'GROUND_METRIC',
  timestamp_ms: 7600,
  dt_ms: 200,
  agents: [
    {
      track_id: 'p1',
      class: 'person',
      history: personPoints.slice(-8).map((p) => ({ ...p, position_unit: 'm' })),
      branches: [{ branch_id: 0, score: 1, score_semantics: 'uncalibrated_model_score', samples: future(15, 16.5, 0, 0.24) }],
    },
    {
      track_id: 'f1',
      class: 'forklift',
      history: forkliftPoints.slice(-8).map((p) => ({ ...p, position_unit: 'm' })),
      branches: [{ branch_id: 0, score: 1, score_semantics: 'uncalibrated_model_score', samples: future(27.5, 11, 0.36, 0) }],
    },
  ],
}

const grid = []
for (let x = 10; x <= 20; x += 1) {
  for (let y = 6; y <= 16; y += 1) {
    const risk = Math.max(0, 0.9 * Math.exp(-((x - 15) ** 2 + (y - 10) ** 2) / 10))
    if (risk > 0.02) grid.push({ x, y, t_ms: 7600, risk: Number(risk.toFixed(3)) })
  }
}

export const mockRisk: RiskField = {
  run_id: runId,
  scenario_id: 'sc_0042',
  model_version: 'kinematics-cv-0.1',
  risk_rule_version: 'risk-v0.1',
  coordinate_mode: 'GROUND_METRIC',
  timestamp_ms: 7600,
  metrics: { ttc_s: 1.39, pet_s: null, min_clearance_m: 0, scene_risk_index: 0.91 },
  grid,
}

export const mockCounterfactual: Counterfactual = {
  run_id: runId,
  scenario_id: 'sc_0042',
  model_version: 'kinematics-cv-0.1',
  risk_rule_version: 'risk-v0.1',
  timestamp_ms: 0,
  initial_state_id: 'sc_0042:t0',
  recommended_strategy: 'F_SLOW_50',
  no_feasible_strategy: false,
  outcomes: [
    { strategy_id: 'KEEP', feasible: true, delay_s: 0, extra_path_m: 0, scene_risk_index: 0.91, infeasible_reason: null },
    { strategy_id: 'F_SLOW_75', feasible: true, delay_s: 0.7, extra_path_m: 0, scene_risk_index: 0.55, infeasible_reason: null },
    { strategy_id: 'F_SLOW_50', feasible: true, delay_s: 2.1, extra_path_m: 0, scene_risk_index: 0.22, infeasible_reason: null },
    { strategy_id: 'F_STOP', feasible: true, delay_s: 5.8, extra_path_m: 0, scene_risk_index: 0.08, infeasible_reason: null },
    { strategy_id: 'P_YIELD', feasible: true, delay_s: 1.4, extra_path_m: 0, scene_risk_index: 0.43, infeasible_reason: null },
    { strategy_id: 'DETOUR', feasible: true, delay_s: 0.9, extra_path_m: 2.4, scene_risk_index: 0.35, infeasible_reason: null },
  ],
  explanation: '在风险上限 0.45 下推荐 F_SLOW_50：风险指数 0.22，延误 2.1s，较 KEEP 风险指数降低 0.69。这是仿真建议，需人工确认，不直接控制真实设备。',
  simulation_advice: true,
}

export const mockSummary: DashboardSummary = {
  run_id: runId,
  scenario_id: 'sc_0042',
  risk_index: 0.91,
  recommended_strategy: 'F_SLOW_50',
  no_feasible_strategy: false,
  n_tracks: 2,
  n_risk_cells: grid.length,
  labels: { detection: '检测事实', prediction: '模型预测', simulation: '仿真推演', review: '人工复核' },
}

export const mockExperiments = {
  metrics: { ade_m: 2.2682, fde_m: 4.3206, scenario_count: 1 },
  risk_reduction: 0.69,
  adoption_rate: null,
  note: '演示数据；ADE/FDE 来自单 run smoke，不是泛化基准。',
}
