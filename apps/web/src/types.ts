export type AgentClass = 'person' | 'forklift'

export interface TrackPoint {
  timestamp_ms: number
  x: number
  y: number
  speed_mps?: number | null
  heading_rad?: number | null
  observed?: boolean
}

export interface Track {
  track_id: string
  class: AgentClass
  points: TrackPoint[]
}

export interface TrackSequence {
  schema_version: string
  run_id: string
  scenario_id: string
  model_version: string
  risk_rule_version?: string | null
  coordinate_mode: string
  timestamp_ms: number
  tracks: Track[]
}

export interface Polygon {
  name: string
  kind: string
  vertices: [number, number][]
}

export interface AgentSpawn {
  agent_id: string
  class: AgentClass
  start: [number, number]
  goal: [number, number]
  speed_mps: number
  reaction_time_s: number
  script?: string
}

export interface Scenario {
  schema_version: string
  run_id: string
  scenario_id: string
  name: string
  seed: number
  split: string
  width_m: number
  height_m: number
  obstacles: Polygon[]
  wait_lines: Polygon[]
  agents: AgentSpawn[]
  coordinate_mode: string
}

export interface PredictionSample {
  timestamp_ms: number
  x: number
  y: number
  position_unit: string
  speed_mps?: number | null
}

export interface PredictionBranch {
  branch_id: number
  score: number
  score_semantics: string
  samples: PredictionSample[]
}

export interface AgentPrediction {
  track_id: string
  class: AgentClass
  history: PredictionSample[]
  branches: PredictionBranch[]
}

export interface PredictionBundle {
  run_id: string
  scenario_id: string
  model_version: string
  coordinate_mode: string
  timestamp_ms: number
  dt_ms: number
  agents: AgentPrediction[]
}

export interface RiskCell {
  x: number
  y: number
  t_ms: number
  risk: number
}

export interface RiskField {
  run_id: string
  scenario_id: string
  model_version?: string | null
  risk_rule_version: string
  coordinate_mode: string
  timestamp_ms: number
  metrics: {
    ttc_s: number | null
    pet_s: number | null
    min_clearance_m: number | null
    scene_risk_index: number
  }
  grid: RiskCell[]
}

export interface StrategyOutcome {
  strategy_id: string
  feasible: boolean
  delay_s: number | null
  extra_path_m: number | null
  scene_risk_index: number | null
  infeasible_reason: string | null
}

export interface Counterfactual {
  run_id: string
  scenario_id: string
  model_version?: string | null
  risk_rule_version: string
  timestamp_ms: number
  initial_state_id: string
  recommended_strategy: string | null
  no_feasible_strategy: boolean
  outcomes: StrategyOutcome[]
  explanation: string
  simulation_advice: boolean
}

export interface DashboardSummary {
  run_id: string
  scenario_id: string
  risk_index: number
  recommended_strategy: string | null
  no_feasible_strategy: boolean
  n_tracks: number
  n_risk_cells: number
  labels: Record<string, string>
}

export interface Job {
  job_id: string
  run_id: string
  status: string
  video_uri?: string | null
  error_message?: string | null
}
