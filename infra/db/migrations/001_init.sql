-- B-07 RDS MySQL schema (JSON payload keeps the S-01 contract as the source of truth).
CREATE TABLE IF NOT EXISTS analysis_jobs (
  job_id VARCHAR(128) PRIMARY KEY,
  payload JSON NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS run_results (
  run_id VARCHAR(128) PRIMARY KEY,
  payload JSON NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS reviews (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  job_id VARCHAR(128) NOT NULL,
  payload JSON NOT NULL,
  INDEX idx_reviews_job (job_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Optional operational tables for the worker/pipeline.
CREATE TABLE IF NOT EXISTS pipeline_runs (
  run_id VARCHAR(128) PRIMARY KEY,
  scenario_id VARCHAR(128) NOT NULL,
  status VARCHAR(32) NOT NULL,
  manifest JSON NOT NULL,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
